# Phases 4 and 5: the held-out result

27 December 2026. 119 held-out languages, 10 seeds each: 1,190 soups, 843 takeovers. The locked analysis ran once, after every soup was in and with nothing locked changed since the `prereg` commit. Full output: `docs/phase5_output.txt`.

## Verdict

**Improbability (H2) beats length (H1) at telling which language is taken over first. So does waiting time (H3).** Both wins hold in all three checks. The size of the lead depends on the collection: without the 16 languages designed to split H1 from H2 it is +0.061 (0.024 to 0.105), a figure worked out afterwards.

| | H1, length | H2, improbability | H3, waiting time | H2's lead | H3's lead |
|---|---|---|---|---|---|
| **Main** (97.5%) | 0.752 | 0.838 | 0.859 | **+0.086** (+0.048 to +0.138) | **+0.106** (+0.067 to +0.166) |
| Check A: shortest copiers differ (95%) | 0.783 | 0.847 | 0.865 | +0.064 (+0.033 to +0.107) | +0.082 (+0.049 to +0.134) |
| Check B: without 17 fragment-spreading languages (95%) | 0.728 | 0.826 | 0.850 | +0.098 (+0.061 to +0.147) | +0.122 (+0.085 to +0.183) |
| Check C: at least 5% copied themselves (95%) | 0.764 | 0.852 | 0.872 | +0.087 (+0.054 to +0.134) | +0.108 (+0.074 to +0.163) |

The figures are concordance: the share of soup pairs put in the right order, where 0.5 is a coin toss.

- **We predicted about 0.85 for H2 and 0.78 for H1 if H2 was right**, against 0.69 and 0.72 if length was. We saw 0.84 and 0.75.
- **The lead is smaller than in training** (+0.200 there). That was expected, because the two scores agree more in these families.
- **The lead could be small.** The interval starts at +0.048, just under the 0.05 we had set as the smallest margin that matters.
- **Length is not useless.** It orders 75% of pairs correctly, so the 2024 conjecture points the right way. But between languages within 1 bit of each other it did no better than a coin toss: 0.522 (0.430 to 0.603).

Separate code that shares nothing with `analyze.py` gave the same three figures on the same 611,832 pairs, twice. Further checks made for the review are in `scripts/review.py`, and wording errors in the locked page are in `docs/corrections.md`.

## Secondary results (95%)

| | H1 | H2 | H3 | H2's lead | H3's lead |
|---|---|---|---|---|---|
| 1. Languages with a known copier (108) | 0.717 | 0.819 | 0.843 | +0.101 (+0.061 to +0.157) | +0.126 (+0.083 to +0.191) |
| 2. Equally short copiers | 0.500 | 0.769 | 0.811 | +0.269 (+0.130 to +0.374) | +0.311 (+0.193 to +0.406) |
| 3. Within 1 bit | 0.522 | 0.564 | 0.672 | +0.042 (−0.073 to +0.148) | +0.150 (+0.038 to +0.317) |
| 4. Different families | 0.752 | 0.844 | 0.859 | +0.092 (+0.057 to +0.150) | +0.107 (+0.071 to +0.172) |
| 5. `head_set` alone (18, in 6 groups) | 0.675 | 0.822 | 0.850 | +0.147 (+0.109 to +0.304) | +0.176 (+0.119 to +0.393) |
| 5. `invented` alone (45) | 0.786 | 0.846 | 0.869 | **+0.060 (−0.010 to +0.135)** | +0.083 (+0.009 to +0.162) |
| 5. `mixture` alone (40) | 0.766 | 0.840 | 0.888 | +0.074 (+0.006 to +0.135) | +0.122 (+0.047 to +0.194) |
| 5. `skew` alone (16, 1 group) | 0.500 | 0.512 | 0.584 | +0.012, no interval | +0.084, no interval |
| 6. Outcome: 25% copy themselves | 0.758 | 0.848 | 0.866 | +0.090 (+0.054 to +0.140) | +0.109 (+0.072 to +0.164) |
| 6. Outcome: 5% copy themselves | 0.770 | 0.857 | 0.875 | +0.087 (+0.053 to +0.135) | +0.105 (+0.071 to +0.160) |

- **7. H3 against H2:** +0.021 (+0.007 to +0.042). Small, but it held up on languages it was not chosen on.
- **8. H2 against length × rarity of the instructions:** 0.838 against 0.803, a lead of +0.035 (+0.002 to +0.069). Counting every possible copier adds a little over the back-of-envelope version, and only just clears zero. That version uses the language's average instruction. With the shortest copier's own instructions (post hoc) it scores 0.823, and the lead is +0.015 (−0.021 to +0.054). So the honest summary is close to "length plus how common the instructions are".

**Not shown:**
- H2's lead inside the `invented` family alone.
- Any ranking inside `skew`: no score did much better than a coin toss there.

## 9. Predicted and observed takeovers

| Family | Soups | Seen | If H1 | If H2 | If H3 |
|---|---|---|---|---|---|
| `head_set` | 180 | 124 | 129 | 128 | 128 |
| `invented` | 450 | **399** | 325 | 363 | 360 |
| `mixture` | 400 | **228** | 279 | 277 | 279 |
| `skew` | 160 | 92 | 104 | 98 | 99 |
| **All** | **1,190** | **843** | 837 | 866 | 866 |

The total fits every theory, as we said it would. It fits partly by luck: `invented` had 36 more takeovers than H2 predicted, and `mixture` 49 fewer.

- **`inv_stub` went as predicted.** No score sees a copier in it, yet its 10-byte fragments took over in 10 of 10 soups, all logged at epoch 512, the first time soups without copiers are checked.
- **The other 10 languages with no known copier:** 0 takeovers in 100 soups.
- **Takeovers without copiers:** in 21 of the 843, fewer than 5% of programs ever passed the copy test: `inv_stub` 10, `inv_conveyor` 10, `mix_32` 1.

## Largest misses, for Phase 6

- **Far sooner than H2 said:** `inv_domino` (69 bits), `inv_locked_ladder` (51), `inv_conveyor` (45) and `inv_fenced_ladder` (41) should almost never be taken over. Each was, in 10 of 10 soups, between epochs 40 and 512.
- **Far later:** `inv_zebra` (17 bits) and `mix_06` (19) should nearly always be taken over. Neither was, in 10 soups each.

## Larger soups

Twenty held-out languages from 14 to 40 bits, seeds 1-5, at 131,072 programs instead of 16,384. Preregistered as descriptive only.

| 100 soups at each size | 16,384 | 131,072 |
|---|---|---|
| Taken over | 65 | 84 |
| H1 | 0.459 | 0.447 |
| H2 | 0.571 | 0.552 |
| H3 | 0.624 | 0.613 |

- **The ranking of languages holds** at the 2024 paper's scale: rank correlation 0.91. The median language was taken over 7 times sooner.
- **Our scores barely predict that ranking in these 20.** The 95% intervals include a coin toss for every score at both sizes. It is not all noise: the mean takeover time at one size orders the other at 0.80 to 0.83.
- **The scores mostly separate easy from hard.** In all 60 held-out languages from 14 to 40 bits (post hoc, 10 seeds) it is H1 0.626, H2 0.715, H3 0.749. H2's lead there is +0.088 (+0.007 to +0.175).
- **More programs help waiting, not stalling.** `mix_38` was taken over 34 times sooner. `inv_zebra` was never taken over at either size, `inv_anchor` in 2 of 5 small soups and none of 5 large ones, and `mix_21` in 1 of 5 and 2 of 5.

From `scripts/scale.py`; intervals and the two post hoc figures from checks 10 and 11 in `scripts/review.py`.
