# 6. Milestone 6: Build a Health Check

[Course index](../../../../README.md)

## Learning objective

Create a safe health-check script that identifies failed web, disk, service or recent-error checks and returns documented exit codes.

## Materials

- [health-check.sh](resources/01-health-check.sh) — Complete read-only health-check script; edit the four configuration values for the training server before a live run.
- [mock-tool and fixture commands](resources/02-mock-tool-and-fixture-commands.txt) — Exercise healthy, warning, failure, unknown, and combined outcomes without changing the real service, disk, or journal.
- [Health-check test matrix and operator note](resources/03-Health-check-test-matrix-and-operator-note.txt) — Provide expected fixture outcomes and a concise guide to running and interpreting the live check.

- [Runnable Bash copy and expected behavior](practice/README.md) — Original handout retained; test in an isolated practice environment.

## Check your understanding

You have a tested health-check script that fails clearly and tells the operator which condition needs attention.

## Next lesson

Next, compare cron and systemd timers to choose the right way to run maintenance automatically.
