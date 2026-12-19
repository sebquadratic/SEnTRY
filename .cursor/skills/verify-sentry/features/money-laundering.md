# Money laundering

AML scoring reads counterparty topology and returns a 0-100 risk score plus reason codes.

## Sub-features

- `aml-clean` scores a low fan-out address with no mixer contact as Clean.
- `aml-mixer` scores a high fan-out address with mixer contact as High Risk.
- `aml-rank` ranks the mixer address above the clean address.

## How to get to it (user POV)

- Open the dashboard AML table after a pipeline run.
- Read `Frontend/public/data/money-laundering.json`.

## Driving it with verify-sentry

Preconditions:

- Doctor exits 0.

- **Score both addresses.** Run `python .cursor/skills/verify-sentry/scripts/verify.py`. The `money-laundering` check scores `0xaB3f...221C` and `0xDEAD...BEEF`.
- **Proof.** `artifacts/money-laundering.json` shows the mixer score above the clean score and includes `direct mixer contact`.

## Gotchas

- Demo address `addr-0000` is the clean sample. `addr-0002` is the mixer sample.
- `generate_demo_addresses` mutates its sample dicts. Score explicit fixtures when comparing addresses.
