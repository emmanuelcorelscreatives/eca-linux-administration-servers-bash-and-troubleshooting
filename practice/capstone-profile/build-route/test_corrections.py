"""Only new correction coverage: no original suite, guest tools or live entry."""
import ast
import copy
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

import bounded_process as bp
from bundles import bounded_children, reject_nested_mounts
from health import probe
from profile import MARKER, validate
from render_commands import render

ROOT=Path(__file__).resolve().parent
CFG=json.loads((ROOT/'profile.example.json').read_text())
NOW=2000000000


def observe(curl, selection=None):
    def fake(argv, timeout, input):
        if argv[0].endswith('/curl'):
            if curl==0:
                Path(argv[argv.index('-o')+1]).write_bytes(MARKER)
            return subprocess.CompletedProcess(argv,curl,b'200' if curl==0 else b'',b'')
        if argv[0].endswith('/systemctl'):
            return subprocess.CompletedProcess(argv,0,b'LoadState=loaded\nActiveState=failed\n',b'')
        if argv == ['selection-fixture'] and selection is not None:
            return subprocess.CompletedProcess(argv,0,json.dumps(selection).encode(),b'')
        raise OSError('unavailable fixture tool')
    return probe(CFG,fake,['selection-fixture'],NOW)


class Corrections(unittest.TestCase):
    def test_curl_local_vs_measured(self):
        for code,state in [(0,'OK'),(23,'UNKNOWN'),(26,'UNKNOWN'),(27,'UNKNOWN'),(77,'UNKNOWN'),(99,'UNKNOWN'),(7,'FAIL'),(28,'FAIL'),(60,'FAIL')]:
            with self.subTest(code=code):
                results=observe(code)
                self.assertEqual(results['web']['state'],state)
                self.assertEqual(results['service']['state'],'FAIL')

    def test_rfc1918_and_usable_membership(self):
        validate(CFG)
        for key,value in [('server_ip','192.0.2.20'),('server_ip','192.168.56.255'),('admin_source','192.168.56.0'),('denied_source','192.168.57.30'),('lab_network','192.168.56.0/31'),('web_networks',['192.168.0.0/16'])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(dict(CFG,**{key:value}))

    def test_capture_clock_independent_of_completion(self):
        for start,end,completion,rpo in [(NOW-93600,NOW-1,'OK','FAIL'),(NOW-1,NOW,'OK','OK'),(NOW-2,NOW+1,'UNKNOWN','UNKNOWN'),(NOW,NOW-1,'UNKNOWN','UNKNOWN')]:
            result=observe(0,{'started_at':start,'completed_at':end})
            self.assertEqual(result['backup']['state'],completion)
            self.assertEqual(result['capture_rpo']['state'],rpo)
        self.assertIn('capture-start age=',observe(0,{'started_at':NOW-2,'completed_at':NOW})['capture_rpo']['detail'])

    def test_mount_table_flat_and_same_device_bind(self):
        line=lambda path:b'40 21 8:1 / '+path+b' rw - ext4 /dev/fake rw\n'
        reject_nested_mounts(line(b'/')+line(b'/mnt/backup')+line(b'/var/www/html-other'))
        for path in (b'/etc/nginx',b'/var/www/html/nested',rb'/var/www/html/with\040space'):
            with self.subTest(path=path),self.assertRaisesRegex(ValueError,'mount inside'):
                reject_nested_mounts(line(path))
        with self.assertRaises(ValueError): reject_nested_mounts(b'invalid')

    def test_directory_listing_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for n in ('b','a'): (root/n).touch()
            self.assertEqual([x.name for x in bounded_children(root,2)],['a','b'])
            (root/'extra').touch()
            with self.assertRaisesRegex(ValueError,'enumeration'): bounded_children(root,2)

    def test_combined_stdout_stderr_bound(self):
        cmd=lambda code:[sys.executable,'-I','-B','-c',code]
        p=bp.run(cmd('import sys; print("A",end=""); print("B",end="",file=sys.stderr)'),2,maximum=2)
        self.assertEqual((p.stdout,p.stderr,p.returncode),(b'A',b'B',0))
        with self.assertRaises(bp.OutputLimitError):
            bp.run(cmd('import os; os.write(1,b"A"*55); os.write(2,b"B"*55)'),2,maximum=100)
        with self.assertRaises(subprocess.TimeoutExpired):
            bp.run(cmd('import time; time.sleep(3)'),0.15)

    def test_command_render_and_parse_only(self):
        output=render(CFG,'site-20261212T020000Z.tar.gz','a'*64,'fixture-review')
        self.assertNotIn('@@',output)
        self.assertIn('OP=laboperator',output)
        self.assertIn('RPO_SECONDS=93600',output)
        blocks=re.findall(r'```bash\n(.*?)```',output,re.S)
        self.assertGreaterEqual(len(blocks),20)
        for n,block in enumerate(blocks):
            with self.subTest(block=n):
                p=subprocess.run(['/bin/bash','--noprofile','--norc','-n'],input=block,text=True,capture_output=True,timeout=3)
                self.assertEqual(p.returncode,0,p.stderr)
        gates=json.loads((ROOT/'GATES.json').read_text())
        self.assertEqual(set(gates['gates']),set('A1 A2 W1 F1 M1 L1 B1 B2 R1 R2 H1'.split()))
        for gate, data in gates['gates'].items():
            self.assertIn('## '+data['section'],output)
            self.assertTrue(all(data.get(k) for k in ('input','expected','evidence','failure')))
        for path in ROOT.glob('*.py'):
            ast.parse(path.read_text(),filename=str(path))
        with self.assertRaises(ValueError): render(CFG,'wrong','a'*64,'case')
        with self.assertRaises(ValueError): render(dict(CFG,site_host='x; x'),'site-20261212T020000Z.tar.gz','a'*64,'case')


if __name__=='__main__': unittest.main(verbosity=2)
