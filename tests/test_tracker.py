import unittest, tempfile, subprocess, pathlib, json, concurrent.futures
import tracker as t

class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.s=t.empty()
        t.add(self.s,'OC-002','walladanger/opencode','Repair desktop race','code',[],['desktop'], 'Regression test passes')
        t.add(self.s,'OC-001','walladanger/opencode','Repair composer','code',[],['composer'], 'UI tests pass')
        t.add(self.s,'OC-M-001','walladanger/opencode','Inventory','maintenance',[],['inventory'], 'Catalog branches')
    def test_parity_and_maintenance(self):
        for task,actor in [('OC-002','lead-programmer'),('OC-001','repo-lead'),('OC-M-001','repo-lead')]:
            with self.assertRaises(t.RuleError): t.claim(self.s,task,actor,'session')
        t.claim(self.s,'OC-M-001','github-ops','red'); self.assertEqual(self.s['tasks']['OC-M-001']['owner'],'github-ops')
    def test_duplicate_claim(self):
        t.claim(self.s,'OC-002','repo-lead','a')
        with self.assertRaises(t.RuleError): t.claim(self.s,'OC-002','repo-lead','b')
    def test_scope_overlap(self):
        t.add(self.s,'OC-003','walladanger/opencode','Other desktop','code',[],['desktop'], 'Tests')
        t.claim(self.s,'OC-002','repo-lead','a')
        with self.assertRaises(t.RuleError): t.claim(self.s,'OC-003','lead-programmer','b')
    def test_dependency(self):
        t.add(self.s,'OC-004','walladanger/opencode','Followup','code',['OC-002'],['other'],'Tests')
        with self.assertRaises(t.RuleError): t.claim(self.s,'OC-004','repo-lead','a')
    def test_audit_and_approval(self):
        t.claim(self.s,'OC-002','repo-lead','a')
        t.submit(self.s,'OC-002','repo-lead','a','https://github.com/walladanger/opencode/pull/11','a'*40,'tests exit 0')
        with self.assertRaises(t.RuleError): t.approve(self.s,'OC-002','warwick','a'*40,'approved')
        scores=dict(zip(t.WEIGHTS,[100]*len(t.WEIGHTS)))
        t.audit(self.s,'OC-002','chatgpt','a'*40,scores,True,'Independent review')
        t.approve(self.s,'OC-002','warwick','a'*40,'approved')
        t.finish(self.s,'OC-002','warwick','a'*40,'b'*40,'verified on dev'); self.assertEqual(self.s['tasks']['OC-002']['status'],'DONE')
    def test_competing_candidates_quality_not_speed(self):
        t.claim(self.s,'OC-002','repo-lead','a')
        t.submit(self.s,'OC-002','repo-lead','a','https://github.com/walladanger/opencode/pull/11','a'*40,'tests')
        t.submit(self.s,'OC-002','lead-programmer','b','https://github.com/walladanger/opencode/pull/15','b'*40,'tests',competing=True)
        t.audit(self.s,'OC-002','chatgpt','a'*40,dict.fromkeys(t.WEIGHTS,60),True,'review')
        t.audit(self.s,'OC-002','chatgpt','b'*40,dict.fromkeys(t.WEIGHTS,95),True,'review')
        self.assertEqual(t.rank(self.s['tasks']['OC-002'])[0]['sha'],'b'*40)
        with self.assertRaises(t.RuleError): t.approve(self.s,'OC-002','warwick','a'*40,'approved')
    def test_failed_gate_disqualifies(self):
        t.claim(self.s,'OC-002','repo-lead','a'); t.submit(self.s,'OC-002','repo-lead','a','https://github.com/walladanger/opencode/pull/11','a'*40,'tests')
        t.audit(self.s,'OC-002','chatgpt','a'*40,dict.fromkeys(t.WEIGHTS,100),False,'security failure')
        self.assertEqual(t.rank(self.s['tasks']['OC-002']),[])
    def test_stalled_not_reassigned(self):
        t.claim(self.s,'OC-002','repo-lead','a'); self.s['tasks']['OC-002']['updated']='2000-01-01T00:00:00+00:00'
        self.assertIn('OC-002',t.stalled(self.s,1)); self.assertEqual(self.s['tasks']['OC-002']['owner'],'repo-lead')
        t.release(self.s,'OC-002','warwick','handover'); self.assertIsNone(self.s['tasks']['OC-002']['owner'])
    def test_remote_race(self):
        with tempfile.TemporaryDirectory() as d:
            remote=str(pathlib.Path(d)/'remote.git'); subprocess.run(['git','init','--bare',remote],check=True,capture_output=True)
            t.initialize(remote,self.s)
            def attempt(session):
                try: t.transact(remote,lambda s:t.claim(s,'OC-002','repo-lead',session)); return True
                except t.RuleError: return False
            with concurrent.futures.ThreadPoolExecutor(2) as pool: results=list(pool.map(attempt,['a','b']))
            self.assertEqual(sum(results),1)
            self.assertIn(t.read_remote(remote)['tasks']['OC-002']['session'],['a','b'])
if __name__=='__main__': unittest.main()
