# Predictions, locked before any held-out soup is run

26 December 2026. The commit tagged `prereg` holds this page, the scores, the analysis script and the held-out list. Nothing here changes after the tag; corrections go in a separate file, with reasons.

## Question

Can we tell from an instruction set alone how soon self-copying programs will take over a soup of random ones? Three scores compete. For all three, a higher score means "later".

| Score | What it measures | How it is computed |
|---|---|---|
| **H1, length** | Fewest working instructions in any program that copies itself | Every sequence up to 5 instructions, then random search; each find retested in the language itself (`scripts/h1.py`). No soup |
| **H2, improbability** | −log2 of the chance that a random program copies itself | `tools/odds.c`, no soup |
| **H3, waiting time** | H2 − log2(chance that one copier founds a family) − log2(0.0154 + share of programs that receive at least 8 bytes from their partner in one meeting). The founding chance is taken as at least 0.001. | `waiting()` in `scripts/analyze.py`, no soup |

**H3 is not the stepping-stone measure we hoped for.** PLAN.md meant "the supply of partial copiers". On the training families pure measures of that kind did worse than H2 (at best 0.77 against 0.80). H3 is the best of 21 candidates there, and it is mostly H2 with a term for whether a copier survives.

## Data

- **Held out:** 119 languages in 4 families: `skew` (16), `head_set` (18), `mixture` (40), `invented` (45). None has ever been run in a soup.
- **Runs:** 10 seeds each (1-10), 16,384 programs, 16,000 epochs: 1,190 soups. Engine `939bce3d93f9`.

`python3 scripts/sweep.py --families skew head_set mixture invented --seeds 1-10 --epochs 16000 --log2n 14 --out runs/heldout.jsonl`

- **Outcome: takeover.** At least half the programs hold 8 or more bytes that came from one ancestor and were copied twice or more in the last 32 epochs, or at least 25% of programs pass the copy test, and it is still going 256 epochs later. One that starts in the last 256 epochs does not count. A soup without one counts as "later than 16,000", not "never".
- **Scores:** `runs/phase2_scores.jsonl` (H2, H3) and `runs/h1.jsonl` (H1). Eleven held-out languages have no known copier; all three scores put them last, tied.
- **Missing soups:** none are expected, since a rerun with the same seed gives the same soup. If one cannot be finished, I say so and ask Olivia before analysing anything.

## Main test

Concordance C: take every pair of soups from two different languages where we know which was taken over first. How often does the score call it? 0.5 is a coin toss. If the two scores are equal, it counts half. Pairs taken over at the same check, or neither taken over, are left out.

The test is the lead over length, C(H2) − C(H1) and C(H3) − C(H1), each with a 97.5% interval because there are two tries. Intervals resample languages, and near-identical ones (same instructions and head start) are drawn together. For each lead, the first line that fits is the verdict:

1. **Interval wholly above 0:** that score beats length. If it is also wholly below 0.05, the margin is too small to matter.
2. **Interval wholly below 0:** length is better.
3. **Interval includes 0 and ends below 0.05:** length is as good.
4. **Otherwise:** not shown either way.

If neither score beats length and both land on line 2 or 3, that supports the 2024 conjecture. If only one beats length, I say which, and that the other did not. H2 is the headline; H3 is the add-on.

**A win must also hold up in three checks** (95% interval above 0 in each). If it fails one, the claim is limited in the same sentence:

- **A. Only pairs whose shortest copiers differ**, so length always makes a call. If a win fails here, it comes only from languages that length cannot tell apart.
- **B. Without the 17 languages where fragments spread more than in any training language** (listed below).
- **C. Counting a takeover only if at least 5% of programs copied themselves at some check.** The takeover rule can be met by fragments too short to pass the copy test. In training that happened in 6 of 773 takeovers.

The analysis is run once, when all 1,190 soups are in. The script refuses to run before that, or if anything locked has changed:

`python3 scripts/analyze.py --final --scores runs/phase2_scores.jsonl --h1 runs/h1.jsonl --runs runs/heldout.jsonl`

## What I expect

Soups taken over, out of 10 per language:

| Family | Soups | If length (H1) | If improbability (H2) | If waiting time (H3) |
|---|---|---|---|---|
| `head_set` | 180 | 129 | 128 | 128 |
| `invented` | 450 | 325 | 363 | 360 |
| `mixture` | 400 | 279 | 277 | 279 |
| `skew` | 160 | 104 | 98 | 99 |
| **All** | **1,190** | **837** (766-895) | **866** (823-898) | **866** (832-898) |

Ranges hold 95% of simulated sweeps. If H2 is right, C should be near 0.85 for H2 and 0.78 for H1. If length is right, near 0.72 for H1 and 0.69 for H2.

Per-language chances are in `docs/predictions.csv`. They come from a model fitted to the training soups (`scripts/predict.py`).

- **Totals do not separate the theories.** Only the ranking does.
- **These counts can miss by a lot.** When one training family was left out, the count predicted from H2 was off by up to 51 soups of 180 (arithmetic: 152 predicted, 101 seen). Length missed by up to 78 of 240 (head start).
- **Power:** if H2 is right to the extent the training soups suggest, the main test finds it in all 200 simulated sweeps. If length is right, it wrongly favours H2 in none of 200. The simulation assumes H1 is measured without error.
- **Expected misses.** `inv_stub` copies only its first 10 bytes, so no score sees a copier (that takes 12), yet those fragments should spread and count as a takeover. The same could happen in the other languages of check B: `inv_brickwork`, `inv_conveyor`, `inv_crystal`, `inv_flood`, `inv_half_is_enough`, `inv_long_walk`, `inv_musical_chairs`, `inv_one_step_up`, `inv_palindrome`, `inv_stairs8`, `inv_two_routes`, `inv_two_way_street`, `mix_01`, `mix_02`, `mix_05`, `mix_29`.

## Secondary results, 95% intervals, reported whatever they show

1. Only languages with a known copier.
2. Pairs with equally short copiers, where length can only tie.
3. Pairs within 1 bit of each other: does length still say anything?
4. Pairs from different families.
5. Each family alone. No interval for `skew`, whose 16 languages are all near-identical; a weak one for `head_set`, with 6 groups.
6. Two other outcomes: first check with 25%, and with 5%, of programs copying themselves. Soups stop some time after a takeover and count as unknown from then on.
7. H3 against H2.
8. **H2 against a back-of-envelope version of it:** ops in the shortest copier × log2(256 / byte codes per op). In training this scored 0.772 against 0.799 for H2, and the gap could be chance (−0.015 to +0.098). So if H2 beats length but not this, the honest summary is "length plus how common the instructions are", and counting every possible copier added nothing we could show.
9. Predicted against observed number of takeovers per family (`scripts/predict.py --observed runs/heldout.jsonl`).

## Larger soups

Twenty held-out languages again at 131,072 programs, seeds 1-5, 16,000 epochs, to see whether the ranking holds at the 2024 paper's scale. They are evenly spaced in H2 rank among those from 14 to 40 bits (`scripts/scale.py --pick`):

`inv_anchor` `mix_21` `mix_38` `set_reset64_1` `inv_zebra` `inv_salmon` `set_h1ip_4` `inv_jostled_four` `set_h0ip_4` `set_reset_4` `skew_copy_8` `skew_copy_4` `skew_heads_8` `skew_heads_4` `skew_heads_32` `set_h1ip_1` `set_bothip_1` `skew_arith_8` `skew_loop_32` `set_exchange_1`

Reported by `scripts/scale.py`: each language's lateness at both sizes (mean over seeds 1-5 of log2 takeover epoch, with none counted as 32,000), their rank correlation, and C of each score at each size. Descriptive only.

## Known weaknesses

- **H1 is an upper bound.** A copier found in one language counts for its near-identical sisters only if it works there too. A poorly measured H1 would hand H2 the win, so before the tag I searched five minutes per instruction set, tried every sequence up to 5 instructions, and retested each find in up to a million layouts. That changed 13 of 244 length scores, 9 of them held out: 11 went down, 2 went up because the old find had passed only by luck. In training, C for H1 went from 0.602 to 0.600. Two held-out values (`inv_domino` 12, `mix_17` 6) come from the scoring runs and did not pass the retest.
- **H2 above 28 bits** is checked only by its own repeatability.
- **H3 was chosen on the training soups**, so its result there (0.82) flatters it. With each family left out of the choice in turn it was the same pick every time.
- **H1 and H2 agree more in the held-out families** (rank correlation 0.79) than in training (0.41), so there is less room to tell them apart.
- **Languages were built to make H1 and H2 disagree.** The size of any lead describes this collection, not programming languages in general. Check A guards against the crudest form of this.

## Training results, for comparison

125 languages, 1,250 soups, 773 takeovers. Same analysis script.

| | H1 | H2 | H3 | H2's lead | H3's lead |
|---|---|---|---|---|---|
| **Main** (97.5%) | 0.600 | 0.799 | 0.824 | +0.200 (+0.112 to +0.303) | +0.224 (+0.133 to +0.326) |
| Check A (95%) | 0.635 | 0.801 | 0.830 | +0.166 (+0.084 to +0.272) | +0.195 (+0.103 to +0.315) |
| Check C (95%) | 0.598 | 0.798 | 0.824 | +0.200 (+0.124 to +0.290) | +0.226 (+0.149 to +0.318) |
| Within 1 bit (95%) | 0.453 | 0.534 | 0.604 | | |

Check B removes no training language. "Within 1 bit" is secondary result 3: once improbability is held about equal, length did no better than a coin toss (0.388 to 0.525). H3 led H2 by +0.025 (+0.002 to +0.052).

Tried and dropped: whether soups that get richer in working instructions over their first 1,024 epochs are taken over sooner. Most languages do get richer, but adding this made the ranking worse (0.735 to 0.693, on 70 languages, 2 short soups each).
