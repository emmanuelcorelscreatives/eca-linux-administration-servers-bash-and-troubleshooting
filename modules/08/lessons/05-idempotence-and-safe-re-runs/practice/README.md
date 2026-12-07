# Repeat-safe maintenance: execute the exact practice script

The [safe-task.sh](safe-task.sh) file is an exact extraction of the lesson's
replacement task, not its deliberately unsafe append. It creates a complete
known two-host configuration, compares it, and replaces only when needed.

## Safe local exercise

Requirements: Bash, Python3.9+, GNU coreutils and diffutils. Run:

```sh
python3 check_repeat_safe.py
```

This runs the script against a fresh **temporary HOME**. It checks the duplicate
starting file, exact desired bytes, second-run inode/mtime/mode preservation,
cleanup, missing file, symlink/directory rejection and comparison-error safety.
It neither edits your real home nor installs a scheduler or changes services.
The test deliberately injects one failed `cmp` command only in its temporary PATH.

If running the script manually with `bash safe-task.sh`, it really writes
`$HOME/maintenance-lab/targets.conf`. Use a disposable practice account/directory
and preserve anything already there; do not point HOME at a production account.

## Scope and limits

The desired state **replaces the full file**; it does not merge unrelated host
entries. Review scope before using this pattern on any real configuration.
The temporary file is mode0600 by mktemp's normal default, and replacement uses
that new file's metadata. A pre-existing broader mode is not automatically
preserved; decide required mode/ownership before adapting this task.

This serial exercise does not lock concurrent writers or defend a hostile,
shared or symlinked parent directory. The explicit check rejects a target
symlink, but it does not authenticate every path component or prevent TOCTOU
races. Use a private owned practice directory. Same-directory rename avoids
readers seeing a partially written replacement; it is not proof of persistence
after power loss and is not an application transaction. Idempotence means the
second successful run leaves the intended state unchanged, not that any rerun
is safe despite changing inputs, authority or concurrent work.
