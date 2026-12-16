import unittest
import tracker as t

class HardeningTests(unittest.TestCase):
    def setUp(self):
        self.s=t.empty()
        t.add(self.s,'OC-002','walladanger/opencode','Race fix','code',[],['desktop'],'Regression passes')
        t.add(self.s,'OC-004','walladanger/opencode','Independent fix','code',[],['ui'],'Regression passes')
    def test_early_competing_submission_does_not_stop_owner(self):
        t.claim(self.s,'OC-002','repo-lead','a')
        t.submit(self.s,'OC-002','lead-programmer','b','https://github.com/walladanger/opencode/pull/15','b'*40,'tests',True)
        t.progress(self.s,'OC-002','repo-lead','a','IMPLEMENTING','owner still working')
        t.submit(self.s,'OC-002','repo-lead','a','https://github.com/walladanger/opencode/pull/11','a'*40,'tests')
        self.assertEqual(self.s['tasks']['OC-002']['status'],'REVIEW')
    def test_claim_next_obeys_lane(self):
        self.assertEqual(t.claim_next(self.s,'repo-lead','a'),'OC-002')
        with self.assertRaises(t.RuleError): t.claim_next(self.s,'repo-lead','b')
    def test_refine_requires_coordinator_and_unclaimed(self):
        with self.assertRaises(t.RuleError): t.refine(self.s,'OC-002','github-ops',['packages'],'test','PR #11')
        t.refine(self.s,'OC-002','chatgpt',['packages/desktop'],'New acceptance','PR #11')
        self.assertEqual(self.s['tasks']['OC-002']['scope'],['packages/desktop'])
        t.claim(self.s,'OC-002','repo-lead','a')
        with self.assertRaises(t.RuleError): t.refine(self.s,'OC-002','warwick',['other'],'test','PR #11')
    def test_case_insensitive_repository_overlap(self):
        t.add(self.s,'OC-001','Walladanger/OpenCode','Other race','code',[],['desktop/profile'],'Pass')
        t.claim(self.s,'OC-002','repo-lead','a')
        with self.assertRaises(t.RuleError): t.claim(self.s,'OC-001','lead-programmer','b')
    def test_no_shared_pr_across_owners(self):
        t.claim(self.s,'OC-002','repo-lead','a')
        pr='https://github.com/walladanger/opencode/pull/11'
        t.submit(self.s,'OC-002','repo-lead','a',pr,'a'*40,'tests')
        with self.assertRaises(t.RuleError): t.submit(self.s,'OC-002','lead-programmer','b',pr,'b'*40,'tests',True)
    def test_maintenance_reopen_can_update_same_snapshot(self):
        t.add(self.s,'OC-M-001','walladanger/opencode','Inventory','maintenance',[],['inventory'],'List branches')
        t.claim(self.s,'OC-M-001','github-ops','one'); t.report(self.s,'OC-M-001','github-ops','one','c'*40,'initial evidence')
        t.reopen(self.s,'OC-M-001','warwick','correct report'); t.claim(self.s,'OC-M-001','github-ops','two')
        t.report(self.s,'OC-M-001','github-ops','two','c'*40,'new evidence')
        self.assertEqual(t.candidate(self.s['tasks']['OC-M-001'],'c'*40)['evidence'],'new evidence')

    def test_unresolved_scope_cannot_be_claimed(self):
        t.add(self.s,'OC-006','walladanger/opencode','Unmapped branch','code',[],['@pending/new'],'Pass')
        with self.assertRaises(t.RuleError): t.claim(self.s,'OC-006','repo-lead','a')
        t.refine(self.s,'OC-006','chatgpt',['packages/core'],'Pass','Verified branch')
        t.claim(self.s,'OC-006','repo-lead','a')
        self.assertEqual(self.s['tasks']['OC-006']['owner'],'repo-lead')

    def test_authorized_handover_can_update_same_pr(self):
        t.claim(self.s,'OC-002','repo-lead','a')
        pr='https://github.com/walladanger/opencode/pull/11'
        t.submit(self.s,'OC-002','repo-lead','a',pr,'a'*40,'tests')
        t.release(self.s,'OC-002','warwick','handover','lead-programmer')
        t.claim(self.s,'OC-002','lead-programmer','b')
        t.submit(self.s,'OC-002','lead-programmer','b',pr,'b'*40,'new tests')
        self.assertTrue(self.s['tasks']['OC-002']['candidates'][0]['superseded'])
