# Predictions, locked before any held-out soup is run

26 December 2026. The commit tagged `prereg` holds this page, the scores, the analysis script and the held-out list. Nothing here changes after the tag; corrections go in a separate file, with reasons.

## Question

Can we tell from an instruction set alone how soon self-copying programs will take over a soup of random ones? Three scores compete. For all three, a higher score means "later".

| Score | What it measures | How it is computed |
|---|---|---|
| **H1, length** | Fewest working instructions in any program that copies itself | Exhaustive then random search, pooled over languages that share instructions and head start |
| **H2, improbability** | −log2 of the chance that a random program copies itself | `tools/odds.c`, no soup |
| **H3, waiting time** | H2 − log2(chance that one copier founds a family) − log2(0.0154 + share of programs that receive at least 8 bytes from their partner in one meeting) | `waiting()` in `scripts/analyze.py`, no soup |

**H3 is not the stepping-stone measure we hoped for.** PLAN.md meant "the supply of partial copiers". On the training families such measures did worse than H2 (at best 0.77 against 0.80). H3 is the best of 21 candidates there, and it is mostly H2 with a term for whether a copier survives.

## Data

- **Held out:** 119 languages in 4 families: `skew` (16), `head_set` (18), `mixture` (40), `invented` (45). None has ever been run in a soup.
- **Runs:** 10 seeds each (1-10), 16,384 programs, 16,000 epochs: 1,190 soups. Engine `939bce3d93f9`.
- **Outcome:** `takeover_epoch`. At least 50% of programs are made of recently copied material, or at least 25% copy themselves, and it is still going 256 epochs later. A soup without one counts as "later than 16,000", not "never".
- **Scores:** `runs/phase2_scores.jsonl`, `runs/phase2_h1.jsonl`, `runs/phase2_h1_long.jsonl`. Eleven held-out languages have no known copier (**TO CHECK**); all three scores put them last.

## Main test

Concordance C: over all pairs of soups from two different languages where it is known which was taken over first, how often does the score call it? 0.5 is a coin toss. Ties count half.

**H2 beats length if the 97.5% interval for C(H2) − C(H1) lies above 0. The same goes for H3.** The level is 97.5% because there are two tries. Intervals resample languages, and near-identical ones (same instructions and head start) are drawn together.

- **Interval includes 0:** not shown either way.
- **Interval below 0:** length is the better score.
- **Both intervals below +0.05:** length is as good for practical purposes, which supports the 2024 conjecture.

The analysis is run once, when all 1,190 soups are in:

`python3 scripts/analyze.py --scores runs/phase2_scores.jsonl --h1 runs/phase2_h1.jsonl runs/phase2_h1_long.jsonl --runs runs/heldout.jsonl`

## What I expect

TABLE

Per-language chances are in `docs/predictions.csv`. They come from a model fitted to the training soups (`scripts/predict.py`).

- **Totals do not separate the theories.** Only the ranking does.
- **These counts can miss by a lot.** When one training family was left out, the count predicted from H2 was off by up to MISS.
- **Power:** if H2 is right to the extent the training soups suggest, the main test finds it in about POWER of simulated sweeps. If length is right, it wrongly favours H2 in under 1%.

## Secondary results, 95% intervals, reported whatever they show

1. Only languages with a known copier.
2. Pairs with equally short copiers, where length can only tie.
3. Pairs whose shortest copiers differ, where length always makes a call. This is its fairest trial.
4. Pairs within 1 bit of each other: does length still say anything?
5. Pairs from different families, and each family alone.
6. Two other outcomes: first epoch with 25%, and with 5%, of programs copying themselves.
7. H3 against H2.
8. Predicted against observed number of takeovers per family.

## Larger soups

Twenty held-out languages again at 131,072 programs, seeds 1-5, 16,000 epochs, to see whether the ranking holds at the 2024 paper's scale. They are evenly spaced in H2 rank among those between 14 and 40 bits; rarer or commoner ones would all give the same answer.

LANGS

Reported: C of each score among these languages at both sizes, and the rank correlation between the two sizes. Descriptive only.

## Known weaknesses

- **H1 is an upper bound.** A longer search was made before the tag so that a poorly measured H1 would not hand H2 the win. SEARCH
- **H2 above 28 bits** is checked only by its own repeatability.
- **H3 was chosen on the training soups**, so its result there (0.82) flatters it. With each family left out of the choice in turn it was the same pick every time.
- **H1 and H2 agree more in the held-out families** (rank correlation RHO) than in training (RHOT), so there is less room to tell them apart.
- **Languages were built to make H1 and H2 disagree.** The size of any lead describes this collection, not programming languages in general. Result 3 above guards against the crudest form of this.

## Training results, for comparison

125 languages, 1,250 soups, 773 takeovers. Same analysis script.

TRAIN

Tried and dropped: whether soups that get richer in working instructions over their first 1,024 epochs are taken over sooner. Most languages do get richer, but adding this made the ranking worse (0.735 to 0.693, on 70 languages, 2 short soups each).
