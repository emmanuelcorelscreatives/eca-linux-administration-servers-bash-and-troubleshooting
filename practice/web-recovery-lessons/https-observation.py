"""NEW trusted web observation companion; does not change the M07 script."""
import argparse
import ipaddress
from pathlib import Path
import subprocess
import tempfile

MARKER = b'<h1>Training site: ready</h1>'


def observe(address, certificate, request=subprocess.run):
    if str(ipaddress.IPv4Address(address)) != address:
        raise ValueError('use a literal inventoried IPv4 address')
    if not certificate.is_absolute() or not certificate.is_file():
        raise ValueError('use the absolute path of the verified public certificate')
    with tempfile.TemporaryDirectory(prefix='training-https-') as work:
        body = Path(work) / 'body'
        try:
            r = request(['/usr/bin/curl', '-q', '--noproxy', '*', '--silent', '--show-error',
                         '--proto', '=https', '--connect-timeout', '3', '--max-time', '5',
                         '--max-filesize', '65536', '--cacert', str(certificate),
                         '--resolve', f'training.test:443:{address}', '--output', str(body),
                         '--write-out', '%{http_code}', 'https://training.test/'],
                        capture_output=True, timeout=7, check=False)
        except (OSError, subprocess.TimeoutExpired):
            return 3, 'UNKNOWN: curl could not complete a bounded observation'
        if r.returncode in (7, 28, 35, 51, 60):
            return 2, f'FAIL: connection, timeout or TLS verification from this client (curl {r.returncode})'
        if r.returncode or len(r.stdout) != 3 or not r.stdout.isdigit():
            return 3, f'UNKNOWN: probe error or invalid result (curl {r.returncode})'
        if r.stdout != b'200':
            return 2, f'FAIL: unexpected HTTP status {r.stdout.decode()}'
        if not body.is_file() or body.stat().st_size > 65536:
            return 3, 'UNKNOWN: response capture missing or oversized'
        if MARKER not in body.read_bytes():
            return 2, 'FAIL: HTTP 200 without the expected page marker'
        return 0, 'OK: verified training.test TLS, HTTP 200 and expected marker'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Authorized disposable training guest/client only')
    p.add_argument('address'); p.add_argument('public_certificate', type=Path)
    a = p.parse_args()
    try:
        rc, message = observe(a.address, a.public_certificate)
    except (ValueError, OSError) as e:
        rc, message = 3, f'UNKNOWN: {e}'
    print(message)
    raise SystemExit(rc)
