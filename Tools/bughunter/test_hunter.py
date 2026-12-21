import unittest
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from Tools.bughunter import hunter as h


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / 'db'
        self.unit = dict(feature='Draft', component='api-mail', axis='retry', scenario='save',
                         dependencies=['a'], community=1, score=1, bucket='new')
        h.refresh(self.db, [self.unit], {'a':'1'}, {})

    def claim(self, now=100):
        return h.claim(self.db, 'night', now, 10, 20)

    def test_race_resume(self):
        with ThreadPoolExecutor(4) as pool:
            jobs = list(filter(bool, pool.map(lambda _: self.claim(), range(4))))
        self.assertEqual(len(jobs), 1)
        second = self.claim(111)
        self.assertTrue(second)
        self.assertFalse(h.finish(self.db, jobs[0], 'NO_DEFECT_CONFIRMED', {}))
        self.assertTrue(h.finish(self.db, second, 'NO_DEFECT_CONFIRMED', {}))
        self.assertIsNone(self.claim(130))

    def test_graph_regeneration_and_invalidation(self):
        h.finish(self.db, self.claim(), 'NO_DEFECT_CONFIRMED', {})
        h.refresh(self.db, [dict(self.unit, community=52)], {'a':'1','b':'2'}, {'head':'x'})
        self.assertIsNone(self.claim())
        h.refresh(self.db, [self.unit], {'a':'2'}, {'head':'y'})
        self.assertEqual(self.claim()['previous'], 'STALE')

    def test_window(self):
        for hour, allowed in [(22,False),(23,True),(1,True),(6,False),(12,False)]:
            now = h.datetime(2026,12,21,hour,tzinfo=h.TZ)
            self.assertEqual(bool(h.window(now)), allowed)

    def test_gates(self):
        p = dict(severity='MAJOR', invariant='save', cause='lost', trigger='retry',
                 feature='draft', symptom='empty', components=['api-mail'], source='contract',
                 sha='a'*40, test='DraftTests.Save', assertion='Assert.Equal() Failure',
                 path='tests/unit/DraftTests.cs', author='forge-1', reviewer='forge-2',
                 runs=[{'exit':1,'output':'Failed DraftTests.Save Assert.Equal() Failure'}]*2,
                 approved=True, current=True, unique=True, added=True)
        for override in [dict(severity='MINOR'),dict(runs=[]),dict(severity='CRITICAL',runs=[]),
                         dict(runs=[dict(exit=1,output='error CS1001')]*2),dict(path='src/Prod.cs'),
                         dict(added=False),dict(reviewer='forge-1'),dict(approved=False),
                         dict(unique=False),dict(current=False)]:
            self.assertFalse(h.eligible(dict(p, **override)))
        for severity in ['MAJOR','CRITICAL']:
            p.update(severity=severity, cause=severity)
            self.assertTrue(h.eligible(p))
            self.assertTrue(h.publish(self.root, p, 'test', lambda i,t: i+'.md', 'body'))
            self.assertFalse(h.publish(self.root, p, 'test', lambda i,t: i+'.md', 'body'))
