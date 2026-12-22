#!/usr/bin/env python3
"""Git-backed production registry. Python standard library + Git only."""
import argparse, datetime as dt, html, json, pathlib, re, subprocess, tempfile

BRANCH='production-state'
DEFAULT_REMOTE='https://github.com/walladanger/Agent-Production-Tracker.git'
WEIGHTS={'correctness':25,'architecture':20,'security':20,'tests':15,'performance':15,'documentation':5}
ACTIVE={'CLAIMED','IMPLEMENTING','TESTING','REVIEW','MERGE_READY','BLOCKED'}
CODERS={'repo-lead','lead-programmer'}
ACTORS=CODERS|{'github-ops','warwick','chatgpt'}
class RuleError(Exception): pass

def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def require(ok,message):
    if not ok: raise RuleError(message)
def empty(): return {'schema_version':1,'tasks':{},'history':[]}
def event(s,task,actor,action,detail=''):
    stamp=now(); s['tasks'][task]['updated']=stamp
    s['history'].append({'at':stamp,'task':task,'actor':actor,'action':action,'detail':detail})
def add(s,id,repo,title,kind,deps,scope,acceptance,actor='warwick',target='dev'):
    require(actor in {'warwick','chatgpt','github-ops'},'Only coordinator may add tasks')
    require(id not in s['tasks'],'Duplicate task ID')
    require(not any(x['repo'].casefold()==repo.casefold() and x['title'].strip().casefold()==title.strip().casefold() for x in s['tasks'].values()),'Duplicate task title in repository')
    require(target.strip() and not target.startswith('-'),'Explicit integration target required')
    require(kind in {'code','maintenance'},'Invalid kind')
    require(re.fullmatch(r'[A-Z][A-Z0-9]*-'+(r'M-' if kind=='maintenance' else '')+r'[0-9]{3,}',id),'Invalid ID format')
    require(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo),'Expected owner/repo')
    require(title.strip() and acceptance.strip() and scope and all(x.strip() for x in scope),'Title, acceptance and scope required')
    require(all(d in s['tasks'] for d in deps),'Dependencies must already exist')
    require(actor!='github-ops' or kind=='maintenance','GitHub Ops may add maintenance tasks only; propose coding tasks to commander')
    assigned='github-ops' if kind=='maintenance' else ('repo-lead' if int(id.rsplit('-',1)[1])%2==0 else 'lead-programmer')
    s['tasks'][id]={'repo':repo,'target':target,'title':title,'kind':kind,'assigned':assigned,'deps':deps,'scope':scope,'acceptance':acceptance,'owner':None,'session':None,'status':'READY','candidates':[],'approval':None,'updated':now(),'note':''}
    event(s,id,actor,'add')
def plan_step(s,id,actor,repo,title,kind,deps,scope,acceptance,target):
    require(actor=='chatgpt','Only the lead can plan')
    add(s,id,repo,title,kind,deps,scope,acceptance,actor,target)
    task(s,id)['lead_review']=True

def allocate(s,id,actor,repo,title,lane,deps,scope,acceptance,target):
    # id is a project prefix for this command, e.g. OC; allocation occurs inside transaction.
    require(re.fullmatch(r'[A-Z][A-Z0-9]*',id),'Project prefix required')
    require(lane in {'repo-lead','lead-programmer','github-ops'},'Unknown lane')
    kind='maintenance' if lane=='github-ops' else 'code'
    prefix=id+('-M-' if kind=='maintenance' else '-')
    number=2 if lane=='repo-lead' else 1; step=1 if kind=='maintenance' else 2
    while prefix+f'{number:03}' in s['tasks']: number+=step
    add(s,prefix+f'{number:03}',repo,title,kind,deps,scope,acceptance,actor,target)
def duplicates(s):
    items=list(s['tasks'].items()); findings=[]
    for i,(k,x) in enumerate(items):
        for l,y in items[i+1:]:
            if x['repo'].casefold()!=y['repo'].casefold(): continue
            prs={c['pr'] for c in x['candidates'] if c['pr']} & {c['pr'] for c in y['candidates'] if c['pr']}
            if prs or overlaps(x,y): findings.append({'tasks':[k,l],'shared_prs':sorted(prs),'scope_overlap':overlaps(x,y),'action':'Review before parallel work; overlap can be intentional'})
    return findings
def task(s,id):
    require(id in s['tasks'],'Unknown task'); return s['tasks'][id]
def owns(x,actor,session): require(x['owner']==actor and x['session']==session and bool(session),'Current owner/session required')
def overlaps(a,b):
    return a['repo'].casefold()==b['repo'].casefold() and any(x==y or x=='*' or y=='*' or x.startswith(y.rstrip('/')+'/') or y.startswith(x.rstrip('/')+'/') for x in a['scope'] for y in b['scope'])
def claim(s,id,actor,session,model='',harness=''):
    x=task(s,id); require(actor==x['assigned'],'Wrong lane: '+x['assigned']); require(bool(session.strip()),'Session required')
    require(x['status'] in {'READY','REOPENED'} and x['owner'] is None,'Already reserved or not ready')
    require(all(s['tasks'][d]['status']=='DONE' for d in x['deps']),'Dependencies incomplete')
    require(not any(v.startswith('@pending/') for v in x['scope']),'Scope must be verified and refined before claim')
    require(not any(k!=id and v['owner']==actor and v['status'] in {'CLAIMED','IMPLEMENTING','TESTING'} for k,v in s['tasks'].items()),'Finish or hand off active coding task first')
    require(not any(k!=id and v['owner'] and v['status'] in ACTIVE and overlaps(x,v) for k,v in s['tasks'].items()),'Overlapping active scope')
    if x.get('lead_review'):
        require(model.strip() and harness.strip(),'Use claim-work with model and harness')
        require(id==eligible(s,x['repo'],actor)[0],'Claim the lowest eligible task')
    x.update(owner=actor,session=session,status='CLAIMED'); event(s,id,actor,'claim',session)
    if x.get('lead_review'):
        x['claim_record']=stamp(x,actor,session,model,harness)
        s['history'][-1]['identity']=x['claim_record']
        x.pop('signoff',None)

def stamp(x,actor,session,model,harness):
    return dict(actor=actor,session=session,model=model,harness=harness,at=x['updated'])

def eligible(s,repo,actor):
    ids=[]
    for k,x in s['tasks'].items():
        if not x.get('lead_review') or x['repo']!=repo or x['assigned']!=actor: continue
        if x['owner'] or x['status'] not in {'READY','REOPENED'}: continue
        if any(v.startswith('@pending/') for v in x['scope']): continue
        if any(s['tasks'][d]['status']!='DONE' for d in x['deps']): continue
        if any(v['owner'] and v['status'] in ACTIVE and overlaps(x,v) for v in s['tasks'].values()): continue
        ids.append(k)
    require(ids,'No eligible work in this repository and lane')
    return sorted(ids,key=lambda k:(int(k.rsplit('-',1)[1]),k))

def claim_work(s,repo,actor,session,model,harness):
    id=eligible(s,repo,actor)[0]
    claim(s,id,actor,session,model,harness)
    return id

def signoff(s,id,actor,sha,session,model,harness,summary):
    x=task(s,id)
    require(x.get('lead_review') and actor=='chatgpt' and x['status']=='REVIEW','Lead review required')
    require(all(v.strip() for v in (session,model,harness,summary)), 'Identity and summary required')
    c=candidate(x,sha)
    require(not c.get('superseded') and c['audit'] and c['audit']['passed'],'Passing current audit required')
    require(all(v.get('superseded') or v['audit'] for v in x['candidates']),'Review every candidate first')
    x.update(status='DONE',note=summary,accepted_head=sha)
    event(s,id,actor,'signoff',summary)
    x['signoff']=stamp(x,actor,session,model,harness)
    s['history'][-1].update(identity=x['signoff'],head=sha,worker=c['actor'])

def identity(data):
    return ' · '.join(str(data[k]) for k in ('actor','model','harness','session','at')) if data else 'pending'

def claim_next(s,actor,session):
    require(actor in CODERS|{'github-ops'},'Unknown worker')
    for id in sorted(s['tasks']):
        x=s['tasks'][id]
        if x['assigned']!=actor: continue
        try: claim(s,id,actor,session)
        except RuleError: continue
        return id
    raise RuleError('No eligible independent task; report blocker or await handoff')
def refine(s,id,actor,scope,acceptance,reference):
    x=task(s,id); require(actor in {'warwick','chatgpt'},'Coordinator required')
    require(x['owner'] is None and x['status'] in {'READY','REOPENED'},'Refine only unclaimed tasks')
    require(scope and all(v.strip() for v in scope) and acceptance.strip() and reference.strip(),'Scope, acceptance and reference required')
    x.update(scope=scope,acceptance=acceptance,reference=reference); event(s,id,actor,'refine',reference)
def progress(s,id,actor,session,status,note):
    x=task(s,id); owns(x,actor,session); require(status in {'IMPLEMENTING','TESTING','BLOCKED'},'Invalid progress status')
    require(x['status'] in {'CLAIMED','IMPLEMENTING','TESTING','BLOCKED'},'Task already submitted; use authorized reopen')
    require(note.strip(),'Evidence/note required'); x.update(status=status,note=note); event(s,id,actor,status,note)
def release(s,id,actor,reason,new_owner=None):
    x=task(s,id); require(actor=='warwick','Commander authorization required'); require(reason.strip(),'Reason required')
    require(x['status']!='DONE','Completed task must be reopened')
    if new_owner:
        require(new_owner in (CODERS if x['kind']=='code' else {'github-ops'}),'Invalid reassignment'); x['assigned']=new_owner
    x.update(owner=None,session=None,status='READY',approval=None); event(s,id,actor,'release',reason)
def reopen(s,id,actor,reason):
    x=task(s,id); require(actor=='warwick' and reason.strip(),'Commander and reason required')
    
    for c in x['candidates']: c['superseded']=True
    x.update(owner=None,session=None,status='REOPENED',approval=None); event(s,id,actor,'reopen',reason)
def submit(s,id,actor,session,pr,sha,evidence,competing=False):
    x=task(s,id); require(x['status']!='DONE','Completed task must be reopened'); require(bool(evidence.strip()),'Evidence required')
    require(re.fullmatch(r'[0-9a-f]{40}',sha),'Exact 40-character commit SHA required')
    require(re.fullmatch(r'https://github\.com/'+re.escape(x['repo'])+r'/pull/[1-9][0-9]*',pr),'PR URL must match task repository')
    if competing:
        require(actor in CODERS|{'chatgpt'} and x['kind']=='code' and x['owner'] is not None and session.strip(),'Only preserve existing competing coding candidate or auditor correction')
    else: owns(x,actor,session)
    require(not any(c['sha']==sha and not c.get('superseded') for c in x['candidates']),'Candidate already recorded')
    require(not competing or not any(c['pr']==pr and c['actor']!=actor for c in x['candidates']),'Competing implementation needs its own PR')
    require(not any(k!=id and any(c['pr']==pr and not c.get('superseded') for c in v['candidates']) for k,v in s['tasks'].items()),'PR already linked to another task; coordinate scope')
    
    for c in x['candidates']:
        if c['pr']==pr: c['superseded']=True
    x['candidates'].append({'actor':actor,'session':session,'pr':pr,'sha':sha,'evidence':evidence,'audit':None,'competing':competing,'superseded':False}); x['approval']=None
    if not competing or x['status'] in {'REVIEW','MERGE_READY'}: x['status']='REVIEW'
    event(s,id,actor,'submit',sha)
def report(s,id,actor,session,sha,evidence):
    x=task(s,id); owns(x,actor,session)
    require(x['kind']=='maintenance' and x['status'] in {'CLAIMED','IMPLEMENTING','TESTING','BLOCKED','REVIEW'},'Maintenance report task required')
    require(re.fullmatch(r'[0-9a-f]{40}',sha) and evidence.strip(),'Source snapshot SHA and report evidence required')
    require(not any(c['sha']==sha and not c.get('superseded') for c in x['candidates']),'Report for snapshot already exists; attach revised evidence by reopening with commander')
    for c in x['candidates']: c['superseded']=True
    x['candidates'].append({'actor':actor,'session':session,'pr':None,'sha':sha,'evidence':evidence,'audit':None,'competing':False,'superseded':False})
    x.update(status='REVIEW',approval=None); event(s,id,actor,'report',sha)
def candidate(x,sha):
    c=next((c for c in reversed(x['candidates']) if c['sha']==sha),None); require(c is not None,'Unknown candidate'); return c
def audit(s,id,actor,sha,scores,passed,evidence):
    x=task(s,id); require(actor=='chatgpt','Independent auditor required'); require(x['status'] in {'REVIEW','MERGE_READY'},'Not awaiting review')
    require(set(scores)==set(WEIGHTS) and all(type(v) in {int,float} and 0<=v<=100 for v in scores.values()),'Six scores from 0–100 required')
    require(type(passed) is bool and evidence.strip(),'Audit evidence and gate result required')
    c=candidate(x,sha); require(not c.get('superseded'),'Superseded candidate is historical'); c['audit']={'scores':scores,'passed':passed,'evidence':evidence,'score':round(sum(scores[k]*w for k,w in WEIGHTS.items())/100,3)}; x.update(approval=None,status='REVIEW'); event(s,id,actor,'audit',sha)
def rank(x): return sorted([c for c in x['candidates'] if not c.get('superseded') and c['audit'] and c['audit']['passed']],key=lambda c:-c['audit']['score'])
def approve(s,id,actor,sha,evidence):
    require(not task(s,id).get('lead_review'),'Use signoff for reviewed plans')
    x=task(s,id); require(actor=='warwick' and evidence.strip(),'Commander approval and evidence required'); require(x['status']=='REVIEW','Not in review')
    require(all(c['audit'] is not None for c in x['candidates'] if not c.get('superseded')),'Audit every competing candidate first')
    r=rank(x); require(r and any(c['sha']==sha and c['audit']['score']==r[0]['audit']['score'] for c in r),'Select highest scoring eligible candidate; request a combined candidate if needed')
    x.update(approval={'sha':sha,'actor':actor,'evidence':evidence,'at':now()},status='MERGE_READY'); event(s,id,actor,'approve',sha)
def finish(s,id,actor,sha,merge_sha,evidence):
    x=task(s,id); require(not x.get('lead_review'),'Use signoff for lead-reviewed plans'); require(actor=='warwick' and x['status']=='MERGE_READY' and x['approval']['sha']==sha,'Approved candidate required')
    require(re.fullmatch(r'[0-9a-f]{40}',merge_sha) and evidence.strip(),'Integrated revision and verification evidence required')
    
    if candidate(x,sha)['pr'] is None: require(merge_sha==sha,'Read-only report: verify original source snapshot, not a merge')
    x.update(status='DONE',merge_sha=merge_sha,note=evidence); event(s,id,actor,'done',merge_sha)
def stalled(s,hours):
    require(hours>0,'Positive hours required'); cutoff=dt.datetime.now(dt.timezone.utc)-dt.timedelta(hours=hours)
    return [k for k,v in s['tasks'].items() if v['owner'] and v['status'] in ACTIVE and dt.datetime.fromisoformat(v['updated'])<cutoff]
def display_status(s,x):
    if x['status'] in {'READY','REOPENED'} and any(s['tasks'][d]['status']!='DONE' for d in x['deps']): return 'WAITING'
    if x['status'] in {'READY','REOPENED'} and any(v.startswith('@pending/') for v in x['scope']): return 'NEEDS_SCOPE'
    return x['status']
def render(s,p):
    p=pathlib.Path(p); p.mkdir(parents=True,exist_ok=True)
    (p/'TASK_REGISTRY.json').write_text(json.dumps(s,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    (p/'PRODUCTION-HISTORY.jsonl').write_text(''.join(json.dumps(e,ensure_ascii=False)+'\n' for e in s['history']),encoding='utf-8')
    for filename,kind in [('PRODUCTION-CHECKLIST.md','code'),('MAINTENANCE-CHECKLIST.md','maintenance')]:
        lines=['# '+filename.removesuffix('.md').replace('-',' ').title(),'','Generated from TASK_REGISTRY.json. Do not edit checkboxes directly; use tracker.py.','']
        for id,x in sorted(s['tasks'].items()):
            if x['kind']!=kind: continue
            if x.get('lead_review'):
                lines += [f'### {id} — {x["title"]}',f'- [{"x" if x["owner"] else " "}] Claim — {identity(x.get("claim_record") if x["owner"] else None)} · {display_status(s,x)} · {x["assigned"]}',f'- [{"x" if x["status"]=="DONE" else " "}] Lead completion — {identity(x.get("signoff") if x["status"]=="DONE" else None)}',f'- Repository {x["repo"]} · {x["target"]} · {", ".join(x["scope"])} · Requires {", ".join(x["deps"]) or "none"}',x['acceptance'],x.get('reference',''),x['note'] or 'Awaiting evidence','']
                continue
            lines += [f'### {id} — {x["title"]}',f'- [{"x" if x["owner"] else " "}] Claim — {x["owner"] or "unassigned"} · {display_status(s,x)} · lane {x["assigned"]}',f'- [{"x" if x["status"]=="DONE" else " "}] Done',f'- Repository: {x["repo"]}; scope: {", ".join(x["scope"])}; dependencies: {", ".join(x["deps"]) or "none"}',f'- Acceptance: {x["acceptance"]}',f'- Reference: {x.get("reference","none")}',f'- Latest evidence: {x["note"] or "none"}','']
        (p/filename).write_text('\n'.join(lines),encoding='utf-8')
    lines=['# Independent review queue','','Score excludes speed. Gate failures disqualify. All competing candidates preserved.','']
    for id,x in s['tasks'].items():
        if not x['candidates']: continue
        lines += [f'## {id} — {x["status"]}']+[f'- {c["pr"] or "Read-only report"} `{c["sha"]}` — {c["actor"]} — '+('SUPERSEDED' if c.get('superseded') else 'pending audit' if c['audit'] is None else (str(c['audit']['score']) if c['audit']['passed'] else 'DISQUALIFIED')) for c in x['candidates']]+['']
    (p/'REVIEW-QUEUE.md').write_text('\n'.join(lines),encoding='utf-8')
    esc=lambda x:html.escape(str(x),quote=True)
    rows=''.join(f'<tr><td>{esc(k)}</td><td>{esc(x["repo"])}</td><td>{esc(x["title"])}</td><td>{esc(x["owner"] or x["assigned"])}</td><td><span class="status">{esc(display_status(s,x))}</span></td><td>{len(x["candidates"])}</td></tr>' for k,x in sorted(s['tasks'].items()))
    totals={a:sum(x['assigned']==a for x in s['tasks'].values()) for a in ['repo-lead','lead-programmer','github-ops']}; done=sum(x['status']=='DONE' for x in s['tasks'].values())
    cards=''.join(f'<article><small>{esc(a)}</small><strong>{n}</strong><span>assigned lane tasks</span></article>' for a,n in totals.items())
    def pr_link(c): return f'<a href="{esc(c["pr"])}">PR</a>' if c['pr'] else 'Report'
    auditrows=''.join(f'<tr><td>{esc(k)}</td><td>{esc(c["actor"])}</td><td>{pr_link(c)} <code>{esc(c["sha"][:12])}</code></td><td>{esc("Superseded" if c.get("superseded") else "Pending" if not c["audit"] else c["audit"]["score"] if c["audit"]["passed"] else "Disqualified")}</td></tr>' for k,x in s['tasks'].items() for c in x['candidates'])
    stats=''.join(f'<tr><td>{esc(a)}</td><td>{v["active"]}</td><td>{v["candidates"]}</td><td>{v["audited"]}</td><td>{v["eligible"]}</td><td>{v["integrated"]}</td></tr>' for a,v in metrics(s).items())
    history=''.join(f'<li>{esc(e["at"])} · {esc(e["actor"])} · {esc(e["task"])} · {esc(e["action"])}</li>' for e in s['history'][-20:][::-1])
    (p/'dashboard.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Agent-Production-Tracker</title><style>*{{box-sizing:border-box}}body{{margin:0;background:#111319;color:#edf0f5;font:15px system-ui}}main{{max-width:1200px;margin:auto;padding:28px}}h1{{font-size:30px;margin:0}}h2{{font-size:20px;margin-top:30px}}p,small,span{{color:#aab3c4}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:12px}}article{{border:1px solid #38404d;background:#1d222b;border-radius:12px;padding:16px;display:grid;gap:5px}}strong{{font-size:30px}}article:nth-child(1){{border-top:3px solid #d99125}}article:nth-child(2){{border-top:3px solid #36ba9d}}article:nth-child(3){{border-top:3px solid #e95148}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:12px;border-bottom:1px solid #323946}}th{{color:#aab3c4}}.scroll{{overflow-x:auto}}.status{{font-size:12px;border:1px solid #566174;border-radius:6px;padding:3px 6px;white-space:nowrap}}a{{color:#8cc8f8}}li{{margin:6px 0}}.flow{{display:flex;flex-wrap:wrap;gap:8px;align-items:center}}.flow b{{padding:10px;border:1px solid #46505e;border-radius:8px}} </style><main><p>OPERATIONS / SHARED REGISTRY</p><h1>Agent-Production-Tracker</h1><p>Quality over speed · {done} of {len(s['tasks'])} tasks integrated · Snapshot generated {now()}</p><section class="cards">{cards}</section><h2>Production flow</h2><div class="flow"><b>Plan</b> → <b>Reserve</b> → <b>Parallel coding</b> → <b>Test</b> → <b>Independent audit</b> → <b>Owner approval</b> → <b>Verify merge</b></div><h2>Live task snapshot</h2><div class="scroll"><table><thead><tr><th>ID</th><th>Repository</th><th>Task</th><th>Agent</th><th>Status</th><th>Candidates</th></tr></thead><tbody>{rows}</tbody></table></div><h2>Candidate review</h2><div class="scroll"><table><thead><tr><th>Task</th><th>Agent</th><th>Revision</th><th>Score</th></tr></thead><tbody>{auditrows}</tbody></table></div><h2>Agent quality history</h2><div class="scroll"><table><thead><tr><th>Agent</th><th>Active</th><th>Submitted</th><th>Audited</th><th>Eligible</th><th>Integrated</th></tr></thead><tbody>{stats}</tbody></table></div><p>No speed-based ranking. Audit counts are evidence records, not independent verification of the underlying tests.</p><h2>Recent activity</h2><ul>{history}</ul><p>Read-only snapshot. Refresh by fetching the state branch. Claims and approval must use the registry CLI.</p></main></html>''',encoding='utf-8')
def git(args,cwd=None,check=True):
    r=subprocess.run(['git',*args],cwd=cwd,text=True,capture_output=True)
    if check and r.returncode: raise RuleError('Git failed: '+r.stderr.strip())
    return r

def setup_git(p):
    git(['config','user.name','Agent-Production-Tracker'],p); git(['config','user.email','production-tracker@users.noreply.github.com'],p)
def commit(p,msg):
    git(['add','--','TASK_REGISTRY.json','PRODUCTION-HISTORY.jsonl','PRODUCTION-CHECKLIST.md','MAINTENANCE-CHECKLIST.md','REVIEW-QUEUE.md','dashboard.html'],p); git(['commit','-m',msg],p)
def initialize(remote,s):
    with tempfile.TemporaryDirectory() as p:
        git(['init','-b',BRANCH],p); setup_git(p); git(['remote','add','origin',remote],p)
        require(not git(['ls-remote','--heads','origin',BRANCH],p).stdout.strip(),'State branch already exists')
        render(s,p); commit(p,'Initialize production registry'); git(['push','origin','HEAD:refs/heads/'+BRANCH],p)
def read_remote(remote):
    with tempfile.TemporaryDirectory() as p:
        git(['clone','--quiet','--single-branch','--branch',BRANCH,'--',remote,p]); return json.loads((pathlib.Path(p)/'TASK_REGISTRY.json').read_text(encoding='utf-8'))
def transact(remote,fn):
    # Fresh clone and normal fast-forward-only push: no stale merge/rebase or force.
    with tempfile.TemporaryDirectory() as p:
        git(['clone','--quiet','--single-branch','--branch',BRANCH,'--',remote,p]); setup_git(p)
        s=json.loads((pathlib.Path(p)/'TASK_REGISTRY.json').read_text(encoding='utf-8')); fn(s); render(s,p); commit(p,'Update production registry: '+s['history'][-1]['action'])
        sha=git(['rev-parse','HEAD'],p).stdout.strip(); result=git(['push','origin','HEAD:refs/heads/'+BRANCH],p,False)
        require(result.returncode==0,'Claim/update not confirmed. Refresh remote and retry; never force. '+result.stderr.strip())
        git(['fetch','origin',BRANCH],p); require(git(['merge-base','--is-ancestor',sha,'FETCH_HEAD'],p,False).returncode==0,'Remote confirmation failed; inspect registry before proceeding')
        latest=json.loads(git(['show','FETCH_HEAD:TASK_REGISTRY.json'],p).stdout)
        last=s['history'][-1]
        if last['action']=='claim':
            expected=s['tasks'][last['task']]; actual=latest['tasks'][last['task']]
            require(actual['owner']==expected['owner'] and actual['session']==expected['session'] and actual['status']=='CLAIMED','Claim changed before confirmation; inspect latest state')
        return s

def metrics(s):
    out={a:{'assigned':0,'active':0,'integrated':0,'candidates':0,'audited':0,'eligible':0,'selected':0} for a in sorted(ACTORS)}
    for x in s['tasks'].values():
        out[x['assigned']]['assigned']+=1
        if x['owner'] and x['status'] in ACTIVE: out[x['owner']]['active']+=1
        for c in x['candidates']:
            o=out[c['actor']]; o['candidates']+=1
            if c['audit']:
                o['audited']+=1; o['eligible']+=int(c['audit']['passed'])
            if x['approval'] and c['sha']==x['approval']['sha']:
                o['selected']+=1; o['integrated']+=int(x['status']=='DONE')
    return out

def inspect_pr(s,id,sha):
    x=task(s,id); c=candidate(x,sha); require(c['pr'],'Read-only report has no PR')
    try:
        r=subprocess.run(['gh','pr','view',c['pr'],'--json','url,headRefOid,baseRefName,state,isDraft,mergeStateStatus,reviewDecision,statusCheckRollup,mergeCommit,mergedAt'],capture_output=True,text=True)
    except FileNotFoundError: raise RuleError('GitHub CLI (gh) not installed')
    require(r.returncode==0,'GitHub PR query failed; check authentication and access')
    data=json.loads(r.stdout); data['matchesRecordedHead']=data.get('headRefOid')==sha; data['matchesIntegrationTarget']=data.get('baseRefName')==x['target']
    return data

def serve(remote,port):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ('/','/registry.json'):
                self.send_error(404); return
            try:
                s=read_remote(remote)
                if self.path=='/registry.json': data=json.dumps(s).encode(); mime='application/json'
                else:
                    with tempfile.TemporaryDirectory() as p:
                        render(s,p); data=(pathlib.Path(p)/'dashboard.html').read_text(encoding='utf-8').replace('<title>','<meta http-equiv="refresh" content="30"><title>',1).encode(); mime='text/html; charset=utf-8'
                self.send_response(200); self.send_header('Content-Type',mime); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(data)
            except (RuleError,OSError,ValueError): self.send_error(503,'Registry unavailable; inspect CLI connection')
    print(f'Dashboard: http://127.0.0.1:{port} (read-only, refreshes every 30 seconds)',flush=True)
    with ThreadingHTTPServer(('127.0.0.1',port),Handler) as server: server.serve_forever()

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--remote',default=DEFAULT_REMOTE,help='Override central Git URL or local bare repository path'); sub=p.add_subparsers(dest='cmd',required=True)
    def cmd(name,*args):
        q=sub.add_parser(name)
        for a in args:q.add_argument(a)
        return q
    cmd('claim-work','repo','actor','session','model','harness')
    cmd('signoff','id','actor','sha','session','model','harness','summary')
    cmd('init','seed'); cmd('list'); cmd('duplicates'); cmd('metrics'); cmd('serve','port'); cmd('inspect-pr','id','sha'); cmd('report','id','actor','session','sha','evidence'); cmd('show','id'); cmd('export','directory'); cmd('stalled','hours'); cmd('claim','id','actor','session'); cmd('claim-next','actor','session'); cmd('refine','id','actor','scope','acceptance','reference'); cmd('progress','id','actor','session','status','note'); cmd('release','id','actor','reason').add_argument('--new-owner'); cmd('reopen','id','actor','reason'); cmd('submit','id','actor','session','pr','sha','evidence').add_argument('--competing',action='store_true'); cmd('audit','id','actor','sha','scores','gate','evidence'); cmd('approve','id','actor','sha','evidence'); cmd('finish','id','actor','sha','merge_sha','evidence'); cmd('add','id','actor','repo','title','kind','deps','scope','acceptance').add_argument('--target',required=True); cmd('allocate','id','actor','repo','title','lane','deps','scope','acceptance').add_argument('--target',required=True)
    cmd('plan-step','id','actor','repo','title','kind','deps','scope','acceptance').add_argument('--target',required=True)
    a=p.parse_args(); v=vars(a).copy(); remote=v.pop('remote'); c=v.pop('cmd')
    try:
        if c=='init': initialize(remote,json.loads(pathlib.Path(a.seed).read_text(encoding='utf-8'))); print('Initialized'); return
        if c=='serve': serve(remote,int(a.port)); return
        if c in {'list','show','export','stalled','metrics','inspect-pr','duplicates'}:
            s=read_remote(remote)
            if c=='duplicates': print(json.dumps(duplicates(s),indent=2))
            elif c=='metrics': print(json.dumps(metrics(s),indent=2))
            elif c=='inspect-pr': print(json.dumps(inspect_pr(s,a.id,a.sha),indent=2))
            elif c=='export': render(s,a.directory); print(a.directory)
            elif c=='stalled': print(json.dumps(stalled(s,float(a.hours))))
            elif c=='show': print(json.dumps(task(s,a.id),indent=2))
            else: print(json.dumps([{ 'id':k,'status':display_status(s,x),'owner':x['owner'],'assigned':x['assigned'],'title':x['title']} for k,x in s['tasks'].items()],indent=2))
            return
        if c=='audit': v['scores']=json.loads(pathlib.Path(a.scores[1:]).read_text(encoding='utf-8') if a.scores.startswith('@') else a.scores); require(v.pop('gate') in {'pass','fail'},'Gate must be pass or fail'); v['passed']=a.gate=='pass'
        if c in {'add','allocate','plan-step'}: v['deps']=[x.strip() for x in a.deps.split(',') if x.strip()]
        if c in {'add','allocate','refine','plan-step'}: v['scope']=[x.strip() for x in a.scope.split(',') if x.strip()]
        if c in ('claim-next','claim-work','plan-step'): c=c.replace('-','_')
        # Function argument names deliberately match CLI except id and new_owner already normalized.
        s=transact(remote,lambda s:globals()[c](s,**v)); print(json.dumps({'id':s['history'][-1]['task'],**s['tasks'][s['history'][-1]['task']]},indent=2))
    except (RuleError,ValueError,KeyError) as e: p.exit(2,'BLOCKED: '+str(e)+'\n')
if __name__=='__main__': main()
