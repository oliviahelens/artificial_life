# Phase 2 gate report

26 December 2026. Question: do we have enough languages where "shortest copier" (H1) and "likeliest copier" (H2) make different predictions?

## Gate

| Requirement | Result |
|---|---|
| H1 and H2 disagree on at least 60 language pairs | **Pass.** 3,558 of 26,335 pairs: one language has the shorter copier, the other the likelier one, by more than 1 bit and 2 standard errors. 351 of these are inside one family. |
| ...with room for error in the scores | **Pass.** 1,486 pairs are left if the gap must be 6 bits (64 times likelier), 1,000 at 8 bits. |
| ...where it matters | 1,429 pairs between two training languages, 671 between two held-out ones. |

No soup has been run on any held-out language. Six training languages match ones already run in Phases 0 and 1 (dens_1, dens_2, dens_4, head_64_1, loop_always_1, copy_01_1 are bff, dense2, dense4, half_start, always_loop, one_copy). Numbers are from two scoring seeds per language, plus two more for the 54 whose first two scores differed by over 1 bit.

## The languages

244 languages in 10 families. Six are for training (125 languages): density, head start, copy style, loop rule, arithmetic, jump. Four are held out (119): skewed density, head sets, random mixtures, and 45 invented freely by agents.

- **No known copier: 14** (three swap-only languages, four invented, seven mixtures). For swap-only this is expected, since swapping never adds a copy. For the others it means none was found.
- **Improbability runs from 0 to 69 bits, but not evenly:** 127 of 230 languages sit between 16 and 28 bits. PLAN.md asked for an even spread.
- **3,457 pairs have equally short copiers but differ by more than 3 bits.** These are the cleanest test of H2.
- **H1 and H2 are still related:** rank correlation 0.69 overall, 0.41 in the training families, 0.79 in the held-out ones. The held-out test therefore has less power to separate them than the training one.

## How the scores are made

- **H1, fewest ops:** a search over every sequence up to 5 ops, then random searches for still shorter copiers. Each find is tried in the language itself, in up to a million layouts, and must pass the copy test in at least half of 100 repeats. It is still an upper bound. (Updated the evening of 26 December; see below. The figures above use the final values.)
- **H2, bits:** −log2 of the chance that a random program copies itself. Two methods are combined: planting known copiers in random programs, and growing copiers in stages from random ones. A copier must pass the copy test, then again in 2 of 3 repeats.

**Check against plain random drawing**, for languages common enough to test that way (hits in brackets):

| Language | Estimator, bits | Plain drawing, bits |
|---|---|---|
| dens_24 | 18.2 | 18.1 (91) |
| dens_8 | 18.4 | 18.5 (115) |
| mix_05 | 20.6 | 20.6 (66) |
| dens_4 | 20.8 | 20.7 (14) |
| dens_3 | 22.7 | 22.0 (18) |

**Repeatability**, first two seeds: median difference 0.1 bits below 16 bits, 0.4 at 16-24, 0.8 at 24-32, 1.4 at 32-40. The worst cases are 3-6 bits, and 11 for inv_conveyor. The error each run claims for itself is too small, so I use the spread between seeds.

## What went wrong

- **The first estimator was wrong and its scores were thrown away.** It put dens_3 at 27.4 bits when plain drawing gives 22, because it missed messy copiers. I stopped it at 103 of 488 scores and rebuilt it.
- **Some scraps passed the copy test by luck**, about 1 time in 50, and were common enough to swamp the count. Hence the repeats.
- **An estimate just above certainty was read as "no copier"** (one language), and my first fix then read some failed runs as certainty. Both are fixed and tested; no reported figure was affected.
- **Length scores were too high in places, which favoured H2.** At first a copier counted for every language with the same ops, even where it did not work. My first fix tested each in the language itself, but in only 900 layouts, and so threw out real copiers that need a rare one. The final version changed 13 of 244 scores from that fix, 9 of them held out (`inv_crystal` went from 4 to 1). All of this happened before any held-out soup.

## Limits

- Above about 28 bits nothing checks the estimator except its own repeatability.
- H2 counts copiers in *random* programs. Soups also change by copying and mutation; that is H3's business.
- "Copier" means one program copying itself on random food. Pairs that copy only together are not counted.

## Data

`runs/phase2_scores.jsonl`, `runs/h1.jsonl` (final H1, made from `runs/phase2_h1.jsonl`, `runs/phase2_h1_long.jsonl` and `runs/phase2_h1_every.jsonl`), `runs/phase2_plain.jsonl` (plain drawing), `runs/phase2_scores_old_estimator.jsonl` (discarded). Scripts: `tools/odds.c`, `tools/layouts.c`, `scripts/score.py`, `scripts/h1.py`, `scripts/gate2.py`. Languages: `langs/families.csv`; held-out list: `langs/heldout.txt`.
