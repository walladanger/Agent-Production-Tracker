import unittest, tempfile, pathlib, json, subprocess, sys
import tracker as t
class ExtendedTests(unittest.TestCase):
    def setUp(self):
        self.s=t.empty(); t.add(self.s,'OC-002','walladanger/opencode','Race fix','code',[],['desktop'],'Regression passes')
    def test_allocate_parity(self):
        t.allocate(self.s,'OC','warwick','walladanger/opencode','New odd','lead-programmer',[],['other'],'Pass','dev')
        t.allocate(self.s,'OC','warwick','walladanger/opencode','New even','repo-lead',[],['other2'],'Pass','dev')
        self.assertIn('OC-001',self.s['tasks']); self.assertIn('OC-004',self.s['tasks'])
    def test_report_without_pr(self):
        t.add(self.s,'OC-M-001','walladanger/opencode','Inventory','maintenance',[],['inventory'],'List branches')
        t.claim(self.s,'OC-M-001','github-ops','red'); t.report(self.s,'OC-M-001','github-ops','red','c'*40,'inventory evidence')
        t.audit(self.s,'OC-M-001','chatgpt','c'*40,dict.fromkeys(t.WEIGHTS,90),True,'validated inventory')
        t.approve(self.s,'OC-M-001','warwick','c'*40,'approved'); t.finish(self.s,'OC-M-001','warwick','c'*40,'c'*40,'verified source snapshot')
        self.assertEqual(self.s['tasks']['OC-M-001']['status'],'DONE')
    def test_updated_pr_head_supersedes_old_head(self):
        t.claim(self.s,'OC-002','repo-lead','x'); pr='https://github.com/walladanger/opencode/pull/11'
        t.submit(self.s,'OC-002','repo-lead','x',pr,'a'*40,'old head'); t.submit(self.s,'OC-002','repo-lead','x',pr,'b'*40,'new head')
        self.assertTrue(self.s['tasks']['OC-002']['candidates'][0]['superseded'])
        t.audit(self.s,'OC-002','chatgpt','b'*40,dict.fromkeys(t.WEIGHTS,90),True,'review new head')
        t.approve(self.s,'OC-002','warwick','b'*40,'approved')
    def test_unreviewed_candidate_blocks_approval(self):
        t.claim(self.s,'OC-002','repo-lead','x'); t.submit(self.s,'OC-002','repo-lead','x','https://github.com/walladanger/opencode/pull/11','a'*40,'tests'); t.submit(self.s,'OC-002','lead-programmer','y','https://github.com/walladanger/opencode/pull/14','b'*40,'tests',True)
        t.audit(self.s,'OC-002','chatgpt','a'*40,dict.fromkeys(t.WEIGHTS,90),True,'review')
        with self.assertRaises(t.RuleError): t.approve(self.s,'OC-002','warwick','a'*40,'approved')
    def test_dashboard_escapes_title_and_generates_views(self):
        t.add(self.s,'OC-004','walladanger/opencode','<script>alert(1)</script>','code',[],['other'],'test')
        with tempfile.TemporaryDirectory() as p:
            t.render(self.s,p); d=pathlib.Path(p)
            self.assertNotIn('<script>alert(1)</script>',(d/'dashboard.html').read_text()); self.assertIn('&lt;script&gt;', (d/'dashboard.html').read_text()); self.assertEqual(json.loads((d/'TASK_REGISTRY.json').read_text()),self.s)
            for n in ['PRODUCTION-CHECKLIST.md','MAINTENANCE-CHECKLIST.md','REVIEW-QUEUE.md','PRODUCTION-HISTORY.jsonl']: self.assertTrue((d/n).exists())
    def test_cli_end_to_end(self):
        with tempfile.TemporaryDirectory() as p:
            remote=str(pathlib.Path(p)/'r.git'); subprocess.run(['git','init','--bare',remote],check=True,capture_output=True)
            seed=pathlib.Path(p)/'seed.json'; seed.write_text(json.dumps(self.s)); base=[sys.executable,str(pathlib.Path(t.__file__).resolve()),'--remote',remote]
            def run(*args): return subprocess.run(base+list(args),capture_output=True,text=True)
            self.assertEqual(run('init',str(seed)).returncode,0)
            r=run('claim','OC-002','repo-lead','one'); self.assertEqual(r.returncode,0,r.stderr); self.assertEqual(json.loads(r.stdout)['owner'],'repo-lead')
            self.assertEqual(run('claim','OC-002','repo-lead','two').returncode,2)
            self.assertEqual(json.loads(run('show','OC-002').stdout)['session'],'one')
            self.assertEqual(run('metrics').returncode,0)
    def test_duplicate_title_and_overlap_report(self):
        with self.assertRaises(t.RuleError): t.add(self.s,'OC-003','walladanger/opencode','race fix','code',[],['other'],'test')
        t.add(self.s,'OC-003','walladanger/opencode','Another race','code',[],['desktop/profile'],'test')
        self.assertEqual(t.duplicates(self.s)[0]['tasks'],['OC-002','OC-003'])
if __name__=='__main__': unittest.main()
