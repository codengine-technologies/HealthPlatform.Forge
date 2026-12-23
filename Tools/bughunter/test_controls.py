import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from . import hunter as h, night, qualification as q, worker
from .isolation import mounts
from .test_v2 import v3_off


class Controls(unittest.TestCase):
    def setUp(self):
        v3_off(self)

    def test_bug_task_name_and_matching(self):
        title = 'Le brouillon disparaît'
        marked = '[BUG] '+title
        self.assertEqual(q.bug_title(title),marked)
        self.assertEqual(q.bug_title(marked),marked)
        with patch.object(q.subprocess,'check_output') as command:
            q.task_name('task-123',title)
            self.assertEqual(command.call_args.args[0][-3:],['name','task-123',marked])
        for name in ('todo-task-123_bug_le_brouillon_disparait','done-task-123_le_brouillon_disparait',marked):
            self.assertTrue(q.similar(title,[name])[1])
        self.assertFalse(q.similar(title,['todo-task-124_bug_envoi_en_double'])[1])

    @patch('builtins.print')
    def test_manual_day_only(self,output):
        with tempfile.TemporaryDirectory() as tmp, patch.object(night,'STATE',Path(tmp)), \
                patch.object(night,'DB',Path(tmp)/'test'), patch.object(night,'datetime') as clock, \
                patch.object(night,'index') as index, patch.object(night,'workers') as workers, \
                patch.dict(night.CFG,enabled=False):
            clock.now.return_value = h.datetime(2026,12,21,12,tzinfo=h.TZ)
            self.assertNotEqual(night.main(['manual']),0)
            (night.STATE/'enabled').touch()
            for args in (['tick'],['precheck'],['tick','manual'],['manual','--force'],[]):
                self.assertNotEqual(night.main(args),0)
            with night.lock():
                self.assertNotEqual(night.main(['manual']),0)
            for hour,minute,allowed in [(5,59,False),(6,0,True),(22,44,True),(22,45,False),(23,0,False)]:
                clock.now.return_value = h.datetime(2026,12,21,hour,minute,tzinfo=h.TZ)
                self.assertEqual(night.main(['manual','--check'])==0,allowed)
                if not allowed:
                    self.assertNotEqual(night.main(['manual']),0)
            index.assert_not_called()
            workers.assert_not_called()
            self.assertFalse(night.DB.exists())
            with patch.dict(night.CFG,budget=0):
                clock.now.return_value = h.datetime(2026,12,21,12,tzinfo=h.TZ)
                self.assertNotEqual(night.main(['manual']),0)
                output.assert_called_with('Budget manuel du jour épuisé.')

    @patch('builtins.print')
    def test_manual_wave_shared_memory_and_separate_budgets(self,output):
        with tempfile.TemporaryDirectory() as tmp, patch.object(night,'STATE',Path(tmp)), \
                patch.object(night,'DB',Path(tmp)/'test'), patch.object(night,'datetime') as clock, \
                patch.object(night,'index') as index, patch.object(night,'workers',return_value=['a','b','c']), \
                patch.dict(night.CFG,enabled=True,budget=1), patch.object(night,'dispatch') as dispatch, \
                patch.object(night,'committed'):
            now = h.datetime(2026,12,21,22,40,tzinfo=h.TZ)
            clock.now.return_value = now
            u = dict(component='api-mcp',feature='draft',axis='retry',anchor='save',community=1,
                     scenario='write',dependencies=['a'],score=1,bucket='new',peers=[])
            h.refresh(night.DB,[u,dict(u,scenario='read')],{'a':'v'},{})
            dispatch.return_value = dict(details=dict(state='NO_DEFECT_CONFIRMED',inspected=['x']),
                                         report='Aucun finding.')
            with patch.object(night.time,'time',return_value=now.timestamp()):
                self.assertEqual(night.main(['manual']),0)
                self.assertNotEqual(night.main(['manual']),0)
            index.assert_called_once_with(fetch=True)
            dispatch.assert_called_once()
            self.assertEqual(dispatch.call_args.args[2],now.timestamp()+20*60-30)
            report = night.STATE/'reports'/'manuel-2026-12-21.md'
            self.assertIn(unittest.mock.call('Bilan du jour',report),output.call_args_list)
            self.assertIn('NO_DEFECT_CONFIRMED',report.read_text('utf8'))
            with h.tx(night.DB) as db:
                done = db.execute('select id from history').fetchone()['id']
            clock.now.return_value = now.replace(hour=23)
            self.assertEqual(night.main(['precheck']),0)
            job = h.claim(night.DB,'2026-12-21',clock.now.return_value.timestamp(),60,1)
            self.assertNotEqual(job['id'],done)

    def test_no_message_corpus_or_git_history_in_cage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            corpus = Path('tests/mss.mail.application.tests/Conversation/Corpus')
            (root/corpus).mkdir(parents=True)
            (root/'.git').mkdir()
            files = [(corpus/name).as_posix() for name in ('example.eml','expected.txt')]
            args = mounts(root,files)
            for path in (root/'.git',root/corpus):
                index = args.index(str(path))
                self.assertEqual(args[index-1:index+3],['--tmpfs',str(path),'--remount-ro',str(path)])
            for name in files:
                self.assertNotIn(str(root/name),args)
            with self.assertRaises(ValueError):
                mounts(root,['elsewhere/unknown.EML'])

    def test_dispatch_campaign_identifier_and_secret(self):
        import json
        import time
        with patch.object(night,'git',return_value=b'a'*40), patch.object(night.subprocess,'run') as ssh:
            ssh.return_value.stdout = b'{}'
            night.dispatch('forge-2',{'mode':'discover'},time.time()+300)
            self.assertRegex(json.loads(ssh.call_args.kwargs['input'])['token'],r'^[a-f0-9]{32}$')
            with self.assertRaisesRegex(ValueError,'sensible'):
                night.dispatch('forge-2',{'unit':{'token':'fictif123456789'}},time.time()+300)
            ssh.assert_called_once()

    def test_allocation(self):
        self.assertEqual(Counter(h.bucket(i) for i in range(100)),h.CFG['weights'])

    def test_reject_modified_file_or_second_patch(self):
        diff = ('diff --git a/tests/p/TTests.cs b/tests/p/TTests.cs\nnew file mode 100644\n'
                'index 000..123\n--- /dev/null\n+++ b/tests/p/TTests.cs\n@@ -0,0 +1 @@\n'
                '+[Fact] public void T(){Assert.True(true);}\n')
        self.assertEqual(worker.new_test(diff)[0],'tests/p/TTests.cs')
        for bad in [diff+diff,diff.replace('tests/p','src/p'),diff.replace('new file','old file'),
                    diff.replace('[Fact]','[Fact(Skip="x")]'),diff.replace('tests/p','tests/..')]:
            with self.assertRaises(ValueError):
                worker.new_test(bad)

    def test_existing_sources_and_assertions_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root/'tests').mkdir()
            args = mounts(root,['src/Mail.cs','tests/T.cs'])
            self.assertEqual(args[:3],['--ro-bind',str(root),str(root)])
            self.assertEqual(args[-3:],['--ro-bind',str(root/'tests/T.cs'),str(root/'tests/T.cs')])

    def test_lease_and_followup(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp)/'test'
            u = dict(component='api-mcp',feature='draft',axis='retry',anchor='save',
                     scenario='write',dependencies=['a'],score=1,bucket='new')
            h.refresh(db,[u],{'a':'v'},{})
            job = h.claim(db,'night',1,5,1)
            h.finish(db,job,'NO_DEFECT_CONFIRMED',dict(discovery=dict(details=dict(next=['save retry']*2))))
            h.refresh(db,[u],{'a':'v'},{})
            self.assertIsNone(h.claim(db,'night',12,5,1))
            self.assertEqual(h.claim(db,'tomorrow',13,5,1)['unit']['scenario'],'save retry')
            self.assertIsNone(h.claim(db,'tomorrow',14,5,3))

    def test_session_lock(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(night,'STATE',Path(tmp)):
            with night.lock(),self.assertRaises(OSError),night.lock():
                self.fail()

    def test_negative_and_untrusted_result(self):
        for state in ('NO_DEFECT_CONFIRMED','TASK_CREATED','CONFIRMED_CRITICAL'):
            data = dict(details=dict(state=state,inspected=['x']),report='Aucun finding.')
            status = q.qualify({},'a','b',data,None,None)
            self.assertEqual(status,state if state=='NO_DEFECT_CONFIRMED' else 'UNVERIFIED')

    def test_fingerprint_shared_cause(self):
        p = dict(feature='Draft',cause='missing Save',invariant='persist',components=['api-mail'])
        self.assertEqual(h.fingerprint(p),h.fingerprint(dict(p,cause='Missing save!',components=['api-mcp'])))

    def test_dst(self):
        for date,hours in [((2026,3,28),6),((2026,10,24),8)]:
            now = h.datetime(*date,23,tzinfo=h.TZ)
            self.assertEqual(h.window(now)[1]-now.timestamp(),hours*3600)
