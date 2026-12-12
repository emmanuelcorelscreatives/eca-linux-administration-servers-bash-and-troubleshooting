"""OFFLINE ONLY. No live entry action, tool lookup, network, privilege or daemon."""
import ast
import copy
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import bundles as b
import health as h
import profile as p

HERE=Path(__file__).resolve().parent
NOW=2000000000


class Tree(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='m12-route-offline-')
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.source=self.root/'source'
        for d in p.SCOPE:
            (self.source/d).mkdir(parents=True)
        (self.source/p.PAGE).write_bytes(p.MARKER)
        (self.source/'etc/nginx/training.conf').write_text('# fictional static fixture\n')
        self.dest=self.root/'backup'
        self.dest.mkdir(mode=0o700)
        self.cfg=json.loads((HERE/'profile.example.json').read_text())

    def bundle(self, **kw):
        return b.create(self.source,self.dest,{},now=NOW,**kw)

    def mutate_archive(self,name,members):
        """Update sidecars too, so unsafe-member tests don't just fail checksum."""
        buf=io.BytesIO()
        with tarfile.open(fileobj=buf,mode='w:gz',format=tarfile.USTAR_FORMAT) as tar:
            for member,body in members:
                tar.addfile(member,io.BytesIO(body) if body is not None else None)
        body=buf.getvalue()
        (self.dest/name).write_bytes(body)
        rp=self.dest/(name+'.complete.json')
        r=json.loads(rp.read_text());r['sha256']=b.digest(body)
        rp.write_text(json.dumps(r))
        (self.dest/(name+'.sha256')).write_text(f'{b.digest(body)}  {name}\n')

    def members(self,name):
        with tarfile.open(self.dest/name,'r:gz') as tar:
            return [(m,tar.extractfile(m).read() if m.isfile() else None) for m in tar]

    def test_config_strict(self):
        self.assertIs(p.validate(self.cfg),self.cfg)
        for key,value in [('ssh_user','root'),('ssh_user','x; id'),('site_host','bad.test/'),('server_ip','127.0.0.1'),('web_networks',['0.0.0.0/0']),('rpo_seconds',86400),('freshness_seconds',True),('ssh_port',443),('mount_uuid','auto'),('excluded_links',{'../etc':'target'})]:
            c=copy.deepcopy(self.cfg);c[key]=value
            with self.subTest(key=key,value=value), self.assertRaises((ValueError,TypeError)):
                p.validate(c)
        c=copy.deepcopy(self.cfg);c['extra']='anything'
        with self.assertRaises(ValueError): p.validate(c)
        with self.assertRaises(ValueError): json.loads('{"a":1,"a":2}',object_pairs_hook=p.unique)

    def test_roundtrip_independent_baseline_and_metadata(self):
        name=self.bundle()
        r,bodies=b.verify(self.dest,name)
        self.assertEqual(bodies[p.PAGE],p.MARKER)
        self.assertEqual(set(r['inventory']),{'etc/nginx','etc/nginx/training.conf','var/www/html',p.PAGE})
        self.assertEqual(b.selected(self.dest)[0],name)
        clean=self.root/'clean'
        b.extract(self.dest,name,clean,b.digest(p.MARKER))
        self.assertEqual((clean/p.PAGE).read_bytes(),p.MARKER)
        self.assertEqual(r['inventory'][p.PAGE]['mode'],0o644)
        # Extraction is safe inspection bytes, deliberately NOT original metadata.
        self.assertEqual((clean/p.PAGE).stat().st_mode & 0o777,0o600)
        with self.assertRaises(FileExistsError): b.extract(self.dest,name,clean,b.digest(p.MARKER))
        with self.assertRaises(ValueError): b.extract(self.dest,name,self.root/'wrong','0'*64)
        self.assertFalse((self.root/'wrong').exists())

    def test_timestamp_sidecar_symlink_collisions_no_clobber(self):
        from datetime import datetime
        name=datetime.fromtimestamp(NOW,timezone.utc).strftime('site-%Y%m%dT%H%M%SZ.tar.gz')
        for suffix in ('','.manifest','.sha256','.complete.json'):
            path=self.dest/(name+suffix);path.write_text('preserve')
            with self.assertRaises(FileExistsError): self.bundle()
            self.assertEqual(path.read_text(),'preserve');path.unlink()
        path=self.dest/name;path.symlink_to(self.root/'missing')
        with self.assertRaises(FileExistsError): self.bundle()
        self.assertTrue(path.is_symlink());self.assertFalse((self.root/'missing').exists())

    def test_partial_failure_unselectable_and_old_success_preserved(self):
        name=self.bundle()
        old=(self.dest/name).read_bytes()
        def fail(step):
            if step.endswith('.sha256'): raise OSError('injected disk fault')
        with self.assertRaises(OSError): b.create(self.source,self.dest,{},now=NOW+1,inject=fail)
        self.assertEqual(b.selected(self.dest)[0],name)
        self.assertEqual((self.dest/name).read_bytes(),old)
        self.assertFalse(list(self.dest.glob('.pending-*')))
        self.assertEqual(len(list(self.dest.glob('*.complete.json'))),1)

    def test_lock_and_lock_error_distinct(self):
        with b.lock(self.dest/'.backup.lock'):
            with self.assertRaises(BlockingIOError): self.bundle()
        bad=self.dest/'bad.lock';bad.symlink_to(self.root/'target')
        with self.assertRaises(OSError):
            with b.lock(bad): pass
        self.assertFalse((self.root/'target').exists())
        self.bundle()

    def test_exclusions_and_source_guards(self):
        link=self.source/'etc/nginx/enabled';link.symlink_to('/etc/nginx/training.conf')
        with self.assertRaises(ValueError): self.bundle()
        name=b.create(self.source,self.dest,{'etc/nginx/enabled':'/etc/nginx/training.conf'},now=NOW)
        r,_=b.verify(self.dest,name)
        self.assertNotIn('etc/nginx/enabled',r['inventory'])
        link.unlink()
        # No permission changes: oversized and hardlinked source fixtures instead.
        bad=self.source/'var/www/html/huge';bad.write_bytes(b'x'*(b.MAX_FILE+1))
        with self.assertRaises(ValueError): b.create(self.source,self.dest,{},now=NOW+1)
        bad.unlink()
        os.link(self.source/p.PAGE,bad)
        with self.assertRaises(ValueError): b.create(self.source,self.dest,{},now=NOW+1)

    def test_private_key_material_not_captured(self):
        fake=self.source/'etc/nginx/fictional-config'
        fake.write_bytes(b'-----BEGIN PRIVATE KEY-----\nfictional marker only\n')
        with self.assertRaisesRegex(ValueError,'private key material forbidden'):
            self.bundle()
        self.assertFalse(list(self.dest.glob('site-*')))

    def test_changed_source_during_capture_rejected(self):
        original=b.inventory; count=0
        def changed(*args):
            nonlocal count
            count+=1
            if count==2: (self.source/p.PAGE).write_bytes(b'changed\n')
            return original(*args)
        with patch.object(b,'inventory',changed),self.assertRaises(ValueError): self.bundle()
        self.assertFalse(list(self.dest.glob('*.complete.json')))

    def test_checksum_inventory_and_completed_receipt_errors(self):
        name=self.bundle();data=(self.dest/name).read_bytes()
        (self.dest/name).write_bytes(b'broken')
        with self.assertRaises(ValueError): b.verify(self.dest,name)
        (self.dest/name).write_bytes(data)
        (self.dest/(name+'.manifest')).write_text('site/index.html\n')
        with self.assertRaises(ValueError): b.verify(self.dest,name)
        # New malformed completion must not silently select an older valid bundle.
        (self.dest/'site-20990101T000000Z.tar.gz.complete.json').write_text('{}')
        with self.assertRaises((OSError,ValueError)): b.selected(self.dest)

    def test_traversal_absolute_alternate_duplicate_and_special_members(self):
        for rel,kind in [('../escape',tarfile.REGTYPE),('/escape',tarfile.REGTYPE),('site/index.html',tarfile.REGTYPE),('html/index.html',tarfile.REGTYPE),('etc/nginx/training.conf',tarfile.SYMTYPE),('etc/nginx/training.conf',tarfile.CHRTYPE)]:
            with self.subTest(rel=rel,kind=kind):
                shutil.rmtree(self.dest);self.dest.mkdir(mode=0o700)
                name=self.bundle();members=self.members(name)
                m=tarfile.TarInfo(rel);m.type=kind;m.size=0;m.linkname='outside' if kind==tarfile.SYMTYPE else ''
                members.append((m,None if kind!=tarfile.REGTYPE else b''))
                self.mutate_archive(name,members)
                with self.assertRaises(ValueError): b.verify(self.dest,name)
                self.assertFalse((self.root/'escape').exists())
        shutil.rmtree(self.dest);self.dest.mkdir(mode=0o700)
        name=self.bundle();members=self.members(name);members.append(members[-1])
        self.mutate_archive(name,members)
        with self.assertRaises(ValueError): b.verify(self.dest,name)

    def test_missing_oversized_and_ancestor_collisions(self):
        for mutation in ('missing','size','parent'):
            with self.subTest(mutation=mutation):
                shutil.rmtree(self.dest);self.dest.mkdir(mode=0o700)
                name=self.bundle();members=self.members(name)
                if mutation=='missing': members=members[:-1]
                if mutation=='size':
                    for m,data in members:
                        if m.isfile(): m.size=1;break
                    members=[(m,b'x' if m.isfile() and m.size==1 else data) for m,data in members]
                if mutation=='parent':
                    for m,data in members:
                        if m.name=='etc/nginx': m.type=tarfile.REGTYPE;break
                self.mutate_archive(name,members)
                with self.assertRaises(ValueError): b.verify(self.dest,name)

    def test_health_all_success_no_real_tools(self):
        calls=[]
        def fake(argv,timeout,input):
            calls.append((argv,timeout))
            stdout=b'';code=0
            if argv[0].endswith('systemctl'): stdout=b'LoadState=loaded\nActiveState=active\n'
            elif argv[0].endswith('curl'):
                Path(argv[argv.index('-o')+1]).write_bytes(p.MARKER);stdout=b'200'
                self.assertIn('--cacert',argv);self.assertNotIn('--insecure',argv)
            elif argv[0].endswith('df'): stdout=b'Use%\n42%\n'
            elif len(argv)>1 and argv[1]=='s_client': stdout=b'-----BEGIN CERTIFICATE-----\nQUJD\n-----END CERTIFICATE-----\n'
            elif len(argv)>1 and argv[1]=='x509':
                end=datetime.fromtimestamp(NOW+1209601,timezone.utc).strftime('%b %d %H:%M:%S %Y GMT')
                stdout=f'notAfter={end}\nsha256 Fingerprint={":".join(["AA"]*32)}\n'.encode()
            elif argv==['backup-fixture']: stdout=json.dumps({'started_at':NOW-93599,'completed_at':NOW-93599}).encode()
            else: self.fail('unexpected tool path')
            return subprocess.CompletedProcess(argv,code,stdout,b'')
        results=h.probe(self.cfg,fake,['backup-fixture'],NOW)
        self.assertEqual({r['state'] for r in results.values()},{'OK'})
        self.assertEqual(len(calls),7)
        self.assertLessEqual(sum(c[1] for c in calls),14)

    def test_health_fail_unknown_boundaries_and_deadline(self):
        for block,inode,expected in [(79,89,'OK'),(80,89,'WARN'),(90,None,'FAIL'),(None,90,'FAIL'),(None,20,'UNKNOWN')]:
            self.assertEqual(h.block_and_inode(block,inode,90)['state'],expected)
        for age,state in [(0,'OK'),(93599,'OK'),(93600,'FAIL'),(-1,'UNKNOWN')]:
            self.assertEqual(h.freshness(NOW,NOW-age,93600)['state'],state)
        self.assertIsNone(h.df_percent(b'Use%\n101%\n'))
        def fake(argv,timeout,input):
            if argv[0].endswith('systemctl'): return subprocess.CompletedProcess(argv,0,b'LoadState=loaded\nActiveState=failed\n',b'')
            raise OSError('unavailable injected tool')
        r=h.probe(self.cfg,fake,['backup-fixture'],NOW)
        self.assertEqual(r['service']['state'],'FAIL');self.assertEqual(r['web']['state'],'UNKNOWN')
        self.assertEqual(max(h.CODES[v['state']] for v in r.values()),3)
        clock=iter([0]+[100]*20)
        def never(*args,**kwargs): self.fail('runner called beyond total deadline')
        r=h.probe(self.cfg,never,['backup-fixture'],NOW,monotonic=lambda:next(clock))
        self.assertEqual({v['state'] for v in r.values()},{'UNKNOWN'})

    def test_certificate_expiry_and_web_marker_are_separate(self):
        for seconds in (1209601,1209600,-1):
            def fake(argv,timeout,input):
                if argv[0].endswith('curl'):
                    Path(argv[argv.index('-o')+1]).write_bytes(b'wrong page')
                    return subprocess.CompletedProcess(argv,0,b'200',b'')
                if len(argv)>1 and argv[1]=='s_client':
                    return subprocess.CompletedProcess(argv,0,b'-----BEGIN CERTIFICATE-----\nQUJD\n-----END CERTIFICATE-----\n',b'')
                if len(argv)>1 and argv[1]=='x509':
                    end=datetime.fromtimestamp(NOW+seconds,timezone.utc).strftime('%b %d %H:%M:%S %Y GMT')
                    out=f'notAfter={end}\nsha256 Fingerprint={":".join(["AA"]*32)}\n'.encode()
                    return subprocess.CompletedProcess(argv,0,out,b'')
                return subprocess.CompletedProcess(argv,1,b'',b'')
            r=h.probe(self.cfg,fake,['backup-fixture'],NOW)
            self.assertEqual(r['web']['state'],'FAIL')
            self.assertEqual(r['certificate']['state'],'FAIL' if seconds<=1209600 else 'OK')

    def test_backup_precommit_guard_and_missing_completion(self):
        with self.assertRaisesRegex(FileNotFoundError,'no completed backup'):
            b.selected(self.dest)
        def guard(): raise ValueError('injected mount identity changed')
        with self.assertRaisesRegex(ValueError,'mount identity changed'):
            b.create(self.source,self.dest,{},now=NOW,precommit=guard)
        self.assertFalse(list(self.dest.glob('site-*')))
        self.assertFalse(list(self.dest.glob('.pending-*')))

    def test_signal_atomic_and_failure_visible(self):
        spool=self.root/'signals';spool.mkdir(mode=0o700)
        e={'observed_at':NOW,'exit':2,'observations':{'service':h.result('FAIL','fixture')}}
        name=h.publish_signal(spool,e)
        self.assertEqual(json.loads((spool/name).read_text()),e)
        self.assertFalse(list(spool.glob('.*.pending')))
        with patch.object(h,'write_new',side_effect=OSError('disk full')),self.assertRaises(OSError): h.publish_signal(spool,e)
        self.assertEqual(len(list(spool.iterdir())),1)

    def test_live_entry_never_imported_or_run(self):
        # Static sources only; entry.main(), real runner and mount_check are NOT run.
        for path in HERE.glob('*.py'): ast.parse(path.read_text(),filename=path.name)
        for wrapper in ('training-health','training-backup'):
            proc=subprocess.run(['sh','-n',str(HERE/wrapper)],capture_output=True,timeout=3)
            self.assertEqual(proc.returncode,0)
        for name in ('training-health','training-backup'):
            service=(HERE/'units'/f'{name}.service').read_text()
            self.assertIn(f'ExecStart=/usr/local/sbin/{name}',service)
            self.assertIn(f'Unit={name}.service',(HERE/'units'/f'{name}.timer').read_text())


if __name__=='__main__': unittest.main(verbosity=2)
