# Pipeline outputs

The monitoring pipeline scores demo inputs and writes the JSON files the dashboard fetches from `/data`.

## Sub-features

- `pipe-run` exits 0 and reports `"status": "success"`.
- `pipe-files` writes summary, alerts, and one file per module.
- `pipe-rank` keeps the seeded injection and mixer samples above the clean samples.

## How to get to it (user POV)

- Run `python scripts/run_monitor.py --output-dir Frontend/public/data --state-dir state`.
- Open the dashboard and confirm each module table has rows.

## Driving it with verify-sentry

Preconditions:

- Doctor exits 0.
- Use a temp output directory, not `Frontend/public/data`.

- **Run the pipeline.** `verify.py` runs `scripts/run_monitor.py` with isolated directories and `ANOMALY_USE_MODEL=false`.
- **Proof.** `artifacts/summary.json` lists the four module keys, and `artifacts/prompt-injection.json` plus `artifacts/money-laundering.json` keep the seeded high-risk samples above the clean samples.

## Gotchas

- Demo transaction scores are random. Do not assert exact anomaly scores.
- A missing model artifact falls back to heuristic anomaly scoring. That is expected when `ANOMALY_USE_MODEL=false`.
