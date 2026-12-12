# 2. Use a Layered Troubleshooting Model

[Course index](../../../../README.md)

## Learning objective

Apply the supplied layered model to select the next test and identify the earliest layer that fails.

## Materials

- [Layered troubleshooting decision worksheet](resources/01-Layered-troubleshooting-decision-worksheet.txt) — Choose one discriminating test at a time and record the earliest observed failure.

## Check your understanding

You can choose the next diagnostic test logically and focus attention on the first failing layer.

## Next lesson

Next, correlate service status, journal evidence, resource observations and application behavior.

### Saved demonstration erratum

For the filesystem probe, use `sudo -u "$RUN_AS" test -r "$SITE_FILE"` with the verified service account and an absolute inventoried path. Do not pass `--` to unary `test`; `stat --` and `getent ahostsv4` remain valid. Preserve stderr so sudo failure is not mistaken for a readability result.
