# soup-ignition

Read PLAN.md first. Work one phase at a time and stop at each gate with a short report for Olivia.

- `make engine/spark` builds, `make test` checks (about 15 s). Needs a C compiler and the brotli library (`brew install brotli pkg-config` or `apt install libbrotli-dev`).
- `python3 scripts/sweep.py --langs bff dense4 --seeds 1-10 --epochs 4000 --out runs/x.jsonl` is resumable: rerun the same command to continue.
- `engine/spark enum langs/bff.lang 6 8 1` searches for the shortest replicators.
- `.lang` files: first line is mode (0 BFF-like, 1 SUBLEQ, 2 RSUBLEQ4), second head's start, always-loop flag. Then 256 op numbers, one per byte; op names are in the enum in `engine/spark.c`.

Rules
- Ignition means `ignited_epoch > 0`: at least 25% of sampled programs pass the copy test (takeover). This is the main outcome. `appeared_epoch` (5%) is secondary. Never use `entropy_epoch` as evidence of replication.
- `ignited_epoch: -1` means "not by the last epoch", not "never".
- Do not run held-out languages before the `prereg` tag exists, and do not edit predictions after it.
- Any engine change gets a test. Logs carry the engine hash; never pool runs across hashes.
- Report failures and nulls as plainly as successes. Say how many seeds sit behind every claim.
- No time limit on runs on this machine (Olivia, 25 Dec 2026). Bring a cost estimate before anything paid.
- `pilot/` came from an earlier engine that stopped at entropy >= 1. Keep it for reference only.
