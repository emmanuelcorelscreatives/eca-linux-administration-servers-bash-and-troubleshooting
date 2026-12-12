# Runnable Bash example: health-check probes

The original download is a lesson handout, not directly runnable. [health-check.sh](health-check.sh) is its exact extracted Bash body. Use `bash -n health-check.sh` to check syntax. Run `bash health-check.sh` only in a dedicated lab after checking the four configuration values with your instructor. It requires Bash, curl, GNU df, awk and readable systemd unit/journal status. Use an authorized lab HTTP URL and unit; you do not need to make service changes or grant new privileges to exercise the lesson.

The practice was run against stubbed commands, not systemd or a live endpoint. To interpret the output:

| Code | Summary | Meaning |
|---|---|---|
| 0 | OK | All checks reported OK under their limited probe definitions |
| 1 | WARN | Disk hit its threshold or visible journal errors were found |
| 2 | FAIL | HTTP probe failed or unit was inactive **or not checkable** by `is-active` |
| 3 | UNKNOWN | Disk or journal evidence could not be obtained/interpreted |

The summary uses the **highest numeric code**, so UNKNOWN can appear alongside a separate confirmed FAIL line. Always keep and inspect every probe line; UNKNOWN is not a downgrade of the known failure. The original service command does not distinguish an inactive unit from a command/permission error. Diagnose that separately before reporting the unit down. “No recent error entries visible” only describes journal entries this reader could see, not the absence of all service problems. An HTTP success is not a full functional/readiness check and this curl command does not follow redirects by default. Threshold is reached at 85%, not strictly above 85%.

For offline practice, write expected output and exit codes for all OK, disk exactly 85%, malformed disk output and a web failure plus unavailable journal. Compare with the table before using any lab endpoint. Do not equate classroom results with real service availability.

## Complete fail-closed fixture exercise

From this directory run `python3 -B run_fixtures.py` (Python 3, Bash and a POSIX
awk). Predict the four status lines and final code from the original
[operator matrix](../resources/03-Health-check-test-matrix-and-operator-note.txt)
first. The harness creates a fresh private directory, checks all tool bindings,
and compares all nine scenarios. It never falls back to real curl, systemctl,
journalctl or df. It uses the exact saved shell bodies, with a fixture-only copy
of the mock whose shebang selects Bash directly. The only non-mock command in
fixture PATH is awk. A missing/substituted fixture is an error, not a live test.
Expected: nine PASS lines and no system effects. An assertion failure preserves
case output in the error message; fix the practice input, not your host PATH.
The temporary directory is removed automatically. The live observations in the
operator note remain separate, NOT RUN by this exercise.
