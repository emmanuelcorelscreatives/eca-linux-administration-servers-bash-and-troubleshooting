# 3. Edit Configuration Safely

[Course index](../../../../README.md)

## Learning objective

Edit a configuration copy, validate it and demonstrate a reversible activation sequence.

## Materials

- [NGINX configuration-change practice commands](resources/01-NGINX-configuration-change-practice-commands.txt) — A compact command sequence for repeating the demonstrated edit and rollback on the practice server.

## Check your understanding

You can make a configuration change that is backed up, validated and reversible.

## Next lesson

Next, locate relevant files and compare content using search, diff and checksum tools.

## Activation failure and rollback practice

[Immediate rollback gates and offline exercise](practice/README.md) completes
scene 9's failure branch: if the installed-file test fails, restore the backup
before any candidate reload. It also covers reload/endpoint failure and a failed
recovery. The original resource and saved narration remain unchanged.
