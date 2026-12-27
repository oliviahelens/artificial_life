# Which instruction sets spark self-replication? A preregistered test on 119 new languages

**Draft, 27 December 2026.** Olivia Scharfman. The engine, analysis and text were produced by Claude (Anthropic) working under the author's direction.

## Abstract

When random programs are repeatedly paired, run and allowed to overwrite each other, some soups are taken over by programs that copy themselves. Whether this happens depends strongly on the programming language. Agüera y Arcas et al. (2024) suggested that the length of the shortest self-replicator matters. We tested that against a rival, the total probability that a random program replicates, on small two-head tape languages. Every score was computed without running a soup. We settled the scores and analysis on 125 languages, locked them, and then ran 1,190 soups in 119 others. Probability ranked takeover times better than length: concordance 0.838 against 0.752, a lead of 0.086 (97.5% interval 0.048 to 0.138). A simple formula, length times the rarity of the instructions, came close (0.803 to 0.823, depending on how rarity is counted). So length matters mainly together with how common the instructions are. The scores separate easy languages from hard ones better than they order the middle: among the 60 held-out languages between 14 and 40 bits, probability scored 0.715 and length 0.626. In a follow-up that was not preregistered, we traced the founder of the winning family in 207 soups that were taken over quickly. Where random replicators are common, the founder usually was one. Where they are rarer than 1 in 2^18, it never was (0 of 30). In 29 of those 30 the random soup held no replicator at all: the soup made its first one from programs that could not replicate.

## 1. Introduction

Agüera y Arcas et al. (2024, arXiv 2406.19108) put random programs in a "primordial soup", ran them in pairs on a shared tape, and saw self-replicators arise in several languages without any fitness function. They did not see it in SUBLEQ, whose shortest known replicator is long, and suggested that length matters. We found no test of this across many languages, though our search was limited (below).

Length is an incomplete measure of difficulty. A three-instruction replicator is hard to find if each instruction has one byte code in 256. A twelve-instruction one is easier if each has fifty. This gives three hypotheses:

- **H1, length.** Languages with a shorter minimal replicator are taken over sooner.
- **H2, improbability.** What matters is the total chance of drawing a replicator at random, over all replicators and layouts.
- **H3, waiting time.** H2, plus the chance that a replicator founds a family, less the help from programs overwriting each other.

We set out to test a different H3, the supply of partial copiers that improve step by step. In training, no pure measure of that kind came near H2 (at best 0.77 against 0.80). The H3 above was the best of 21 candidates there, and replaced it before we locked the analysis. Section 5 returns to the original idea.

**Related work.** Knierim et al. (arXiv 2607.01483) compare blind search with soups in one language variant and separate first appearance from takeover. Gallego's `coevolution-soup` (2026, unreviewed) tests stepping stones in one synthetic family. The repository `sxtj/primordial` runs 330 random universes, 7 with replicators, without a predictor. Citation indexes were blocked for us, so there may be work we missed.

## 2. Methods

**Soup.** 16,384 programs of 64 random bytes. Each epoch, all programs are paired at random, each pair is joined into a 128-byte tape and run for at most 8,192 steps, and the halves are written back. Each byte is then replaced by a random one with probability 0.00024. Runs last up to 16,000 epochs.

**Engine checks.** On BFF, the 2024 paper's main language, the engine agreed with that paper's code (cubff) on all 160,000 tapes tried. On SUBLEQ and RSUBLEQ4, which this study does not use, it agreed on 480,000 more. BFF covers 10 of our 30 instructions. A second interpreter, written from the specification without sight of the engine, covers all 30 and agreed on every tape.

**Languages.** 244 languages in ten families, built from 30 instructions acting on two data heads. They vary which bytes carry which instruction, where the heads start, how copying works, how loops end, and how far jumps go. Six families (125 languages) were for training. Four (119 languages) were held out:

- `skew` (16): some instructions given more byte codes than others. These have the same instructions and head start as BFF and as one training family, in new proportions, so they are the least new.
- `head_set` (18): instructions that set head positions.
- `mixture` (40): random mixtures.
- `invented` (45): designed by AI agents. 16 were aimed at splitting H1 from H2, 15 at splitting H2 from H3, and 14 were free.

**Copy test.** Start 10 family lines from a program. In each generation the parent meets random programs up to 16 times and the best child is kept. A line succeeds if, after four generations, the child matches the ancestor in at least 12 bytes, within 2 bytes of the ancestor's position. The program is a copier if 5 of 10 lines succeed. A parent that copies only some of the time can therefore pass. For H2 a program must also pass again in 2 of 3 repeats, and for H1 in at least 50 of 100, because some common scraps pass once by luck.

**Outcome.** Takeover: at least 50% of programs are made of copied material, or at least 25% of programs pass the copy test, and it is still going 256 epochs later. For copied material, every byte is labelled, a copy of the soup runs for the next 32 epochs, and a program counts if it then holds 8 or more bytes of one ancestor that have each crossed between programs at least twice. Soups with almost no copiers get this check only every 512 epochs, so takeovers by fragments are logged late. A soup without a takeover counts as "later than 16,000 epochs". We use no compression or entropy measure: in earlier tests entropy rose in soups with no replicators.

**Scores.**

- *H1*: the fewest instructions in any known replicator. We tried every sequence of up to five instructions, in a limited number of layouts, then searched longer ones at random. Each find was retested in the language itself in up to a million layouts. Two held-out values (`inv_domino`, `mix_17`) come from scoring runs and did not pass the retest. H1 is an upper bound.
- *H2*: −log2 of the chance that a random program replicates, estimated by importance sampling and staged sampling.
- *H3*: H2, plus −log2 of a replicator's chance of founding a family, less a term for the share of programs that receive at least 8 bytes in one meeting.

**Checking H2 against plain random drawing.** In the 76 languages where plain random drawing gave at least 10 copiers (H2 from 0 to 22.7 bits), H2 agrees with the plain count: median difference 0.00 bits, and within about half a bit in nine languages out of ten. The worst is `inv_crystal`, where copiers are 1.5 bits commoner than H2 says. Rarer than about 1 in 8 million, H2 has been checked only against its own repeats. (This check was run after the held-out result.) The main result does not rest on the estimator. In the 58 held-out languages with such a count, using the count itself in place of H2 gives 0.805 against 0.643 for length, a lead of 0.163 (95% interval 0.080 to 0.251). Adding random errors of 3 bits to every H2 above 14 bits lowers its overall concordance only from 0.838 to about 0.823.

**Preregistration.** Scores, analysis code, held-out list and numerical predictions were committed before any held-out soup was run (commit `5a5a695`). The script refused to run until all 1,190 soups were in and nothing locked had changed.

**Analysis.** Concordance over all pairs of soups from different languages where the order is known; equal scores count half. Intervals resample languages, with near-identical languages drawn together. The two leads over H1 each get a 97.5% interval. Three further checks had to agree: (A) only pairs whose shortest replicators differ in length, (B) without 17 languages where fragments spread unusually far, and (C) counting only takeovers with at least 5% copiers.

## 3. Results

**Training** (125 languages, 1,250 soups, 773 takeovers): H1 0.600, H2 0.799, H3 0.824. H3 was chosen on these soups, so its figure here is flattering.

**Held out** (119 languages, 1,190 soups, 843 takeovers):

| | H1 | H2 | H3 | H2's lead | H3's lead |
|---|---|---|---|---|---|
| **Main** (97.5%) | 0.752 | 0.838 | 0.859 | +0.086 (0.048 to 0.138) | +0.106 (0.067 to 0.166) |
| A. Shortest replicators differ (95%) | 0.783 | 0.847 | 0.865 | +0.064 (0.033 to 0.107) | +0.082 (0.049 to 0.134) |
| B. Without fragment spreaders (95%) | 0.728 | 0.826 | 0.850 | +0.098 (0.061 to 0.147) | +0.122 (0.085 to 0.183) |
| C. At least 5% copiers (95%) | 0.764 | 0.852 | 0.872 | +0.087 (0.054 to 0.134) | +0.108 (0.074 to 0.163) |

Both rivals beat length, in every check. We had predicted about 0.85 for H2 and 0.78 for H1 if H2 was right.

**Preregistered secondary results** (95%):

| | H1 | H2 | H3 | H2's lead |
|---|---|---|---|---|
| Only the 108 languages with a known replicator | 0.717 | 0.819 | 0.843 | +0.101 (0.061 to 0.157) |
| Pairs with equally short replicators | 0.500 | 0.769 | 0.811 | +0.269 (0.130 to 0.374) |
| Pairs within 1 bit of each other | 0.522 | 0.564 | 0.672 | +0.042 (−0.073 to 0.148) |
| Pairs from different families | 0.752 | 0.844 | 0.859 | +0.092 (0.057 to 0.150) |
| `head_set` alone | 0.675 | 0.822 | 0.850 | +0.147 (0.109 to 0.304) |
| `invented` alone | 0.786 | 0.846 | 0.869 | +0.060 (−0.010 to 0.135) |
| `mixture` alone | 0.766 | 0.840 | 0.888 | +0.074 (0.006 to 0.135) |
| `skew` alone (one group, no interval) | 0.500 | 0.512 | 0.584 | +0.012 |
| Outcome: 25% copiers | 0.758 | 0.848 | 0.866 | +0.090 (0.054 to 0.140) |
| Outcome: 5% copiers | 0.770 | 0.857 | 0.875 | +0.087 (0.053 to 0.135) |

- **H3 beats H2 by a little:** +0.021 (0.007 to 0.042).
- **Easy wins.** Eleven languages have no known replicator. Every score puts them last, and ten of them were never taken over (100 soups). The first row leaves them out.
- **The number of takeovers separates nothing.** Every hypothesis predicted a total near the 843 seen (837, 866 and 866), and H2's predictions per family were off by up to 49 soups in 400.

**A simple formula does about as well as H2.** We preregistered a comparison with length × rarity: instructions in the shortest replicator × log2(256 / average byte codes per instruction in the language). It scored 0.803, and H2 led by 0.035 (0.002 to 0.069). The average is a crude choice. With the byte codes of the replicator's own instructions (post hoc) the formula scored 0.823 and H2's lead was 0.015 (−0.021 to 0.054). So we did not show that counting every replicator adds anything to "how long, and how common the instructions are".

**Length adds little once probability is known.** The preregistered comparison, pairs within 1 bit, holds only 5% of the pairs, and there H2 is no better than chance either. Within 4 bits (post hoc) H1 scored 0.519 (0.443 to 0.584) and H2 0.648 (0.577 to 0.711).

**How robust is the lead?** All post hoc:

| | H1 | H2 | H2's lead |
|---|---|---|---|
| Without the 16 languages designed to split H1 from H2 (97.5%) | 0.752 | 0.814 | +0.061 (0.024 to 0.105) |
| Without `skew` | 0.751 | 0.846 | +0.095 (0.055 to 0.144) |
| Takeovers by fragments counted as very early instead of late | 0.740 | 0.825 | +0.086 (0.053 to 0.132) |
| Outcome that never uses the copy test (entropy above 1) | 0.751 | 0.842 | +0.091 (0.056 to 0.132) |

- **Inside the 16, H2 led by 0.224.** Inside the 15 designed to split H2 from H3, length was ahead (0.936 against 0.895, an interval that includes zero).
- **Errors in H1.** Lowering a random half of the H1 values by one leaves H1 at 0.745. Erasing H2's lead takes at least 19 values that are too high, picked by hindsight, 11 of them by four or more.

## 4. Larger soups

As preregistered, we reran 20 held-out languages with 131,072 programs (5 soups each), evenly spaced in H2 rank between 14 and 40 bits. This part was planned as descriptive only.

| 100 soups at each size | 16,384 programs | 131,072 programs |
|---|---|---|
| Taken over | 65 | 84 |
| H1 | 0.459 (0.321 to 0.583) | 0.447 (0.280 to 0.578) |
| H2 | 0.571 (0.352 to 0.713) | 0.552 (0.276 to 0.722) |
| H3 | 0.624 (0.437 to 0.791) | 0.613 (0.373 to 0.773) |
| Mean takeover time at the other size (post hoc) | 0.796 (0.678 to 0.913) | 0.828 (0.720 to 0.930) |

- **The order of languages holds at both sizes.** The rank correlation between mean takeover times is 0.91. The median language was taken over 7 times sooner in soups 8 times larger.
- **Our scores hardly capture that order in these 20.** H1 did no better than chance at either size, and the intervals for H2 and H3 include chance too. The last row shows that there was an order to find.
- **So the scores are better at telling easy languages from hard ones than at ordering the middle.** Across all 60 held-out languages between 14 and 40 bits (post hoc, 10 soups each) H1 scored 0.626, H2 0.715 and H3 0.749. H2's lead there was 0.088 (0.007 to 0.175), about the same as overall.
- **Size helped waiting, not stalling.** Section 5 traces four of these 20. In `mix_38`, a random soup of the usual size often holds no replicator, while one 8 times larger should hold about three. Takeover there came 34 times sooner, the largest gain. In the other three, replicators arrive but fail to spread. `inv_zebra` was never taken over at either size, `inv_anchor` in 2 of 5 small soups and none of 5 large ones, and `mix_21` in 1 of 5 and 2 of 5.

## 5. What probability misses

None of this section was preregistered. We took the 20 held-out languages with the largest gap between predicted and observed takeover time and traced three soups in each. Causes were assigned by judgement from the traces.

| Cause | Languages | Taken over |
|---|---|---|
| One meeting makes far more copiers than there were | 5 | sooner |
| Partial copiers improve step by step | 2 | sooner |
| Fragments spread without ever passing the copy test | 2 | sooner |
| Copiers arrive on time, then stall or crash | 4 | later |
| The first copiers are too poor to spread | 4 | later |
| No copier in the first draw, then a long wait for a mutant | 1 measured, 2 likely | later |

**Replicators are made, not drawn.** In `inv_domino` any program that starts with a copy instruction fills the tape with that one byte. It leaves nothing that resembles itself, so H2 counts no replicator (0 in a million random programs). What it leaves is a perfect one: after every program has met one random partner, 9% are copiers. In `inv_crystal` the share goes from 63 per million to 86%. In all 15 soups traced in these five languages, the founder of the winning family failed the copy test, and in 12 a descendant one to three births later passed it.

This turned out to be the usual route wherever replicators are rare. We traced all 69 other languages, training ones included, whose first three soups were taken over by epoch 512:

| H2, bits | Soups | No copier in the random soup | Founder is a copier | First copier 1-3 births later | Later, or none in the line |
|---|---|---|---|---|---|
| 0-10 | 54 | 0 | 45 | 7 | 2 |
| 10-14 | 69 | 6 | 39 | 16 | 14 |
| 14-18 | 54 | 39 | 9 | 31 | 14 |
| 18-24 | 30 | 29 | 0 | 22 | 8 |

At 18-24 bits, 21 of the 29 soups that started without a copier had one in the winning family by epoch 48. Mutation is unlikely to explain that: by then it has changed about 12,000 programs, and copiers are rarer than 1 in 260,000. So H2 is not literally the wait for a lucky draw. It predicts well, we suggest, because languages where a copier is easy to draw are usually ones where it is easy to make.

**Counting after a meeting helps, but mostly where we got the idea.** For all 244 languages we counted copiers after every program had met one random partner: 1 million programs each, at least 80,000 in the 14 languages where copiers are commonest. Only 97 languages gave the 5 copiers needed for an estimate; the rest kept H2. In 37 languages copiers were more than twice as common as H2 says.

| Lead over H2 (95%) | Count after one meeting | H3 | H3 using the new count |
|---|---|---|---|
| Held-out | +0.020 (0.004 to 0.038) | +0.021 (0.007 to 0.042) | +0.040 (0.021 to 0.069) |
| Held-out, without the 5 languages above | +0.005 (−0.004 to 0.017) | +0.018 (0.005 to 0.040) | +0.024 (0.009 to 0.048) |
| Training | +0.005 (−0.001 to 0.011) | +0.025 (0.002 to 0.052) | +0.029 (0.007 to 0.057) |

The new count repairs the misses that suggested it. Elsewhere the gain is small and may be zero.

**Stepping stones.** In `inv_fenced_ladder`, each instruction copies one byte. H2 puts the chance of a replicator at 1 in 2^41, and none of the three random soups we traced held one. All ten soups were taken over by epoch 72. The share of programs able to copy at least 6 bytes of themselves rose from 2% to 40% by epoch 32 and 100% by epoch 64. The shares for 8, 10 and 12 bytes followed in turn. `inv_locked_ladder` climbed the same way and took 200 to 352 epochs. This is the mechanism we had first proposed as H3. It is real, but we saw it in only two languages, and having many partial copiers is not enough. `inv_ladder` had more of them, showed no climb in 240 epochs, and was taken over only at epochs 896 to 2,112.

**Stalled copiers.** In `mix_21`, `inv_anchor` and `inv_second_seat`, copiers reached 5% of the soup by epoch 72 in all 30 soups, yet only 2, 3 and 8 of 10 were taken over. At epoch 64, a copier that met a resident non-copier left fewer than one copier on average, in all nine soups measured (0.51 to 0.94). In `mix_06` no soup was taken over; copiers once reached 90% and were down to a single program 384 epochs later.

**The wait for a mutant.** H2 describes a fresh random program, but a soup draws fresh programs only once. In `mix_38`, 26 random programs in a million are copiers, against 2 to 6 in a million of the programs that mutation changes each epoch. A soup with no copier in its first draw can therefore wait thousands of epochs.

## 6. Discussion

**The 2024 conjecture holds up, with an addition.** Length alone orders three quarters of soup pairs correctly (0.72 among languages with a known replicator). It does better once you add how common the instructions are. We counted instructions. In a language like BFF, where every instruction has one byte code, length and probability nearly coincide, so our H1 is the plainest reading of the conjecture and perhaps not the fairest. Length × rarity extends it naturally to languages like ours, and it did nearly as well as H2.

**Common instructions, but which ones?** In training, giving every instruction more byte codes raised takeovers from 2 of 10 soups (one or two codes each) to 9 or 10 of 10 (three or more). Among the held-out `skew` languages, which start from two codes each, more codes for head moves gave 7 to 10 of 10 and more codes for loops 5 to 10. More codes for the copy instructions gave only 6, 2, 1 and 2. (One language and 10 soups per figure.) No score predicted these differences.

**Probability is a first-order theory.** It treats a soup as one large draw. Before the first replicator, programs already act on each other, so what counts is also what a meeting leaves behind. After it, a replicator still has to outgrow its neighbours, and in some languages it cannot.

**Some exceptions were foreseen.** The designers of the invented languages wrote notes before any soup in them was run. They expected copying to spread without a proper replicator in `inv_crystal` and `inv_stub`, a "steady climb" in `inv_fenced_ladder`, and "slow growth or none" in `inv_second_seat`. Other notes were wrong: `inv_anchor` was expected to beat its odds and fell far short, and `inv_locked_ladder` was expected to be slower than `inv_ladder` and was faster. So the misses show that such languages can be built, not how common they are.

**Next.** Measure how easily a copier is made, not just drawn. Ask of a founder whether its copies can copy. Find a measure of stepping stones that separates `inv_fenced_ladder` from `inv_ladder`. Each needs new held-out languages, since these have now been seen.

## 7. Limits

- **One kind of machine.** All 244 languages are variants of one two-head tape machine. None resembles SUBLEQ, the case the conjecture was about.
- **The collection sets the size of the lead.** It was built so that H1 and H2 would disagree. Without the languages designed for that, the lead is 0.061, not 0.086.
- **The margin could be small.** The interval for H2's lead starts at 0.048, just under the 0.05 we had set as the smallest margin that matters.
- **H1 is an upper bound.** A missed shorter replicator would favour H2. The last search before locking changed 13 of 244 values, 11 of them downwards. Some real replicators work in only 1 layout in 1,400, and the longest sequences were tried in fewer layouts than that in many languages.
- **H2 is unchecked where replicators are rare.** Above about 23 bits, plain drawing finds too few to compare. A third of the held-out languages (39) lie there, 11 of them with no known replicator.
- **The middle is poorly ordered.** In the 20 languages of section 4, no score was clearly better than chance.
- **One soup design.** One tape length and one mutation rate. A second soup size was tried on only 20 languages.
- **One team, one engine.** The tests, scores and soups share code, though a second interpreter agrees with it.
- **Section 5 follows the results.** It traces only a few soups per language, and only languages taken over quickly could be compared.

## Data and code

Everything is in the project repository: the engine (`engine/spark.c`), the language files (`langs/`), scoring and analysis code (`tools/`, `scripts/`), every log (`runs/`), the preregistration (`docs/prereg.md`) and the raw output of the locked analysis (`docs/phase5_output.txt`). Post hoc checks are in `scripts/review.py`. Every log line from a soup sweep carries a hash of the engine that produced it. `make test` checks the engine. `make test-all` also checks the scores against plain drawing and known answers, and the analysis against made-up data. To rerun the locked analysis, first recreate the tag as described in `docs/prereg_tag.md`.
