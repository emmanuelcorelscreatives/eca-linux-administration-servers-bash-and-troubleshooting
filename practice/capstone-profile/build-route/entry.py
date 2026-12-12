"""Fixed-path lab entry. Do not execute live modes outside an authorized guest."""
import argparse
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import zlib

# Python -I does not add the script directory; this directory must be root-owned.
sys.path.insert(0,str(Path(__file__).resolve().parent))
from profile import CONFIG, ROOT, STATE, load
from bundles import create, extract, private_dir, selected, verify
from health import run_health


from bounded_process import run as runner


def reject_scope_mounts():
    from bundles import reject_nested_mounts
    # Kernel mount table is bounded and decoded by a pure parser; no mount calls.
    with open('/proc/self/mountinfo','rb') as stream:
        data = stream.read(1048577)
    if len(data)>1048576:
        raise ValueError('mount table exceeds teaching bound')
    reject_nested_mounts(data)


def mount_check(cfg):
    mount = ROOT.parent
    if mount.is_symlink() or ROOT.is_symlink():
        raise ValueError('unexpected mount or destination symlink')
    proc=runner(['/usr/bin/findmnt','--json','--mountpoint',str(mount),'-o','TARGET,UUID,OPTIONS'],1.5)
    if proc.returncode:
        raise ValueError('configured backup mount not observed')
    filesystems=json.loads(proc.stdout)['filesystems']
    if len(filesystems)!=1 or filesystems[0]['target']!=str(mount) or filesystems[0]['uuid']!=cfg['mount_uuid'] or 'rw' not in filesystems[0]['options'].split(','):
        raise ValueError('backup mount identity or write state differs')
    private_dir(ROOT)
    if ROOT.stat().st_dev!=mount.stat().st_dev or ROOT.stat().st_dev==Path('/var/www/html').stat().st_dev:
        raise ValueError('backup does not use a distinct filesystem on the selected mount')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['health','backup','selection','verify','extract'])
    parser.add_argument('--archive')
    parser.add_argument('--case')
    parser.add_argument('--page-sha256')
    args=parser.parse_args()
    if os.geteuid()!=0 or CONFIG.is_symlink() or CONFIG.parent.is_symlink():
        raise ValueError('requires authorized local lab administrator and protected profile')
    for path in (CONFIG.parent,CONFIG):
        st=path.stat()
        if st.st_uid!=0 or st.st_mode & 0o022:
            raise ValueError('unsafe writable profile input')
    if not stat.S_ISREG(CONFIG.stat().st_mode):
        raise ValueError('not a regular profile file')
    cfg=load()
    if args.action=='health':
        self_cmd=['/usr/bin/python3','-BI',str(Path(__file__).resolve()),'selection']
        return run_health(cfg,STATE,runner,self_cmd)
    mount_check(cfg)
    reject_scope_mounts()
    if args.action=='backup':
        print(json.dumps({'job':'training-backup','status':'COMPLETE','archive':create(Path('/'),ROOT,cfg['excluded_links'],precommit=lambda:(mount_check(cfg),reject_scope_mounts()))}),flush=True)
    elif args.action=='selection':
        try:
            name,receipt=selected(ROOT)
        except FileNotFoundError as e:
            if e.args==('no completed backup',):
                return 4
            return 5
        except (ValueError,EOFError,OverflowError,tarfile.TarError,zlib.error):
            return 5
        print(json.dumps({'archive':name,'started_at':receipt['started_at'],'completed_at':receipt['completed_at']}))
    else:
        if not args.archive:
            raise ValueError('--archive exact basename required')
        if args.action=='verify':
            receipt,_=verify(ROOT,args.archive)
        else:
            import re
            if not args.case or not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,62}',args.case) or not args.page_sha256:
                raise ValueError('strict --case basename and independent --page-sha256 required')
            private_dir(STATE)
            parent=STATE/'restores'
            private_dir(parent)
            receipt=extract(ROOT,args.archive,parent/args.case,args.page_sha256)
        print(json.dumps(receipt,sort_keys=True))
    return 0


if __name__=='__main__':
    try:
        sys.exit(main())
    except BlockingIOError:
        print('BUSY: lock held or transient I/O; no successful result claimed',file=sys.stderr)
        sys.exit(75)
    except (OSError, ValueError, TypeError, KeyError, OverflowError, EOFError, tarfile.TarError, subprocess.SubprocessError, zlib.error) as error:
        print(f'UNKNOWN/ERROR: {error}',file=sys.stderr)
        sys.exit(3)
