# Observe scheduled work: setup, evidence and solution

`observe.sh` is the saved scene 3 body; the saved scene 4 row is below. `synthetic.log`
is invented teaching input, NOT captured scheduler output. Read it without starting
anything: group literal `pid=` tokens, put START before matching END, compare times
and status. Which runs overlapped? What happened at 10:02 and to PID103?

Solution: 101 and 102 overlap 15s, 101 success0 and 102 failure2. No START at 10:02
is a gap, not proof of a missed launch until scheduler/boot/retention evidence is
checked. 103 is unknown/in progress because no closing record is supplied. PID
matching applies only within the observed short time range; reuse is possible.

## Authorized disposable guest only — optional live observation

Prerequisites: active cron, Bash client shell, no existing observer names/entry,
permission to read relevant logs. Check time and `systemctl is-active cron` in
the guest. If observe.sh, observe.log or observe.fail already exists (including a
symlink), stop and preserve it. In the guest, copy the provided observe.sh to
`$HOME/observe.sh`; use `sh -n "$HOME/observe.sh"` and `touch "$HOME/observe.log"`.
Save `crontab -l` output/status outside the guest before changing it; distinguish
“no crontab” from a read error. Add this one line via `crontab -e`:

```text
* * * * * /bin/sh "$HOME/observe.sh" >> "$HOME/observe.log" 2>&1
```

Confirm exactly one row with `crontab -l`. Run `tail -f "$HOME/observe.log"`. A
75s execution on a 60s schedule can overlap. After a real END status0, use
`: > "$HOME/observe.fail"` from another terminal, then observe an END status2
while the marker exists. Ctrl+C ends tail, not the scheduled job. Compare
`journalctl -u cron --since '20 minutes ago' -o short-iso --no-pager`, optionally
`journalctl -t CRON` for the same interval, and `journalctl --list-boots` with the
actual paired output. Only conclude a missed run with sufficient clock, boot and
retention evidence; cron launch does not show success.

Remove only the exact added row via `crontab -e`; verify with `crontab -l`, let
already-running observer finish and retain the log. Remove only the created
failure marker after those runs finish. Compare initial and final crontab,
preserving unrelated entries. For systemd comparison, use `systemctl list-timers
--all`, pick an actually listed timer and its service, inspect `systemctl status`
and the service `journalctl -u` in a recorded window. LAST is trigger evidence,
not success; an active oneshot need not start again at the next trigger. No actual
scheduler run, boot, overlap, missed execution or journal is claimed by static
parsing and the fictional log exercise.

Check the worked interpretation with `python3 -B check_observer.py`. It reports
`({'101': 0, '102': 2, '103': None}, [('101', '102', 15)])` against this fixture.
An unpaired START records unknown completion, not a successful job; the overlap
number uses the closed intervals in this supplied example, not a generalized
proof for logs with missing events. No scheduler access is used.
