# SEnTRY verification map

This directory is the maintained source for verifying SEnTRY behavior. Read this index, then use the matching feature file.

## Baseline preconditions

- Install `scripts/requirements-actions.txt` and `requirements-dev.txt`.
- Run `python .cursor/skills/verify-sentry/scripts/doctor.py` and require exit 0.
- Drive the pipeline with a disposable `--output-dir` and `--state-dir`.
- Set `ANOMALY_USE_MODEL=false` unless the change under test is model loading.
- Never drive `Frontend/public/data` or `state/already_alerted.json` during verification.

## Driving conventions

- Start from a fresh temp directory unless the feature needs prior state.
- Treat every command as literal.
- Prefer the module public functions and `scripts/run_monitor.py` over private helpers.
- Restore nothing in the repo data files. Verification must not dirty them.

## Proof and skip reporting

- Capture the command, stdout, stderr, exit code, and `artifacts/report.json`.
- A score comparison must name both inputs and both scores.
- Dedup proof is a second pipeline run against the same state directory.
- Report an unreachable path with the attempted command and the unmet precondition.

## Feature entry contract

Each feature file starts with an H1 title and one paragraph. It then uses `Sub-features`, `How to get to it (user POV)`, `Driving it with verify-sentry`, and `Gotchas`.

## Features

- [Risk bands](./risk-bands.md) covers the 0-30 / 30-70 / 70-100 labels from `Frontend/AGENTS.md`.
- [Prompt injection](./prompt-injection.md) covers clean vs injection message scoring.
- [Money laundering](./money-laundering.md) covers clean vs mixer address scoring.
- [Pipeline outputs](./pipeline-outputs.md) covers the JSON files the dashboard reads.
- [Alert dedup](./alert-dedup.md) covers the second-run suppression of stable alerts.
