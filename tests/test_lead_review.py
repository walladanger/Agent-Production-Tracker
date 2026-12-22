import unittest
import tracker as tr

class TestProduction(unittest.TestCase):
    def test_process(self):
        s=tr.empty()
        repo='demo/app'
        for n in ('001','003'):
            tr.plan_step(s,'A-'+n,'chatgpt',repo,n,'code',[],[n],'Check inputs','main')
        who='lead-programmer'
        with self.assertRaises(tr.RuleError): tr.claim(s,'A-003',who,'s','model','runner')
        with self.assertRaises(tr.RuleError): tr.claim(s,'A-001',who,'s')
        self.assertEqual(tr.claim_work(s,repo,who,'s','model','runner'),'A-001')
        sha='a'*40
        tr.submit(s,'A-001',who,'s','https://github.com/demo/app/pull/1',sha,'tests')
        self.assertEqual(tr.claim_work(s,repo,who,'s','model','runner'),'A-003')
        def accept(a):
            tr.signoff(s,'A-001',a,sha,'sign','lead','cli','Work verified, no findings')
        with self.assertRaises(tr.RuleError): accept('chatgpt')
        tr.audit(s,'A-001','chatgpt',sha,dict.fromkeys(tr.WEIGHTS,95),True,'review')
        with self.assertRaises(tr.RuleError): accept(who)
        accept('chatgpt')
        assert s['tasks']['A-001']['status']=='DONE'
        assert s['tasks']['A-001']['claim_record']['model']=='model'
        assert s['tasks']['A-001']['signoff']['at']
