---
name: verify-sentry
description: Drive the SEnTRY monitoring pipeline and module scorers, then capture pass/fail evidence. Use when verifying SEnTRY scoring, alerts, JSON outputs, or a change to scripts/.
---

# Verify SEnTRY

SEnTRY's primary surface is the CLI pipeline in `scripts/run_monitor.py`. The Next.js dashboard reads the JSON that pipeline writes. There is no always-on server in the default path.

Two verification runs can proceed together if each run uses its own `--output-dir` and `--state-dir`. Never write verification output into `Frontend/public/data` or `state/already_alerted.json`.

## Launch

Install pipeline and check dependencies once:

```bash
python -m pip install -r scripts/requirements-actions.txt
python -m pip install -r requirements-dev.txt
```

The pipeline is a short-lived CLI. Launch means one isolated run:

```bash
python scripts/run_monitor.py --output-dir /tmp/sentry-verify-$RUN_ID/data --state-dir /tmp/sentry-verify-$RUN_ID/state
```

Ready means the process exits 0 and prints JSON with `"status": "success"`. Set `ANOMALY_USE_MODEL=false` unless the change under test is the autoencoder path.

## Doctor

```bash
python .cursor/skills/verify-sentry/scripts/doctor.py
```

Exit 0 means Python 3.11+, required files, and pipeline imports are present. Run this first when a later step fails.

## Drive

Full behavioral check:

```bash
python .cursor/skills/verify-sentry/scripts/verify.py
```

The script scores a clean swap against a prompt-injection message, scores a clean address against a mixer address, runs the pipeline twice in a temp directory, and checks alert dedup. Read `features/README.md` before driving a single feature.

## Evidence

Proof artifacts land in `.cursor/skills/verify-sentry/artifacts/`:

- `report.json` with every check name, pass/fail, and detail
- `doctor.json`
- copied pipeline JSON from the isolated run
- scorer outputs for the injection and AML comparisons

A passing run exits 0 and prints `PASS` lines plus the JSON report. Capture the command, stdout, and `report.json`. Do not treat a successful import as proof of scoring behavior.

## Cleanup

```bash
python .cursor/skills/verify-sentry/scripts/cleanup.py
```

This deletes `/tmp/sentry-verify-*` scratch directories. It leaves `.cursor/skills/verify-sentry/artifacts/` in place.

## Helpers

All helpers are executable:

- `scripts/doctor.py` checks the checkout
- `scripts/verify.py` runs the full behavioral suite
- `scripts/cleanup.py` removes scratch directories
