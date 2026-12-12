"""Safe fixtures only: no subprocess commands, ports, privileges or services."""
import ast
import gzip
import shutil
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
import bundle
import importlib.util

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('https', HERE/'https-observation.py')
https = importlib.util.module_from_spec(spec);spec.loader.exec_module(https)


class Practice(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='course-m09m10-')
        self.addCleanup(self.tmp.cleanup);self.root = Path(self.tmp.name)
        self.source = self.root/'source';self.source.mkdir(mode=0o755);self.source.chmod(0o755)
        (self.source/'index.html').write_bytes(https.MARKER);(self.source/'index.html').chmod(0o644)
        self.dest = self.root/'point';bundle.create(self.source,self.dest,'site')
        self.pin = bundle.digest((self.dest/'COMPLETE.json').read_bytes())

    def test_roundtrip_and_basename(self):
        self.assertEqual((self.dest/'site.tar.gz.sha256').read_text(),bundle.digest((self.dest/'site.tar.gz').read_bytes())+'  site.tar.gz\n')
        r=bundle.restore(self.dest,self.pin,self.root/'restored')
        self.assertEqual(r['entries'],2)
        self.assertEqual((self.root/'restored/site/index.html').read_bytes(),https.MARKER)
        self.assertEqual((self.root/'restored/site/index.html').stat().st_uid, self.source.stat().st_uid)

    def test_learner_spaces_and_html(self):
        (self.source/'site assets').mkdir(mode=0o755);(self.source/'site assets').chmod(0o755)
        (self.source/'site assets/banner.txt').write_text('Static banner placeholder\n');(self.source/'site assets/banner.txt').chmod(0o644)
        (self.source/'recovery-check.txt').write_text('recovery drill\n');(self.source/'recovery-check.txt').chmod(0o644)
        d=self.root/'html';bundle.create(self.source,d,'html');pin=bundle.digest((d/'COMPLETE.json').read_bytes())
        self.assertEqual(len(bundle.inspect(d,pin)),5)
        bundle.restore(d,pin,self.root/'html-restore')
        self.assertEqual((self.root/'html-restore/html/recovery-check.txt').read_text(),'recovery drill\n')

    def test_controlled_fixture_loss_and_recovery(self):
        page=self.source/'recovery-check.txt';page.write_bytes(b'recovery drill\n');page.chmod(0o644)
        baseline=(bundle.digest(page.read_bytes()),page.stat().st_mode & 0o777)
        selected=self.root/'selected-dated-point';bundle.create(self.source,selected,'html')
        pin=bundle.digest((selected/'COMPLETE.json').read_bytes())
        staged=self.root/'stage';bundle.restore(selected,pin,staged)
        candidate=staged/'html/recovery-check.txt'
        self.assertEqual((bundle.digest(candidate.read_bytes()),candidate.stat().st_mode & 0o777),baseline)
        page.unlink();self.assertFalse(page.exists())
        self.assertEqual((self.source/'index.html').read_bytes(),https.MARKER)
        shutil.copy2(candidate,page)
        self.assertEqual((bundle.digest(page.read_bytes()),page.stat().st_mode & 0o777),baseline)
        self.assertEqual((self.source/'index.html').read_bytes(),https.MARKER)

    def test_expanded_archive_limit(self):
        gz=gzip.compress(b'0'*(bundle.TOTAL+bundle.LIMIT+1))
        (self.dest/'site.tar.gz').write_bytes(gz)
        (self.dest/'site.tar.gz.sha256').write_text(bundle.digest(gz)+'  site.tar.gz\n')
        c={n:bundle.digest((self.dest/n).read_bytes()) for n in ('site.tar.gz','site.manifest','site.tar.gz.sha256','expected.json')}
        completion=json.dumps(c).encode();(self.dest/'COMPLETE.json').write_bytes(completion)
        with self.assertRaisesRegex(ValueError,'expanded archive exceeds budget'):
            bundle.restore(self.dest,bundle.digest(completion),self.root/'untouched')
        self.assertFalse((self.root/'untouched').exists())

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):bundle.create(self.source,self.dest,'site')
        target=self.root/'occupied';target.mkdir()
        with self.assertRaises(FileExistsError):bundle.restore(self.dest,self.pin,target)

    def test_corruption_and_completion_pin(self):
        with self.assertRaises(ValueError):bundle.inspect(self.dest,'0'*64)
        with (self.dest/'site.tar.gz').open('ab') as f:f.write(b'changed')
        with self.assertRaises(ValueError):bundle.restore(self.dest,self.pin,self.root/'untouched')
        self.assertFalse((self.root/'untouched').exists())

    def test_missing_completion(self):
        (self.dest/'COMPLETE.json').unlink()
        with self.assertRaises(OSError):bundle.inspect(self.dest,self.pin)

    def test_reject_source_symlink_hardlink_and_mode(self):
        link=self.source/'link';link.symlink_to('/not-read')
        with self.assertRaises(ValueError):bundle.create(self.source,self.root/'bad-link','site')
        link.unlink();(self.source/'index.html').chmod(0o666)
        with self.assertRaises(ValueError):bundle.create(self.source,self.root/'bad-mode','site')
        (self.source/'index.html').chmod(0o644)
        import os
        os.link(self.source/'index.html',self.source/'other')
        with self.assertRaises(ValueError):bundle.create(self.source,self.root/'bad-hard','site')

    def test_limits_and_same_source_output(self):
        for i in range(64):
            p=self.source/str(i);p.write_text('');p.chmod(0o644)
        with self.assertRaises(ValueError):bundle.create(self.source,self.root/'too-many','site')
        with self.assertRaises(ValueError):bundle.create(self.source,self.source/'nested','site')

    def forged(self, member):
        # Consistent forged hash records STILL must not bypass member validation.
        original=json.loads((self.dest/'expected.json').read_text())
        with tarfile.open(self.dest/'site.tar.gz','w:gz') as a:
            for r in original['entries']:
                t=tarfile.TarInfo(r['path']);t.mode=r['mode'];t.uid=r['uid'];t.gid=r['gid'];t.mtime=r['mtime'];t.type=tarfile.DIRTYPE if r['type']=='dir' else tarfile.REGTYPE;t.size=r['size'];a.addfile(t,None if r['type']=='dir' else io.BytesIO(https.MARKER))
            a.addfile(member,io.BytesIO(b'x') if member.isfile() else None)
        (self.dest/'site.tar.gz.sha256').write_text(bundle.digest((self.dest/'site.tar.gz').read_bytes())+'  site.tar.gz\n')
        c={n:bundle.digest((self.dest/n).read_bytes()) for n in ('site.tar.gz','site.manifest','site.tar.gz.sha256','expected.json')}
        (self.dest/'COMPLETE.json').write_text(json.dumps(c));return bundle.digest((self.dest/'COMPLETE.json').read_bytes())

    def test_bad_members_rejected_before_target(self):
        for name,kind in [('../escape',tarfile.REGTYPE),('/absolute',tarfile.REGTYPE),('site/link',tarfile.SYMTYPE),('site/fifo',tarfile.FIFOTYPE),('site/index.html',tarfile.REGTYPE)]:
            with self.subTest(name=name):
                t=tarfile.TarInfo(name);t.type=kind;t.size=1 if kind==tarfile.REGTYPE else 0;t.linkname='/outside' if kind==tarfile.SYMTYPE else ''
                pin=self.forged(t)
                with self.assertRaises(ValueError):bundle.restore(self.dest,pin,self.root/'untouched')
                self.assertFalse((self.root/'untouched').exists())

    def test_manifest_not_listing(self):
        (self.dest/'site.manifest').write_text('Members:\nsite/index.html\n')
        with self.assertRaises(ValueError):bundle.inspect(self.dest,self.pin)

    def observation(self,rc=0,status=b'200',body=https.MARKER,error=None):
        cert=self.root/'public.crt';cert.write_text('synthetic public trust input, not a certificate')
        def stub(argv,**kwargs):
            self.assertEqual(argv[0],'/usr/bin/curl');self.assertNotIn('-k',argv)
            self.assertIn('--cacert',argv);self.assertIn('--max-time',argv)
            self.assertEqual(argv[-1],'https://training.test/')
            self.assertIn('training.test:443:127.0.0.1',argv)
            if error:raise error
            Path(argv[argv.index('--output')+1]).write_bytes(body)
            return subprocess.CompletedProcess(argv,rc,status,b'fixture diagnostic')
        return https.observe('127.0.0.1',cert,request=stub)[0]

    def test_tls_marker_success_and_known_failure(self):
        self.assertEqual(self.observation(),0)
        self.assertEqual(self.observation(status=b'404'),2)
        self.assertEqual(self.observation(body=b'wrong site'),2)
        for rc in (7,28,35,60):self.assertEqual(self.observation(rc=rc),2)

    def test_tls_local_error_unknown(self):
        for rc in (2,23,26,58,77):self.assertEqual(self.observation(rc=rc),3)
        self.assertEqual(self.observation(status=b''),3)
        self.assertEqual(self.observation(error=FileNotFoundError()),3)
        self.assertEqual(self.observation(error=subprocess.TimeoutExpired('fixture',7)),3)
        with self.assertRaises(ValueError):https.observe('127.0.0.1;false',self.root/'absent',request=lambda *a: self.fail())

    def test_python_parse(self):
        for p in HERE.glob('*.py'):ast.parse(p.read_text(),filename=str(p))


class OffhostExercise(unittest.TestCase):
    def test_transfer_failure_and_promotion_matrix(self):
        spec=importlib.util.spec_from_file_location('offhost',HERE/'offhost-state.py')
        m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        v=dict(source_status=0,ssh_status=0,before='a'*64,received='a'*64,after='a'*64,final_exists=False,owner_mode_ok=True)
        self.assertTrue(m.decision(**v).startswith('ELIGIBLE'))
        for delta in (dict(source_status=1),dict(ssh_status=255),dict(received='b'*64),dict(after='c'*64),dict(final_exists=True),dict(owner_mode_ok=False)):
            with self.subTest(delta=delta):self.assertTrue(m.decision(**dict(v,**delta)).startswith('STOP'))


if __name__=='__main__':unittest.main(verbosity=2)
