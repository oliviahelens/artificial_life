# Phase 1 gate report

26 December 2026. Question: can the ignition test be trusted, and does the choice of test change which languages look best?

## Gate

| Requirement | Result |
|---|---|
| No false positive on no_copy | **Pass.** 0 of 10 seeds; no sampled program ever passed the copy test, and no material was ever passed on. |
| No false positive on adversarial soups | **Pass.** 87 built to fool the test (constant, periodic, palindromic, few different bytes, mostly ops, and random soups in 14 languages). Copiers peak at 0.4%, all in ca_half and copy_advance, where random programs can copy or nearly copy. Material passed on is 0 in every no_copy soup and high only in ca_half, where takeover really does happen within about 30 epochs. |
| Rankings survive threshold changes | **Pass, but on few languages.** See below. Only 7 of the 14 languages ever take over at this soup size; the rest tie at zero, so they test nothing. |

An independent check agrees: samples from 84 soups were mixed 1 to 8 into random programs. The 9 samples with copiers grew 2.7-6.3 times in 10 epochs; the other 75 grew at most 1.02 times.

## Do the thresholds matter?

Two studies, each 14 languages x 10 seeds x 16,384 programs x up to 16,000 epochs, with many versions of the rule applied to the same soups.

- **Copy test** (9 versions: match length, generations, shifts, tries, 2-50% of programs). At the 25% level the 8 new versions rank all languages identically. Across all levels at most 2 of 91 pairs swap. The old test, without shifts, caught 36 of 44 ignitions.
- **Copied material** (passed on over 16 or 32 epochs, at 30%, 50% or 70%). The same 44 takeovers within the logs and the same ranking every time.
- **Between the two measures**: requiring 25% copiers swaps 1 of 91 pairs. (These logs stop soon after takeover, so late arrivals are cut off; the table below is the fair comparison.)

**Final engine** (`939bce3d93f9`), seeds 11-20, 16,384 programs, 16,000 epochs, takeover rule below:

| Language | Takeovers of 10 |
|---|---|
| ca_half, half_start, dense4 | 10 each |
| dense2 | 6 |
| half_jump | 5 |
| copy_advance | 4 |
| always_loop | 1 |
| bff, no_arith, no_copy, no_head_back, one_copy, rsubleq4, subleq | 0 each (from the second study; not rerun on the final engine) |

Going by 25% copiers alone, on the same 70 soups (from the first study, engine `b83aded20f9a`, which ran every soup to its end): 44 takeovers instead of 46 (half_jump seed 19 and always_loop seed 18 never get there), and up to 3,584 epochs later (copy_advance seed 15). No pair of languages swaps rank between the two rules.

## What a hostile reviewer agent found, and what changed

| Finding | Fix |
|---|---|
| A few copiers can fill the soup with broken copies that cannot copy further. The copy test then says no takeover, or says it late, and how late depends on the language. | A second measure (see the proposed rule). |
| Programs whose copies drift a little each time pass, then die out. | The great-grandchild must sit within 2 bytes of where the ancestor sat. |
| Repeated noisy readings cross a threshold by luck. | A crossing is confirmed on 2,000 fresh programs. |
| Very short copiers in ca_half were missed. | A match needs 12 bytes, not 16. |

It failed to break the test with hidden or cooperating copiers, op-heavy soups, or the arithmetic languages. I reproduced the first finding with separate code.

## Change to the ignition rule (adopted by Olivia, 26 December 2026)

**Takeover = at least 50% of programs are made of recently copied material, or at least 25% can copy themselves; and it is still going 256 epochs later.** "Recently copied" means 8 or more different bytes from one ancestor, copied between programs at least twice in 32 epochs.

Neither half is enough alone. Copiers alone miss or delay takeovers where broken copies fill the soup. Copied material alone misses soups that freeze after takeover, because nothing more needs copying. "Still going" matters too: in copy_advance seed 16 copied material reached 80% of the soup and was gone within 64 epochs.

Both measures are logged, so either rule can be applied later without rerunning.

## Limits

- Copiers are tested one at a time on random food. Groups that copy only together would show up as copied material, not as copiers.
- Entropy above 1, held for 256 epochs, would have found the same 44 runs here. It still says nothing about copying: a one_copy soup crossed 1 with no copiers, and so did several dense4 soups in Phase 0.
- I fixed one analysis error after seeing the results: gaps in the log had been read as survival. This moved dense4 seed 16 from epoch 48 to 928.

## Data

`runs/phase1_grid.jsonl` (engine `b83aded20f9a`), `runs/phase1_trace.jsonl` (`9b890e01397b`), `runs/phase1_engine.jsonl` (`939bce3d93f9`). Scripts: `scripts/study.sh`, `phase1_grid.py`, `phase1_trace.py`.
