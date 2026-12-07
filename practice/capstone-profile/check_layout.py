"""Own synthetic fixtures only: no lab/host files or arbitrary archive input."""
import hashlib
from pathlib import Path
import subprocess
import tarfile
import tempfile

PAGE = b'Training site ready\n'

def run():
    with tempfile.TemporaryDirectory(prefix='linux-course-layout-') as d:
        base = Path(d)
        source = base / 'source'
        contents = {'var/www/html/index.html': PAGE, 'etc/nginx/fixture.conf': b'# synthetic configuration\n', 'site/index.html': PAGE}
        for name, body in contents.items():
            dest = source / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(body)
        specs = [
            ('build', source, ['etc/nginx', 'var/www/html'], 'var/www/html/index.html', {'etc/nginx/fixture.conf','var/www/html/index.html'}),
            ('alternate', source, ['site'], 'site/index.html', {'site/index.html'}),
            ('module10-scheduled', source/'var/www', ['html'], 'html/index.html', {'html/index.html'}),
        ]
        for name, root, members, page, expected in specs:
            output = base / name
            output.mkdir()
            archive = output / f'{name}.tar.gz'
            subprocess.run(['tar','-C',str(root),'-czf',str(archive),*members],check=True)
            listing = subprocess.check_output(['tar','-tzf',str(archive)],text=True).splitlines()
            assert set(entry for entry in listing if not entry.endswith('/')) == expected
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            checksums = output / 'SHA256SUMS'
            checksums.write_text(f'{digest}  {archive.name}\n')
            subprocess.run(['sha256sum','--status','-c',str(checksums)],cwd=output,check=True)
            with tarfile.open(archive) as tar:
                entries = {item.name:item for item in tar if item.isfile()}
                assert set(entries) == expected
                for other, _, _, wrong_page, _ in specs:
                    if other != name:
                        assert wrong_page not in entries
                data = tar.extractfile(entries[page]).read()
            clean = output / 'isolated-page.txt'
            with clean.open('xb') as stream:
                stream.write(data)
            assert clean.read_bytes() == PAGE
            checksums.write_text(f'{"0"*64}  {archive.name}\n')
            assert subprocess.run(['sha256sum','--status','-c',str(checksums)],cwd=output).returncode != 0
            print(f'{name}: exact archive members, correct archive digest, wrong layout rejected, clean page bytes, wrong digest rejected')
    print('Offline only. No real VM recovery, service, access or permissions checked.')

if __name__ == '__main__':
    run()
