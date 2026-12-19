# Risk bands

SEnTRY maps a 0-100 Unified Risk Score onto Clean, Suspicious, and High Risk. Agents and the dashboard use those labels to decide whether to execute, review, or block.

## Sub-features

- `band-clean` maps scores through 30 to Clean / low.
- `band-suspicious` maps scores above 30 through 70 to Suspicious / medium.
- `band-high` maps scores above 70 to High Risk / high.

## How to get to it (user POV)

- Read a scored item in the dashboard tables.
- Read `label` and `severity` on any module JSON item.
- Follow the execution thresholds in `Frontend/AGENTS.md`.

## Driving it with verify-sentry

Preconditions:

- Doctor exits 0.

- **Map boundary scores.** Run `python .cursor/skills/verify-sentry/scripts/verify.py`. The `risk-bands` check passes only when 0 and 30 are Clean, 31 and 70 are Suspicious, and 71 and 100 are High Risk.
- **Proof.** `artifacts/report.json` contains `"name": "risk-bands"` with `"ok": true`.

## Gotchas

- Behavior-manipulation items in the pipeline use 35 and 70, not 30 and 70. Do not apply `score_to_label` to that module's labels.
- Alerting uses score >= 80, which is inside the High Risk band.
