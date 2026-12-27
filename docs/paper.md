# Which instruction sets spark self-replication? A preregistered test across 244 languages

**Draft, 27 December 2026.** Olivia Scharfman. The engine, analysis and text were produced by Claude (Anthropic) working under the author's direction.

## Abstract

When random programs are repeatedly paired, run and allowed to overwrite each other, some soups are taken over by programs that copy themselves. Whether this happens depends strongly on the programming language. Agüera y Arcas et al. (2024) suggested that the length of the shortest self-replicator matters. We tested that idea against a rival, the total probability that a random program replicates, on 244 small languages. We computed every score without running a soup, locked the analysis, and then ran 1,190 soups in 119 languages from four families never run before. Probability ranked takeover times better than length: concordance 0.838 against 0.752, a lead of 0.086 (97.5% interval 0.048 to 0.138). Between languages of about equal probability, length did no better than chance (0.522, 95% interval 0.430 to 0.603). A look at the 20 worst predictions shows what probability leaves out. In some languages the founder of the winning family cannot copy itself but its child can. In two, no replicator was present at the start, and partial copiers improved step by step until they replicated.

## 1. Introduction

Agüera y Arcas et al. (2024, arXiv 2406.19108) put random programs in a "primordial soup", ran them in pairs on a shared tape, and saw self-replicators arise in several languages without any fitness function. They did not see it in SUBLEQ, whose shortest known replicator is long, and suggested that length matters. As far as we could find, nobody had tested this across many languages.

Length is an incomplete measure of difficulty. A three-instruction replicator is hard to find if each instruction has one byte code in 256. A twelve-instruction one is easy if each has fifty. This gives three hypotheses:

- **H1, length.** Languages with a shorter minimal replicator are taken over sooner.
- **H2, improbability.** What matters is the total chance of drawing a replicator at random, over all replicators and layouts.
- **H3, waiting time.** H2, plus the chance that a replicator founds a family, less the help from programs overwriting each other.

We set out to test a different H3, the supply of partial copiers that improve step by step. In training no measure of that kind beat H2, so we replaced it before locking the analysis. Section 5 returns to the original idea.

**Related work.** Knierim et al. (arXiv 2607.01483) compare blind search with soups in one language variant and separate first appearance from takeover. Gallego's `coevolution-soup` (2026, unreviewed) tests stepping stones in one synthetic family. Our literature search was limited by blocked citation indexes, so there may be work we missed.

## 2. Methods

**Soup.** 16,384 programs of 64 random bytes. Each epoch, all programs are paired at random, each pair is joined into a 128-byte tape and run for at most 8,192 steps, and the halves are written back. Each byte is then replaced by a random one with probability 0.00024. Runs last up to 16,000 epochs. The engine agreed with the 2024 paper's own code (cubff) on 640,000 tapes, and with a second interpreter written from the specification alone.

**Languages.** 244 languages in ten families, built from 30 instructions acting on two data heads. They vary which bytes carry which instruction, where the heads start, how copying works, how loops end, and how far jumps go. Six families (125 languages) were for training. Four (119 languages) were held out: skewed instruction frequencies, instructions that set head positions, random mixtures, and 45 languages invented by AI agents asked for designs that would separate the hypotheses. The collection was built to make H1 and H2 disagree. They do so on 3,558 language pairs.

**Copy test.** A program is a copier if at least 5 of 10 family lines started from it last four generations on random food, matching the ancestor in at least 12 bytes, with copies landing within 2 bytes of the ancestor's position.

**Outcome.** Takeover: at least 50% of programs hold 8 or more bytes of one ancestor that were each copied between programs at least twice in the last 32 epochs, or at least 25% of programs pass the copy test, and it is still going 256 epochs later. Soups without a takeover count as "later than 16,000 epochs". We use no compression or entropy measure: in earlier tests entropy rose in soups with no replicators.

**Scores.** *H1* is the fewest instructions in any known replicator, from an exhaustive search up to five instructions followed by random search, each find retested in the language itself in up to a million layouts. It is an upper bound. *H2* is −log2 of the chance that a random program replicates, estimated by importance sampling and staged sampling, and checked against plain random drawing in five languages (18 to 23 bits, differences of at most 0.7). *H3* adds −log2 of a replicator's chance of founding a family, and subtracts for the share of programs that receive at least 8 bytes in one meeting.

**Preregistration.** Scores, analysis code, held-out list and numerical predictions were committed before any held-out soup was run (commit `5a5a695`). The script refused to run until all 1,190 soups were in and nothing locked had changed.

**Analysis.** Concordance over all pairs of soups from different languages where the order is known; equal scores count half. Intervals resample languages, with near-identical languages drawn together. The two leads over H1 each get a 97.5% interval. Three further checks had to agree: only pairs whose shortest replicators differ in length, without 17 languages where fragments spread unusually far, and counting only takeovers with at least 5% true copiers.

## 3. Results

**Training** (125 languages, 1,250 soups, 773 takeovers): H1 0.600, H2 0.799, H3 0.824. H3 was chosen on these soups, so its figure here is flattering.

**Held out** (119 languages, 1,190 soups, 843 takeovers):

| | H1 | H2 | H3 | H2's lead | H3's lead |
|---|---|---|---|---|---|
| Main (97.5%) | 0.752 | 0.838 | 0.859 | +0.086 (0.048 to 0.138) | +0.106 (0.067 to 0.166) |
| Shortest replicators differ (95%) | 0.783 | 0.847 | 0.865 | +0.064 (0.033 to 0.107) | +0.082 (0.049 to 0.134) |
| Without fragment spreaders (95%) | 0.728 | 0.826 | 0.850 | +0.098 (0.061 to 0.147) | +0.122 (0.085 to 0.183) |
| At least 5% true copiers (95%) | 0.764 | 0.852 | 0.872 | +0.087 (0.054 to 0.134) | +0.108 (0.074 to 0.163) |

Both rivals beat length, in every check. We had predicted about 0.85 for H2 and 0.78 for H1 if H2 was right.

**Length works through probability.** Among pairs within 1 bit of each other, H1 scored 0.522 (0.430 to 0.603). Among pairs with equally short replicators, H2 scored 0.769 (0.630 to 0.874).

**A simple formula nearly matches H2.** Instructions in the shortest replicator × log2(256 / byte codes per instruction) scored 0.803. H2's lead over it is 0.035 (0.002 to 0.069), so counting every replicator adds little to "length and how common the instructions are".

**H3 beats H2 by a little:** +0.021 (0.007 to 0.042).

**What we did not show.** H2's lead inside the invented family alone includes zero (+0.060, −0.010 to 0.135). In the skewed family no score did much better than chance. The total number of takeovers (843) fits every hypothesis, and H2's predictions per family were off by up to 49 soups in 400.

## 4. Larger soups

LARGE_SECTION

## 5. What probability misses

We took the 20 held-out languages with the largest gap between predicted and observed takeover time and traced three soups in each. This part was not preregistered.

| Cause | Languages | Taken over |
|---|---|---|
| The parent is not a copier, but its child is | 5 | sooner |
| Partial copiers improve step by step | 2 | sooner |
| Fragments spread without ever passing the copy test | 2 | sooner |
| Copiers arrive on time, then stall or crash | 4 | later |
| The first copiers are too poor to spread | 4 | later |
| No copier in the first draw, then a long wait for a mutant | 3 | later |

**Children, not parents.** In `inv_domino` any program that starts with a copy instruction fills the tape with that one byte. It leaves nothing that resembles itself, so H2 counts no replicator (0 in a million random programs). Its child is a perfect one: after every program has met one random partner, 9% are copiers. In `inv_crystal` the share goes from 63 per million to 86%. In all 15 soups traced in these five languages, the founder of the winning family failed the copy test. In 12 of them, a descendant one to three births later passed it.

**Stepping stones.** In `inv_fenced_ladder`, each instruction copies one byte. H2 puts the chance of a replicator at 1 in 2^41, and none of the three random soups we traced held one. All ten soups were taken over by epoch 72. The share of programs able to copy at least 6 bytes of themselves rose from 2% to 40% by epoch 32 and 100% by epoch 64. The shares for 8, 10 and 12 bytes followed in turn. `inv_locked_ladder` behaved the same way, only slower. This is the mechanism we had first proposed as H3. It is real, but in this collection rare, and having many partial copiers is not enough: `inv_ladder` had more of them and climbed nowhere for 240 epochs.

**Stalled copiers.** In three languages copiers reached 5% of the soup by epoch 72 in all 30 soups, then usually stayed a minority. A copier that met a non-copying resident left fewer than one copier on average (0.51 to 0.94 across nine soups). In `mix_06` copiers once reached 90% of the soup and were down to a single program 384 epochs later.

**The wait for a mutant.** H2 describes a fresh random program, but a soup draws fresh programs only once. In `mix_38`, 26 random programs in a million are copiers, against 2 to 6 in a million of the programs that mutation changes each epoch. A soup with no copier in its first draw can therefore wait thousands of epochs.

## 6. Discussion

The 2024 conjecture points the right way: length alone orders three quarters of soup pairs correctly. But length stands in for probability. A designer who wants replicators should make a replicator's instructions common, not just few.

**Probability is a first-order theory.** It treats a soup as one large draw. The exceptions show the two places where that fails. Before the first replicator, programs already act on each other, so what counts is what a meeting leaves behind and not what was drawn. After it, a replicator still has to outgrow its neighbours, and in some languages it cannot.

**The strongest exceptions were partly foreseen.** Fifteen of the 45 invented languages were designed to separate H2 from H3, and their designers' notes, written before any soup, expected copying to spread without a proper replicator in `inv_crystal` and `inv_stub`, a "steady climb" in `inv_fenced_ladder`, and "slow growth or none" in `inv_second_seat`. Other notes were wrong: `inv_anchor` was expected to beat its odds and fell far short. So the misses show that such languages can be built, not how common they are.

**Next.** Score the children of random programs instead of the programs themselves. Ask of a founder whether its copies can copy. Find a measure of stepping stones that separates `inv_fenced_ladder` from `inv_ladder`. Each needs new held-out languages, since these have now been seen.

## 7. Limits

- **The collection sets the size of the lead.** The languages were built to separate H1 and H2. The lead describes them, not programming languages in general.
- **H1 is an upper bound.** A missed shorter replicator would favour H2. The last search we made before locking changed 13 of 244 values.
- **H2 is unchecked above about 28 bits,** except by its own repeatability.
- **The margin could be small.** The interval for H2's lead starts at 0.048, just under the 0.05 we had set as the smallest margin that matters.
- **One soup design.** One tape length, one mutation rate, mostly one soup size.
- **One team, one engine.** The tests, scores and soups share code, though two independent interpreters agree with it.

## Data and code

Everything is in the project repository: the engine (`engine/spark.c`), the language files (`langs/`), scoring and analysis code (`tools/`, `scripts/`), every log (`runs/`), the preregistration (`docs/prereg.md`) and the raw output of the locked analysis (`docs/phase5_output.txt`). Each log line carries a hash of the engine that produced it. `make test` checks the engine against the reference interpreter, the scores against known answers and the analysis against made-up data.
