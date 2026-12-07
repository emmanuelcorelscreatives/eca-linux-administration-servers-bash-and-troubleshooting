# 4. Set Up a Safe Practice Environment

[Course index](../../../../README.md)

## Learning objective

Create or verify a recoverable lab baseline with a snapshot, console access, SSH access and an initialized change log.

## Materials

- [Lab baseline and recovery checklist](resources/01-Lab-baseline-and-recovery-checklist.txt) — Record the access and recovery checks before making training-server changes.

- [Lab baseline and snapshot-probe erratum](../../../../practice/lab-baseline/README.md#lesson-4-erratum-prove-the-restore-with-the-same-probe) — Use `test ! -e`, not `test! -e`, and check for a dangling symlink. Capture the result from the restored guest, then repeat console and SSH checks.

## Check your understanding

Your practice environment now has a recovery path and a record of administrative changes.

## Next lesson

Next, turn the vague phrase “the server works” into concrete operational checks.
