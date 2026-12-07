# 6. Milestone 7: Schedule Maintenance

[Course index](../../../../README.md)

## Learning objective

Schedule the project health check and one maintenance task with observable output, bounded execution and verified overlap prevention.

## Materials

- [Scheduled maintenance example](resources/01-Scheduled-maintenance-example.txt) — Install the existing health check, create the shared bounded and locked runner, and define both systemd services and timers.
- [Run and evidence commands](resources/02-Run-and-evidence-commands.txt) — Check both service runs, preserve their journal evidence, and test failure and overlap without altering the scheduled jobs.

## Check your understanding

Your scheduled work is observable, repeatable and protected from unsafe overlapping execution.

## Next lesson

Next, configure the supplied web server to listen on a documented address and serve a known page.

- [Extracted scheduler files and non-installing checks](practice/README.md) — actual temporary-lock and calendar tests; installed timer execution remains a separate lab check.
