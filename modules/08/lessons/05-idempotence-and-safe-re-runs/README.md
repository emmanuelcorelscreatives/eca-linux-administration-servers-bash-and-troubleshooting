# 5. Idempotence and Safe Re-runs

[Course index](../../../../README.md)

## Learning objective

Modify a supplied maintenance task so consecutive runs produce the intended state without duplicate or corrupted results.

## Materials

- [Repeat-safe maintenance practice files](resources/01-Repeat-safe-maintenance-practice-files.txt) — Create the duplicate practice file, inspect the unsafe append, run the replacement task twice, and compare the published file.

## Check your understanding

You can design maintenance that converges on the intended state instead of duplicating or corrupting it.

## Next lesson

Next, schedule a bounded maintenance task and verify its result, logs, locking and failure behavior.

- [Runnable repeat-safe task and isolated verification](practice/README.md) — exact source extraction; temporary HOME test, serial scope and file-metadata limits.
