"""Focused new fixtures only; no package, CPU load, service or network operations."""
import hashlib
import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import unittest

HERE = Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('packages',HERE/'package-decisions.py')
p=importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name]=p
spec.loader.exec_module(p)
ENV={'PATH':'/usr/bin:/bin','LC_ALL':'C'}


class Search(unittest.TestCase):
    def test_exact_inputs_results_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            target=Path(td)/'new workspace'
            cmd=['/bin/bash',str(HERE/'search-fixture.sh'),str(target)]
            result=subprocess.run(cmd,env=ENV,capture_output=True,text=True,timeout=5)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('config/site.before.conf:1:listen=8080',result.stdout)
            self.assertIn('config/site.after.conf:3:listen=8081',result.stdout)
            self.assertIn('2:GET /health 200',result.stdout)
            self.assertEqual(result.stdout.count(': OK'),3)
            before=target/'config/site.before.conf';after=target/'config/site.after.conf';copy=target/'config/site.before.copy.conf'
            self.assertEqual(before.read_bytes(),copy.read_bytes())
            self.assertNotEqual(hashlib.sha256(before.read_bytes()).digest(),hashlib.sha256(after.read_bytes()).digest())
            saved={str(f.relative_to(target)):f.read_bytes() for f in target.rglob('*') if f.is_file()}
            refused=subprocess.run(cmd,env=ENV,capture_output=True,text=True,timeout=5)
            self.assertEqual(refused.returncode,3)
            self.assertEqual(saved,{str(f.relative_to(target)):f.read_bytes() for f in target.rglob('*') if f.is_file()})
            with copy.open('ab') as f:f.write(b'altered\n')
            check=subprocess.run(['/usr/bin/sha256sum','-c','config.sha256'],cwd=target,env=ENV,capture_output=True,text=True,timeout=5)
            self.assertNotEqual(check.returncode,0);self.assertIn('config/site.before.copy.conf: FAILED',check.stdout)
            self.assertEqual(before.read_bytes(),saved['config/site.before.conf'])

    def test_existing_directory_symlink_and_invalid_arguments(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);occupied=root/'occupied';occupied.mkdir();link=root/'dangling';link.symlink_to(root/'absent')
            for path in (occupied,link):
                r=subprocess.run(['/bin/bash',str(HERE/'search-fixture.sh'),str(path)],env=ENV,capture_output=True,timeout=5)
                self.assertEqual(r.returncode,3)
            self.assertFalse((root/'absent').exists());self.assertEqual(list(occupied.iterdir()),[])
        r=subprocess.run(['/bin/bash',str(HERE/'search-fixture.sh'),'relative'],env=ENV,capture_output=True,timeout=5)
        self.assertEqual(r.returncode,2)


class Package(unittest.TestCase):
    def test_prior_install_and_residual_preserved(self):
        for st in (p.Baseline(True,False,True,True),p.Baseline(False,True,True,True)):
            self.assertTrue(p.initial(st).startswith('PRESERVE'))
            self.assertTrue(p.removal(st,installed_by_this_run=True,same_approved_version=True,plan_only_tree=True).startswith('PRESERVE'))

    def test_unknown_no_candidate_refresh_stop(self):
        for st in (p.Baseline(None,False,True,True),p.Baseline(False,None,True,True),p.Baseline(False,False,False,True),p.Baseline(False,False,True,False)):
            self.assertTrue(p.initial(st).startswith('HOLD'))

    def test_fresh_plan_upgrade_and_removal(self):
        st=p.Baseline(False,False,True,True)
        self.assertTrue(p.initial(st).startswith('REVIEW INSTALL'))
        for comparison in ('equal','older'):
            self.assertTrue(p.upgrade(still_owned_install=True,comparison=comparison,plan_only_tree=True).startswith('SKIP'))
        self.assertTrue(p.upgrade(still_owned_install=True,comparison='newer',plan_only_tree=False).startswith('HOLD'))
        self.assertTrue(p.upgrade(still_owned_install=True,comparison='unknown',plan_only_tree=True).startswith('HOLD'))
        self.assertTrue(p.upgrade(still_owned_install=True,comparison='newer',plan_only_tree=True).startswith('REVIEW'))
        args=dict(installed_by_this_run=True,same_approved_version=True,plan_only_tree=True)
        self.assertTrue(p.removal(st,**args).startswith('REVIEW REMOVE'))
        for key in args:self.assertTrue(p.removal(st,**dict(args,**{key:False})).startswith('HOLD'))


class BoundedObservation(unittest.TestCase):
    def test_short_deadline_sleep_not_cpu_load(self):
        timeout=shutil.which('timeout',path=ENV['PATH']);self.assertIsNotNone(timeout,'GNU timeout required')
        started=time.monotonic()
        r=subprocess.run([timeout,'--signal=TERM','--kill-after=0.2s','0.1s','/bin/sleep','2'],env=ENV,capture_output=True,text=True,timeout=3)
        self.assertEqual(r.returncode,124);self.assertLess(time.monotonic()-started,3)
        self.assertEqual(r.stdout,'');self.assertEqual(r.stderr,'')
        # No malformed signal test or real CPU workload. Failure is not timeout.
        r=subprocess.run([timeout,'--kill-after=0.2s','1s','/usr/bin/false'],env=ENV,capture_output=True,timeout=3)
        self.assertEqual(r.returncode,1)


if __name__=='__main__':unittest.main(verbosity=2)
