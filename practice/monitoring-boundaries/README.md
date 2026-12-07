# Monitoring boundaries: offline decision-rule lab

Use this exercise after the [Module 11 monitoring worksheet](../../modules/11/lessons/04-build-lightweight-monitoring-checks/README.md) and before designing the final project's monitoring. You will distinguish an observed failure from a warning or an unverified result.

## Setup and exercise

Requires Python 3.10+ and the three files in this directory. From this directory, open `fixtures.json` in a text editor. Use only the supplied fictional observations; there is no scanner, live sampler, service install, or external dependency.

1. Before reading the `expected` fields, predict the four outcomes for each `observation` using the table below. Record the rule and measured value for each non-OK result.
2. Explain why a successful request exit with HTTP 301 is not an observed HTTP 200, and why nonempty backup bytes alone do not prove a successful backup.
3. Run the reference solution and the regression tests:

   ```sh
   python3 -B monitoring.py
   python3 -B -m unittest -v
   ```

4. In a disposable copy of the exercise, move the backup age in the healthy case from 93,599 to 93,600 seconds **without** changing the expected outcome. The evaluator should exit nonzero with `Mismatch for healthy`. Update only the expected backup result and rerun; all cases should now match. Use the unchanged original for the rest of the lesson.

| Check | Decision rules for this exercise |
|---|---|
| Web | Nonzero request exit → FAIL, including timeout. After a successful exit, compare the exact observed HTTP status with the expected status (200 by default). Missing or invalid evidence → UNKNOWN. |
| Storage | An observed block use at least 90%, or inode use at or above its declared limit (90% in the supplied fixtures), → FAIL even if the other measurement is missing. Otherwise require both readings and a valid inode limit; if incomplete → UNKNOWN. With complete evidence and no urgent failure, block use 80–89% → WARN. |
| Certificate | Readable expiry at or within 14 days (1,209,600 seconds), including already expired → FAIL. No valid expiry reading → UNKNOWN; investigate it rather than reporting healthy or claiming expiry. An expiry result is not proof of HTTPS trust or hostname matching. |
| Backup | With valid observations of a selected, known completed artifact, zero bytes or age at least 93,600 seconds → FAIL. A future completion time or missing measurement → UNKNOWN. Age 0 through 93,599 seconds with nonempty bytes → OK for freshness only. Confirm completion independently; do not use mtime alone as completion evidence. |

## Solution checks and next decisions

Read outcomes in the order **web / storage / certificate / backup**. `healthy` is all OK; `at-failure-boundaries` is all FAIL (the inode limit takes priority over the block warning); `unknown-is-not-healthy` is all UNKNOWN; `warning-and-request-error` is FAIL / WARN / FAIL / FAIL. Six unit tests should pass, including missing-evidence and exact-boundary cases. `UNKNOWN` needs follow-up; if one storage measurement is missing, retain any other observed urgent failure and record the missing measurement separately in the worksheet.

Use the worksheet to propose an operator response: confirm the exact expected response from the intended client; inspect the affected mount and inode growth; verify renewal and test HTTPS trust separately; or reconcile the backup job's completion evidence and verify its checksum and recovery scope. The commands in this exercise only compare fixture results; a zero program exit means the fixtures matched their expected outputs, **not** that the monitored server is healthy. No schedule, alert delivery, production measurements, or live M1 acceptance is demonstrated.
