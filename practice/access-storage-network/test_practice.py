"""Isolated arithmetic/record/fixture callback tests only."""
from pathlib import Path
import hashlib
import json
from tempfile import TemporaryDirectory
import unittest
from journal_capture import capture
from observations import denied_ssh, growth, incident_cleanup_allowed, web
from permissions import creation, permitted


class Access(unittest.TestCase):
    def test_every_notes_row(self):
        for user in ('opsalice', 'opsbob', 'nobody'):
            for op in ('read', 'write'):
                with self.subTest(user=user, op=op):
                    allow = permitted(user=user, groups={'opsmaint'} if user != 'nobody' else set(),
                        ancestors=[(0o755,'root','root'), (0o2770,'root','opsmaint')],
                        node=(0o660,'root','opsmaint'), operation=op)
                    self.assertEqual(allow, user != 'nobody')

    def test_shared_workspace_before_after(self):
        s=dict(user='morganlee', groups={'site_team','webreviewers'}, ancestors=[(0o2770,'aishapatel','site_team')], operation='write')
        self.assertEqual(creation(0o666,0o027),0o640)
        self.assertFalse(permitted(**s,node=(0o640,'aishapatel','site_team')))
        self.assertTrue(permitted(**s,node=(0o660,'aishapatel','site_team')))

    def test_worker_and_ancestor_modes(self):
        s=dict(user='www-data',groups={'www-data'},node=(0o640,'root','www-data'))
        path=[(0o755,'root','root'),(0o750,'root','www-data')]
        self.assertTrue(permitted(**s,ancestors=path,operation='read'))
        self.assertFalse(permitted(**s,ancestors=path,operation='write'))
        self.assertFalse(permitted(**dict(s,node=(0o750,'root','www-data')),ancestors=path[:1],operation='write'))
        self.assertFalse(permitted(**s,ancestors=[(0o700,'root','root'),*path],operation='read'))
        self.assertFalse(permitted(**dict(s,user='nobody',groups=set()),ancestors=path,operation='read'))


class Storage(unittest.TestCase):
    def test_growth_separates_inodes(self):
        a={'reports':(200000,11),'queue':(1000,2)};b={'reports':(270000,12),'queue':(4000,82)}
        self.assertEqual(growth(a,b),{'reports':(70000,1),'queue':(3000,80)})
        self.assertIsNone(growth(a,b,scan_status=1));self.assertIsNone(growth(a,b,comparable=False))
        self.assertEqual(growth(a,a)['queue'],(0,0))

    def test_tiny_growth_inputs_and_preserved_copy(self):
        # Actual tiny files, not physical df/du/inode pressure or a mount.
        with TemporaryDirectory() as t:
            root=Path(t);reports=root/'reports';queue=root/'queue';reports.mkdir();queue.mkdir()
            (reports/'report').write_bytes(b'x'*20)
            def snapshot():
                return {p.name:(sum(f.stat().st_size for f in p.iterdir()),sum(1 for _ in p.iterdir())) for p in (reports,queue)}
            before=snapshot()
            with (reports/'report').open('ab') as f:f.write(b'y'*70)
            for i in range(8):(queue/str(i)).write_bytes(b'q')
            delta=growth(before,snapshot())
            self.assertEqual(delta,{'reports':(70,0),'queue':(8,8)})
            saved=root/'preserved';saved.write_bytes((reports/'report').read_bytes())
            original_hash=hashlib.sha256((reports/'report').read_bytes()).hexdigest()
            self.assertEqual(hashlib.sha256(saved.read_bytes()).hexdigest(),original_hash)
            saved.write_bytes(b'partial')
            self.assertNotEqual(hashlib.sha256(saved.read_bytes()).hexdigest(),original_hash)
            self.assertTrue((reports/'report').exists()) # failed preservation does not authorize deletion

    def test_preservation_gate(self):
        baseline=dict(exact_mount=True,usage=97,write_status=1,enospc=True,captures_ok=True,copy_matches=True)
        self.assertTrue(incident_cleanup_allowed(**baseline))
        for delta in ({'exact_mount':False},{'usage':89},{'write_status':0},{'enospc':False},{'captures_ok':False},{'copy_matches':False}):
            with self.subTest(delta=delta):self.assertFalse(incident_cleanup_allowed(**dict(baseline,**delta)))

    def test_journal_capture_success_empty_partial_isolated(self):
        inputs=dict(unit='systemd-journald.service',boot='a'*32,since='2026-01-01T00:00:00+00:00',until='2026-01-02T00:00:00+00:00')
        with TemporaryDirectory() as t:
            seen=set()
            for rc,data,msg in [(0,b'synthetic entry\n',b''),(0,b'',b''),(1,b'plausible partial\n',b'access error\n')]:
                def stub(args):
                    self.assertEqual(args,['-b',inputs['boot'],'-u',inputs['unit'],'--since',inputs['since'],'--until',inputs['until'],'-p','info','--utc','--output=short-iso-precise','--no-pager'])
                    return rc,data,msg
                p,ok=capture(Path(t),**inputs,query=stub)
                self.assertNotIn(p,seen);seen.add(p)
                self.assertEqual((p/'extract.txt').read_bytes(),data)
                self.assertEqual((p/'stderr.txt').read_bytes(),msg)
                self.assertEqual(json.loads((p/'query.json').read_text())['status'],rc)
                self.assertEqual(ok,rc==0)
                if ok:self.assertEqual((p/'extract.txt.sha256').read_text(),hashlib.sha256(data).hexdigest()+'  extract.txt\n')
                else:
                    self.assertTrue((p/'FAILED').exists())
                    self.assertFalse((p/'extract.txt.sha256').exists());self.assertFalse((p/'COMPLETE.json').exists())

    def test_query_input_and_callback_failure(self):
        inputs=dict(unit='bad;arg',boot='a'*32,since='2026-01-01T00:00:00+00:00',until='2026-01-02T00:00:00+00:00')
        with TemporaryDirectory() as t:
            with self.assertRaises(ValueError):capture(Path(t),**inputs,query=lambda _:self.fail('must not call'))
            self.assertEqual(list(Path(t).iterdir()),[])
            def fail(_):raise OSError('injected read error')
            with self.assertRaises(OSError):capture(Path(t),**dict(inputs,unit='fixture.service'),query=fail)
            self.assertEqual(len(list(Path(t).glob('*/FAILED'))),1)
            self.assertEqual(len(list(Path(t).glob('*/COMPLETE.json'))),0)


class Network(unittest.TestCase):
    def test_http_status_is_not_a_page(self):
        for rc,code,body,prefix in [(0,200,b'training page','OK'),(0,200,b'wrong','FAIL marker'),(0,404,b'training page','FAIL page'),(28,0,b'','UNKNOWN')]:
            with self.subTest(rc=rc,code=code):self.assertTrue(web(rc,code,body,b'training page').startswith(prefix))
        with self.assertRaises(ValueError):web(0,200,b'anything',b'')

    def test_denial_needs_reachable_baseline_and_distinct_source(self):
        baseline=dict(ssh_reached=False,transport_failed=True,distinct_source=True,approved_reachable=True,rule_correlated=True)
        self.assertTrue(denied_ssh(**baseline).startswith('consistent'))
        self.assertTrue(denied_ssh(**dict(baseline,ssh_reached=True)).startswith('FAIL'))
        for key in ('transport_failed','distinct_source','approved_reachable','rule_correlated'):
            with self.subTest(key=key):self.assertTrue(denied_ssh(**dict(baseline,**{key:False})).startswith('UNKNOWN'))


if __name__=='__main__':unittest.main(verbosity=2)
