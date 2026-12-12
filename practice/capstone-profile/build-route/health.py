"""Bounded acquisition and explicit verdicts. The runner is injectable for offline tests."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import tempfile
import time
import uuid
from bundles import write_new, private_dir, fsync_dir, lock
from profile import CA, MARKER

CODES = {'OK':0, 'WARN':1, 'FAIL':2, 'UNKNOWN':3}


def result(state, detail):
    return {'state':state, 'detail':detail}


def block_and_inode(block, inode, cutoff):
    if (block is not None and block >= 90) or (inode is not None and inode >= cutoff):
        return result('FAIL', f'block={block}% limit=90 inode={inode}% limit={cutoff}')
    if block is None or inode is None:
        return result('UNKNOWN', f'block={block} inode={inode}; reading incomplete')
    return result('WARN' if block >= 80 else 'OK', f'block={block}% warn=80 urgent=90 inode={inode}% urgent={cutoff}')


def freshness(now, completion, limit, label="completion"):
    if type(completion) is not int or completion < 0 or completion > now:
        return result('UNKNOWN', 'invalid/future completion clock')
    age = now - completion
    return result('FAIL' if age >= limit else 'OK', f'{label} age={age}s exclusive_limit={limit}s')


def df_percent(stdout):
    lines = stdout.strip().splitlines()
    if len(lines) != 2 or not re.fullmatch(rb'(?:0|[1-9][0-9]?|100)%', lines[1].strip()):
        return None
    return int(lines[1].strip()[:-1])


def probe(cfg, runner, backup_command, now=None, monotonic=time.monotonic):
    now = int(time.time()) if now is None else now
    deadline = monotonic() + 15
    results = {}

    def run(argv, budget, input_bytes=None):
        slots = min(budget, deadline - monotonic())
        if slots <= 0:
            return None
        try:
            return runner(argv, timeout=slots, input=input_bytes)
        except (OSError, subprocess.TimeoutExpired):
            return None

    def check_service():
        proc = run(['/usr/bin/systemctl','show','--property=LoadState,ActiveState','nginx.service'], 1)
        if not proc or proc.returncode:
            return result('UNKNOWN','unit state not acquired')
        if b'LoadState=loaded' not in proc.stdout.splitlines():
            return result('UNKNOWN','nginx unit not loaded')
        for line in proc.stdout.splitlines():
            if line == b'ActiveState=active':
                return result('OK','nginx active')
            if line in (b'ActiveState=inactive', b'ActiveState=failed'):
                return result('FAIL','nginx inactive/failed')
        return result('UNKNOWN','nginx state unclear or transitional')

    def check_web():
        host = cfg['site_host']
        with tempfile.TemporaryDirectory(prefix='training-health-body-') as tmp:
            body = Path(tmp)/'body'
            proc = run(['/usr/bin/curl','-q','--noproxy','*','--proto','=https',
                        '--silent','--show-error','--connect-timeout','1','--max-time','2',
                        '--max-filesize','4096','--cacert',CA,'--resolve',f'{host}:443:127.0.0.1',
                        '-o',str(body),'-w','%{http_code}',f'https://{host}/'], 2.5)
            if not proc:
                return result('UNKNOWN','curl unavailable or outer acquisition deadline')
            if proc.returncode:
                # Known connection/transfer/TLS rejection classes, not local setup/I/O.
                measured = {7,18,22,28,35,51,52,55,56,60,63,83,90,91,92,95}
                state = 'FAIL' if proc.returncode in measured else 'UNKNOWN'
                return result(state,f'HTTPS curl_exit={proc.returncode}; endpoint/transfer rejection' if state=='FAIL' else f'local/unclassified curl acquisition error={proc.returncode}')
            if not re.fullmatch(rb'[1-5][0-9]{2}',proc.stdout):
                return result('UNKNOWN','invalid HTTP status measurement')
            with body.open('rb') as f:
                text = f.read(4097)
            return result('OK' if proc.stdout==b'200' and text==MARKER else 'FAIL',
                          f'status={proc.stdout.decode()} expected=200 exact_marker={text==MARKER}')

    def check_capacity():
        def read_field(field):
            proc = run(['/usr/bin/df','--output='+field,'--','/var/www/html'],1)
            return df_percent(proc.stdout) if proc and proc.returncode==0 else None
        return block_and_inode(read_field('pcent'),read_field('ipcent'),cfg['inode_limit'])

    def check_cert():
        host = cfg['site_host']
        leaf = run(['/usr/bin/openssl','s_client','-connect','127.0.0.1:443','-servername',host,
                    '-showcerts'],2.5,b'')
        if not leaf or leaf.returncode:
            return result('UNKNOWN','served leaf unavailable; see separate HTTPS trust observation')
        body = re.search(rb'-----BEGIN CERTIFICATE-----\r?\n[A-Za-z0-9+/=\r\n]{1,16384}-----END CERTIFICATE-----',leaf.stdout)
        if body is None:
            return result('UNKNOWN','served leaf missing')
        cert = run(['/usr/bin/openssl','x509','-noout','-enddate','-fingerprint','-sha256'],1,body[0]+b'\n')
        if not cert or cert.returncode:
            return result('UNKNOWN','leaf could not be parsed')
        match = re.fullmatch(rb'notAfter=([^\r\n]{1,60})\r?\n[\w-]+ Fingerprint=([A-Fa-f0-9:]{95})\r?\n?',cert.stdout)
        if not match:
            return result('UNKNOWN','expiry/fingerprint output malformed')
        end = datetime.strptime(match[1].decode('ascii'),'%b %d %H:%M:%S %Y GMT').replace(tzinfo=timezone.utc)
        seconds = int(end.timestamp()) - now
        return result('FAIL' if seconds <= 1209600 else 'OK',
                      f'leaf expires={end.isoformat()} remaining={seconds}s threshold=1209600 sha256={match[2].decode()}; trust assessed separately by web probe')

    backup_observation = {}

    def check_backup():
        proc = run(backup_command,5)
        if not proc:
            return result('UNKNOWN','backup verifier unavailable or deadline expired')
        if proc.returncode==4:
            return result('FAIL','no completed bundle on verified backup destination')
        if proc.returncode==5:
            return result('FAIL','selected completed bundle failed integrity verification')
        if proc.returncode:
            return result('UNKNOWN','mount/selection/read could not be verified')
        parsed = json.loads(proc.stdout)
        if type(parsed) is not dict or type(parsed.get('started_at')) is not int or type(parsed.get('completed_at')) is not int or parsed['started_at'] < 0 or parsed['started_at'] > parsed['completed_at']:
            return result('UNKNOWN','invalid capture start/completion')
        backup_observation['selection'] = parsed
        return freshness(now,parsed['completed_at'],cfg['freshness_seconds'])

    def check_rpo():
        # The same verified selection is cached: independent clocks, no duplicate I/O.
        parsed = backup_observation.get('selection')
        if parsed is None:
            return result('UNKNOWN','capture-start RPO unavailable; see backup verification')
        if parsed['completed_at'] > now:
            return result('UNKNOWN','capture-start not assessed: future completion clock')
        return freshness(now,parsed['started_at'],cfg['rpo_seconds'],'capture-start')

    for name, check in [('service',check_service),('web',check_web),('capacity',check_capacity),('certificate',check_cert),('backup',check_backup),('capture_rpo',check_rpo)]:
        try:
            results[name] = check()
        except (ValueError, KeyError, TypeError, OSError, OverflowError):
            results[name] = result('UNKNOWN','observation invalid/unavailable')
    return results


def publish_signal(spool, event):
    private_dir(spool)
    if any(i >= 1023 for i, _ in enumerate(spool.iterdir())):
        raise ValueError('spool full; use authorized review, never silent deletion')
    name = f"event-{event['observed_at']}-{uuid.uuid4().hex}.json"
    temporary = spool/('.'+name+'.pending')
    import os
    try:
        write_new(temporary,(json.dumps(event, sort_keys=True)+'\n').encode())
        fsync_dir(spool)
        os.link(temporary,spool/name,follow_symlinks=False)
        fsync_dir(spool)
    finally:
        temporary.unlink(missing_ok=True)
    return name


def run_health(cfg, state, runner, backup_command):
    private_dir(state)
    with lock(state/'.health.lock'):
        now = int(time.time())
        observations = probe(cfg,runner,backup_command,now)
        code = max(CODES[r['state']] for r in observations.values())
        event = {'job':'training-health','host':cfg['site_host'],'observed_at':now,
                 'operator':cfg['notification_operator'],'exit':code,'observations':observations,
                 'delivery':'local queue only; independent acknowledgment NOT recorded'}
        if code:
            try:
                event['signal'] = publish_signal(state/'signals',event)
            except (OSError,ValueError):
                event['signal'] = 'UNKNOWN: local spool write failed; inspect unit journal'
                code = 3
        event['exit'] = code
        print(json.dumps(event,sort_keys=True),flush=True)
        return code
