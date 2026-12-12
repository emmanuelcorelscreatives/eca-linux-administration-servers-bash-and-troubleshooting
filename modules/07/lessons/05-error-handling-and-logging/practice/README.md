# Copy-report error and recovery exercise

Requires Bash and GNU cp/date. `copy-report.sh` is the exact saved handout body.
Work in a disposable new directory, not the real report location. Predict the
status and whether the log is ERROR or INFO before each trial.

```bash
SCRIPT="$PWD/copy-report.sh" # start in this practice directory
LAB=$(mktemp -d) || exit 1
(cd "$LAB" || exit 1
printf 'lab report\n' > 'source report.txt'
bash -n "$SCRIPT" || exit 1
bash "$SCRIPT"; printf 'status=%s\n' "$?"
bash "$SCRIPT" 'source report.txt'; printf 'status=%s\n' "$?"
mkdir out || exit 1
bash "$SCRIPT" 'source report.txt'; printf 'status=%s\n' "$?"
cmp 'source report.txt' out/report.txt
cat operations.log
)
printf 'Retained disposable evidence: %s\n' "$LAB"
```

Solution: usage plus ERROR/status2 for argument count; GNU cp emits an error
and the ERR trap logs operation plus status1 because `out/` is absent; after
creating `out/`, status0, byte-identical report and INFO/status0. Each log time
comes from that execution; never use an invented timestamp. The explicit usage
branch and ERR trap are different paths. Do not use `set -e` around the three
expected-status calls in the learner shell. If the disposable directory is not
fresh, start another (the script can replace its output). Keep the three log
rows and stdout/stderr, then remove only your private exercise directory after
review. No system logs, service, privileges or network required.
