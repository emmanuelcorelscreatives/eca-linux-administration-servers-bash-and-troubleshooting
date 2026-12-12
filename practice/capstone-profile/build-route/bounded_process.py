"""Bounded stdout+stderr acquisition. No shell; fixed callers choose executables.
Used by the deployed entry, not by documentation generation. Offline tests use
only disposable Python fixture producers, never service/network executables.
"""
import os
import selectors
import signal
import subprocess
import time

MAX_OUTPUT = 131072
MAX_INPUT = 32768


class OutputLimitError(OSError):
    pass


def run(argv, timeout, input=None, maximum=MAX_OUTPUT):
    if input is None:
        input = b''
    if type(input) is not bytes or len(input) > MAX_INPUT:
        raise ValueError('input exceeds acquisition bound')
    if not 0 < timeout <= 30 or not 1 <= maximum <= MAX_OUTPUT:
        raise ValueError('invalid acquisition budget')
    deadline = time.monotonic() + timeout
    process = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, start_new_session=True,
                               cwd='/', env={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C'})
    output = {1:bytearray(), 2:bytearray()}
    offset = 0
    total = 0
    finished = False
    try:
        with selectors.DefaultSelector() as selector:
            for stream, label in ((process.stdout,1),(process.stderr,2)):
                os.set_blocking(stream.fileno(), False)
                selector.register(stream, selectors.EVENT_READ, label)
            if input:
                os.set_blocking(process.stdin.fileno(), False)
                selector.register(process.stdin, selectors.EVENT_WRITE, 0)
            else:
                process.stdin.close()
            while selector.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(argv, timeout)
                for key, _ in selector.select(remaining):
                    if key.data == 0:
                        try:
                            offset += os.write(key.fd, input[offset:offset+4096])
                        except BrokenPipeError:
                            offset = len(input)
                        if offset == len(input):
                            selector.unregister(key.fileobj)
                            key.fileobj.close()
                    else:
                        block = os.read(key.fd, min(4096, maximum-total+1))
                        if not block:
                            selector.unregister(key.fileobj)
                            key.fileobj.close()
                            continue
                        total += len(block)
                        if total > maximum:
                            raise OutputLimitError('combined stdout/stderr bound exceeded')
                        output[key.data].extend(block)
            remaining = deadline-time.monotonic()
            if remaining <= 0:
                raise subprocess.TimeoutExpired(argv,timeout)
            code = process.wait(timeout=remaining)
        finished = True
        return subprocess.CompletedProcess(argv, code, bytes(output[1]), bytes(output[2]))
    finally:
        # Do not leave an inherited-pipe child alive when its producer exits early.
        if not finished:
            try:
                os.killpg(process.pid,signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
        for stream in (process.stdin,process.stdout,process.stderr):
            stream.close()
