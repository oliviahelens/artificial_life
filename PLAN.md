# Which programming languages spark self-replication?

**Question.** Fill a soup with random programs, let pairs run on a shared tape, and some languages spontaneously produce programs that copy themselves. Can that be predicted from the instruction set, before running the soup?

**Starting point.** Agüera y Arcas et al. (2024, arXiv 2406.19108) saw it in several languages but not SUBLEQ, and suggested that the length of the shortest replicator matters. We found no paper that tests this across many languages. That was a quick search; Phase 0 does it properly.

## What the pilot showed (45 of 140 planned runs, 16,384-program soups, stopped early)

| Language | Change from BFF | Shortest copier found (bytes) | Improbability (bits) | Crossed entropy 1 | Self-copiers confirmed |
|---|---|---|---|---|---|
| ca_half | copy-and-advance op, second head starts at byte 64 | 3 | 24 | 3/3 | yes |
| half_start | second head starts at byte 64 | 5 | 37 | 4/4 | yes |
| dense4 | every op has 4 byte codes | 10 | 59 | 5/5 | 1 of 2 longer runs, by epoch 1,000 |
| dense2 | every op has 2 byte codes | 10 | 69 | 0/3 | no |
| bff, one_copy, always_loop, copy_advance | see `langs/` | 10 | 78-80 | 0/15 | no |
| no_head_back, no_copy | copying crippled or removed | none found | - | 0/8 | no |
| subleq, rsubleq4 | one-instruction languages | 60, 25 (from the paper) | - | 0/7 | no |

1. **The entropy test gives false alarms.** At epoch 176, dense4 passed the "entropy >= 1" test with no self-copying programs. One of those soups still had none at epoch 3,000. So this repo counts ignition only when at least 25% of sampled programs copy themselves over random food. Entropy is logged but never decides.
2. **Length cannot be the whole story, tentatively.** bff, dense2 and dense4 have the same shortest copier, yet only dense4 ignited. This rests on a handful of runs.
3. half_jump and no_arith were never reached before the run stopped. No BFF soup ignited here. The paper reports about 40% within 16,000 epochs, but its soups were 8 times larger and its runs 4 times longer, so this is neither a match nor a contradiction.

## Hypotheses

- **H1, length.** Shorter minimal replicators ignite sooner.
- **H2, improbability.** What matters is the total chance of drawing a replicator at random: length, op density and the number of distinct solutions together.
- **H3, stepping stones.** What matters is the supply of *partial* copiers that improve step by step. Reason to suspect it: 59 bits is far too improbable to be found by blind draws in a soup this small, yet dense4 ignited.

H3 is the most interesting and has no agreed measure yet. Defining one is the main intellectual work. First candidate: the share of random programs that copy at least 8, 16 or 32 bytes of themselves.

## Phases and gates

**0. Literature and validity.** Read the 2024 paper in full, its cubff code, and everything citing it. Then:
- Compare this engine with cubff on fixed tapes, instruction by instruction.
- Verify SUBLEQ and RSUBLEQ4 by running the paper's hand-written replicators. *They are unverified here, so their zeros mean nothing yet.*
- Run BFF at 2^17 programs for 16,000 epochs, 10 seeds.
- *Gate:* engine agrees with cubff, both hand-written replicators copy themselves, BFF ignition is compatible with about 40%, and nobody has already done the sweep.

**1. Lock the detector.** Try to break the copy test: soups of repeated bytes, partial copiers, replicators that only work as the second program, ones shorter than 45 bytes. Vary its thresholds (45/64 bytes, 5/10 trials, 25% share).
- *Gate:* no false positive on no_copy or on adversarial soups, and language rankings survive the threshold changes.

**2. Build the languages.** About 240, in families that change one thing at a time: op density, head start, copy style, loop rule, arithmetic, jump size. Add about 40 that agents invent freely. Spread them evenly over improbability, and include many pairs with equal length but different density. Hold out whole families, not random languages.
- Extend the replicator search beyond 6 instructions and beyond the start of the tape. The current search undercounts.
- *Gate:* H1 and H2 disagree on at least 60 language pairs.

**3. Lock predictions.** Commit H1, H2 and H3 scores, the analysis script and the held-out list, then tag the commit `prereg`. No held-out soup runs before the tag exists.

**4. Sweep.** 240 languages x 10 seeds x 16,000 epochs at 2^14. From pilot timings, about 100-240 core-hours if few ignite (12-30 hours on 8 cores). Repeat 20 languages at 2^17 to see whether rankings hold at the paper's scale.

**5. Analyze.** Many soups never ignite, so use survival methods that treat them as "not yet". Resample by language, not by run.
- *Primary test:* on held-out families, does H2 or H3 rank ignition times better than H1 (concordance, 95% interval)?
- *A null counts:* if nothing beats length, that confirms the 2024 conjecture at scale.

**6. Explain the exceptions.** Take the 20 worst-predicted languages, trace the ancestry of the first replicator in each, and say what the score missed.

**7. Write up.** Methods paper plus a Substack essay. ALIFE is the natural venue.

## Where the tokens go

Soups burn CPU, not tokens. Agents earn their tokens on:
- independent engine reimplementation from the written spec, then differential testing (Phase 0)
- red-teaming the detector (Phase 1)
- inventing languages, and hunting for ones that break the current best predictor (Phases 2 and 6)
- proposing H3 measures, scored on training families only (Phase 2)
- dissecting replicators and their ancestry by hand (Phase 6)
- a hostile referee pass over every claim (Phase 7)

## Decisions (Olivia, after Phase 0)

1. **Ignition rule.** Copies may land a few bytes off, and copying must last 4 generations. Main outcome, updated 26 December 2026 after Phase 1: at least 50% of programs are made of recently copied material, or at least 25% copy themselves, and it is still going 256 epochs later (takeover). Also logged: the first times 25% and 5% copy themselves. Reasons are in `docs/phase1.md`.
2. **Headline.** The preregistered comparison of H1, H2 and H3 across language families, including held-out ones. H3 is an add-on, not the headline.
3. **Contacting other researchers.** Wait for now.
