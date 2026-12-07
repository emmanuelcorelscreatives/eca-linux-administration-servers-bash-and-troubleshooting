# Runnable Bash example: inspect a temporary copy

The adjacent resource is a lesson handout with a header and footer. Use the clean [inspect.sh](inspect.sh) in this directory, not the handout as a shell program. Requires Bash and standard GNU utilities (`mktemp`, `cp`, `wc`, `rm`). No elevated privileges needed.

Use a disposable working directory, copy `inspect.sh` into it, and run:

```bash
printf 'one\ntwo\n' > 'sample notes.txt'
bash -n inspect.sh
bash inspect.sh 'sample notes.txt'
```

Expected: a temporary-copy path followed by `Line count: 2` and exit 0. Check the printed temporary path after the run: the cleanup trap removes it on shell exit. The original file is not modified. A nonempty file without a final newline can report fewer lines than visually expected because `wc -l` counts newline characters.

Try a nonexistent path, an empty file, a directory and an absent argument. Each returns exit 2 with a validation or usage message. A copy failure returns 1 and removes the scratch file. Classroom inputs should be ordinary files you control, not changing or privileged files. This is not a hardened validator for untrusted filesystem races. Never set temporary paths or run destructive test commands on a shared host.
