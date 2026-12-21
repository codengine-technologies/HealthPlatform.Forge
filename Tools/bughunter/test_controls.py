import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from . import hunter as h, night, qualification as q, worker
from .isolation import mounts


class Controls(unittest.TestCase):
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
