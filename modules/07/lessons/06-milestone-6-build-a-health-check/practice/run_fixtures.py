"""Exact lesson health body against isolated stubs, no real probe fallback."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
TOOLS = ('curl', 'df', 'systemctl', 'journalctl')
CASES = {
    'ok': (0,'OK OK OK OK'), 'disk_high': (1,'OK WARN OK OK'),
    'recent_error': (1,'OK OK OK WARN'), 'web_down': (2,'FAIL OK OK OK'),
    'service_down': (2,'OK OK FAIL OK'), 'disk_unknown': (3,'OK UNKNOWN OK OK'),
    'journal_unknown': (3,'OK OK OK UNKNOWN'), 'multi': (2,'FAIL WARN OK WARN'),
    'unknown_multi': (3,'FAIL UNKNOWN OK OK'),
}


def prepare(base):
    bin_dir = base/'fakebin'
    bin_dir.mkdir()
    mock = bin_dir/'mock-tool'
    text = (HERE/'mock-tool').read_text()
    assert text.startswith('#!/usr/bin/env bash\n')
    mock.write_text(text.replace('#!/usr/bin/env bash\n','#!/bin/bash\n',1))
    mock.chmod(0o700)
    for tool in TOOLS:
        (bin_dir/tool).symlink_to(mock.name)
    awk = shutil.which('awk',path='/usr/bin:/bin')
    if not awk:
        raise ValueError('awk required')
    (bin_dir/'awk').symlink_to(awk)
    return bin_dir


def run(base, bin_dir, name):
    env = {'PATH':str(bin_dir),'HOME':str(base),'LC_ALL':'C','HC_FIXTURE':name}
    mock = bin_dir/'mock-tool'
    expected_mock = (HERE/'mock-tool').read_text().replace('#!/usr/bin/env bash\n', '#!/bin/bash\n', 1)
    if mock.is_symlink() or not mock.is_file() or mock.read_text() != expected_mock:
        raise ValueError('invalid fixture mock')
    for tool in TOOLS:
        path = shutil.which(tool,path=env['PATH'])
        if path != str(bin_dir/tool) or Path(path).resolve() != mock:
            raise ValueError('missing/wrong fixture: '+tool)
    return subprocess.run(['/bin/bash','--noprofile','--norc',str(HERE/'health-check.sh')],
                          env=env,cwd=base,capture_output=True,text=True,timeout=5)


def check():
    with tempfile.TemporaryDirectory(prefix='course-health-fixture-') as td:
        root=Path(td); bin_dir=prepare(root)
        for name,(exit_code,states) in CASES.items():
            result=run(root,bin_dir,name)
            status=('OK','WARN','FAIL','UNKNOWN')[exit_code]
            web, disk, service, log = states.split()
            expected = [
                'WEB OK: HTTP request succeeded: http://127.0.0.1/' if web == 'OK'
                else 'WEB FAIL: HTTP request failed: http://127.0.0.1/',
                {'OK': 'DISK OK: 42% used at /; limit is 85%',
                 'WARN': 'DISK WARN: 91% used at /; limit is 85%',
                 'UNKNOWN': 'DISK UNKNOWN: df could not check /'}[disk],
                'SERVICE OK: nginx.service is active' if service == 'OK'
                else 'SERVICE FAIL: nginx.service is not active or could not be checked',
                {'OK': 'LOG OK: no recent error entries visible for nginx.service',
                 'WARN': "LOG WARN: recent errors visible for nginx.service; inspect with: journalctl -u nginx.service --since '-10 minutes' -p err --no-pager",
                 'UNKNOWN': 'LOG UNKNOWN: could not query the journal for nginx.service'}[log],
                f'SUMMARY {status}',
            ]
            if result.returncode != exit_code or result.stdout != '\n'.join(expected) + '\n' or result.stderr:
                raise AssertionError((name,result.returncode,result.stdout,result.stderr))
            print(f'PASS: {name} => {states}, {status}/{exit_code}')


if __name__=='__main__':
    check()
