"""Render parameter-bound learner instructions only. Never executes the commands.
JSON is validated data; no source/eval, no shell interpolation of input values.
"""
import argparse
from pathlib import Path
import re
import shlex
from profile import load, validate
from bundles import BASENAME


def render(cfg, archive, page_hash, case):
    cfg=validate(cfg)
    if not re.fullmatch(BASENAME,archive) or not re.fullmatch(r'[0-9a-f]{64}',page_hash) or not re.fullmatch(r'[a-z][a-z0-9-]{0,39}',case):
        raise ValueError('exact archive, independent SHA256 and unique lowercase case required')
    params={'OP':cfg['ssh_user'],'ALIAS':cfg['ssh_alias'],'PORT':str(cfg['ssh_port']),
            'SERVER':cfg['server_ip'],'ADMIN':cfg['admin_source'],'DENIED':cfg['denied_source'],
            'HOST':cfg['site_host'],'RECIPIENT':cfg['notification_operator'],
            'ARCHIVE':archive,'PAGE_HASH':page_hash,'CASE_ID':case,
            'RPO_SECONDS':str(cfg['rpo_seconds']),'RTO_SECONDS':str(cfg['rto_seconds'])}
    header='\n'.join(k+'='+shlex.quote(v) for k,v in params.items())
    # This literal shell list comes only from already validated IPv4Network fields.
    header+='\nWEB_CIDRS=('+ ' '.join(shlex.quote(n) for n in cfg['web_networks'])+')'
    body=Path(__file__).with_name('COMMANDS.template.md').read_text()
    body=body.replace('@@BIND@@',header)
    for marker in set(re.findall(r'@@[^@]+@@',body)):
        raise ValueError('unresolved renderer token '+marker)
    return body


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--profile',type=Path,required=True)
    ap.add_argument('--archive',required=True)
    ap.add_argument('--page-sha256',required=True)
    ap.add_argument('--case',required=True)
    args=ap.parse_args()
    print(render(load(args.profile),args.archive,args.page_sha256,args.case))
