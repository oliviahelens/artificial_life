# Predictions, locked before any held-out soup is run

26 December 2026. The commit tagged `prereg` holds this page, the scores, the analysis script and the held-out list. Nothing here changes after the tag; corrections go in a separate file, with reasons.

## Question

Can we tell from an instruction set alone how soon self-copying programs will take over a soup of random ones? Three scores compete. For all three, a higher score means "later".

| Score | What it measures | How it is computed |
|---|---|---|
| **H1, length** | Fewest working instructions in any program that copies itself | Exhaustive then random search (`scripts/h1.py`), no soup |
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

TABLE

Per-language chances are in `docs/predictions.csv`. They come from a model fitted to the training soups (`scripts/predict.py`).

- **Totals do not separate the theories.** Only the ranking does.
- **These counts can miss by a lot.** When one training family was left out, the count predicted from H2 was off by up to MISS.
- **Power:** if H2 is right to the extent the training soups suggest, the main test finds it in about POWER of simulated sweeps. If length is right, it wrongly favours H2 in FALSE. The simulation assumes H1 is measured without error.
- **Expected misses.** `inv_stub` copies only its first 10 bytes, so no score sees a copier (that takes 12), yet those fragments should spread and count as a takeover. The same could happen in the other languages of check B: `inv_brickwork`, `inv_conveyor`, `inv_crystal`, `inv_flood`, `inv_half_is_enough`, `inv_long_walk`, `inv_musical_chairs`, `inv_one_step_up`, `inv_palindrome`, `inv_stairs8`, `inv_two_routes`, `inv_two_way_street`, `mix_01`, `mix_02`, `mix_05`, `mix_29`.

## Secondary results, 95% intervals, reported whatever they show

1. Only languages with a known copier.
2. Pairs with equally short copiers, where length can only tie.
3. Pairs within 1 bit of each other: does length still say anything?
4. Pairs from different families.
5. Each family alone. No interval for `skew`, whose 16 languages are all near-identical; a weak one for `head_set`, with 6 groups.
6. Two other outcomes: first check with 25%, and with 5%, of programs copying themselves. Soups stop some time after a takeover and count as unknown from then on.
7. H3 against H2.
8. **H2 against a back-of-envelope version of it:** ops in the shortest copier × log2(256 / byte codes per op). In training this scored 0.772 against 0.799 for H2, and the gap could be chance (−0.011 to +0.088). So if H2 beats length but not this, the honest summary is "length plus how common the instructions are", and counting every possible copier added nothing we could show.
9. Predicted against observed number of takeovers per family (`scripts/predict.py --observed runs/heldout.jsonl`).

## Larger soups

Twenty held-out languages again at 131,072 programs, seeds 1-5, 16,000 epochs, to see whether the ranking holds at the 2024 paper's scale. They are evenly spaced in H2 rank among those from 14 to 40 bits (`scripts/scale.py --pick`):

LANGS

Reported by `scripts/scale.py`: each language's lateness at both sizes (mean over seeds 1-5 of log2 takeover epoch, with none counted as 32,000), their rank correlation, and C of each score at each size. Descriptive only.

## Known weaknesses

- **H1 is an upper bound.** A copier found in one language counts for its near-identical sisters only if it works there too. A longer search was made before the tag so that a poorly measured H1 would not hand H2 the win. SEARCH
- **H2 above 28 bits** is checked only by its own repeatability.
- **H3 was chosen on the training soups**, so its result there (0.82) flatters it. With each family left out of the choice in turn it was the same pick every time.
- **H1 and H2 agree more in the held-out families** (rank correlation RHO) than in training (RHOT), so there is less room to tell them apart.
- **Languages were built to make H1 and H2 disagree.** The size of any lead describes this collection, not programming languages in general. Check A guards against the crudest form of this.

## Training results, for comparison

125 languages, 1,250 soups, 773 takeovers. Same analysis script.

TRAIN

Tried and dropped: whether soups that get richer in working instructions over their first 1,024 epochs are taken over sooner. Most languages do get richer, but adding this made the ranking worse (0.735 to 0.693, on 70 languages, 2 short soups each).
