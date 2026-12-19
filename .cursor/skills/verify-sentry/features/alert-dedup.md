# Alert dedup

SEnTRY writes an alert when a score is at least 80, then stores a hash in the state file so the same module, entity, and severity does not alert again within 24 hours.

## Sub-features

- `dedup-first` emits alerts for stable high-risk demo items.
- `dedup-second` suppresses those same prompt-injection and AML alerts on the next run.

## How to get to it (user POV)

- Run the pipeline twice against the same state directory.
- Read `latest-alerts.json` after each run.

## Driving it with verify-sentry

Preconditions:

- The first pipeline run in `verify.py` has already written isolated output and state.

- **Run again.** `verify.py` runs the pipeline a second time against the same temp state directory.
- **Proof.** The `alert-dedup` check passes only when the first run produced prompt-injection or AML alerts and the second run does not repeat those same module and entity IDs.

## Gotchas

- Transaction anomaly demo data is random, so anomaly alerts can change between runs. Dedup proof uses the seeded prompt-injection and AML items.
- The injection sample at score 75 does not alert. The guaranteed-APY sample and the mixer address do.
