# Backup sees committed state, not another session’s pending insert

Use the original resource for the interactive `sqlite3` CLI exercise. A Python 3
standard-library alternative is `python3 check_snapshot.py`. It runs the actual
SQLite online backup API behind the exercise, with independent writer and reader
connections in a fresh temporary directory (no sudo or CLI package required).

Before committing the third row, the writer sees three while the independent
reader and its backup see two. After commit, the live reader sees three and the
archived copy still has the two original subjects. Integrity `ok` checks SQLite
structure, not whether the backup includes the intended time or business scope.

The check is for this controlled single-writer fixture. It does not certify
backups under arbitrary locks, long-running writers or multi-database application
consistency. An error is not a completed backup. Inspect the selected recovery
point, verify expected contents, and record observations separately from these
expected outputs. No real application or service is connected.
