# 3. Database or Application-Aware Backup

[Course index](../../../../README.md)

## Learning objective

Create a consistent backup of the supplied application using its supported export or stop-and-copy method and explain why the result is consistent.

## Materials

- [Consistent application-backup lab](resources/01-Consistent-application-backup-lab.txt) — Repeat the disposable SQLite demonstration without touching a running application.
- [Application-state capture record](resources/02-Application-state-capture-record.txt) — Document why a particular application backup was consistent and what it included.

## Check your understanding

You can capture application state in a way that avoids an internally inconsistent backup.

## Next lesson

Next, separate backup copies from the server and protect archives from unauthorized access.

- [Runnable isolated SQLite snapshot exercise](practice/README.md) — actual independent connections, committed-state backup and integrity check.

## Complete source-context practice route

[Web/TLS and backup/recovery exercises, solutions and evidence limits](../../../../practice/web-recovery-lessons/README.md). Original demonstrations and alternate profiles remain unchanged.
