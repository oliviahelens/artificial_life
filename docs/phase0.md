# Phase 0 gate report

25 December 2026. Engine hash `74bff971cfcd`. One engine and one detector throughout; no held-out language was run.

## Gate

| Requirement | Result |
|---|---|
| Engine agrees with cubff | **Pass, after a fix.** 0 differences in 640,000 tapes (bff, subleq, rsubleq4). The original engine ran SUBLEQ and RSUBLEQ4 wrongly. An independent interpreter written from `SPEC.md` also agrees: 0 of 978 tapes differ in each of 14 languages. |
| Both hand-written replicators copy themselves | **Half pass.** The paper's 25-byte RSUBLEQ4 program works. The paper's 60-byte SUBLEQ program could not be found, so a new 51-byte one was used; it works in both engines. |
| BFF ignition compatible with about 40% | **Pass, but a weak test.** 4 of 10 seeds ignited (95% interval 12-74%). By the paper's own entropy measure, 6 of 10 (26-88%). |
| Nobody has done the sweep | **Not found, about 85% sure.** Citation indexes and arXiv search were blocked, so the search has gaps. Part of H3 has been done (below). |

## BFF, 131,072 programs, 16,000 epochs

| Seeds | Outcome |
|---|---|
| 2, 3, 4 | Ignited at epochs 2,464, 3,168 and 768. |
| 5 | Logged as ignited at 10,432. By direct check, 37% of programs already copied themselves at epoch 1,280 (9% through 4 generations). |
| 7, 10 | Not ignited by this test, but see the correction below. Self-copiers arose (epochs near 13,500 and 6,000) and persisted as a minority: peaking near 10% and 22% of the soup (seed 10 traced only to epoch 11,900; it stayed under 25% after that). Many other programs carry broken pieces of them. |
| 1, 6, 8, 9 | Not ignited by epoch 16,000. Entropy stayed near 0.13. |

**Correction, 25 December 2026 (Phase 1).** Calling the copiers in seeds 7 and 10 a persistent minority was misleading. Tracking where every byte came from shows that 66% (seed 7, epoch 16,000) and 78% (seed 10, epoch 10,016) of programs were made of material copied at least twice in the previous 32 epochs. Most of those copies cannot copy further, so the copy test does not count them. By that measure copiers took over in 6 of 10 BFF soups, not 4: the same six that passed the entropy mark.

## The ignition test has a blind spot

It compares byte 1 with byte 1, so it misses copies that land off by a byte. In seed 5 at epoch 8,769, it scored 1% of programs as copiers; allowing a shift, 97% copy themselves and still do after 4 generations. Random soups, and soups before copiers appear, score 0 either way.

In 12 dense4 soups (16,384 programs, 3,000 epochs) the test found 6 ignitions and missed 1 (seed 7: 0% aligned, 43% with shifts). All 12 crossed entropy 1, and 4 of those had no copiers at all, so the pilot's rule against using entropy stands.

It also has the opposite fault: programs that copy once but whose offspring do not copy still count.

## What changes from the pilot

- **SUBLEQ zeros in the pilot were void.** On the fixed engine: subleq 0/10 and rsubleq4 0/10 seeds (16,384 programs, 16,000 epochs).
- **The "improbability (bits)" column is far too high.** Measured by drawing random programs and requiring 4 generations of copying, shifts allowed:

| Language | Drawn | Breed true | Measured bits | Pilot |
|---|---|---|---|---|
| ca_half | 20M | 13,289 | 10.6 | 24 |
| half_start | 20M | 227 | 16.4 | 37 |
| half_jump | 20M | 9 | about 21 | 45 |
| dense4 | 100M | 40 | about 21 | 59 |
| dense2, no_arith, copy_advance, one_copy, always_loop | 20M each | 0 | over 22 | 69-80 |
| bff | 100M | 0 | over 25 | 79 |

- **The case for H3 needs replacing.** It rested on 59 bits being out of reach for dense4. The measured figure is about 21.

## Prior work that matters

- Gallego, `vicgalle/coevolution-soup` (July 2026, unreviewed): tests stepping stones in one synthetic language family. We would not be first on H3.
- Knierim et al., arXiv 2607.01483 (the 2024 paper's group): compares blind random search with soups in one BFF variant, and separates first appearance from takeover.
- `scartoon/replicator-soup`: planned a sweep of about 20 languages and had not run it.
- `sxtj/primordial`: 330 random universes, 7 with replicators, no predictor.

## Data

`runs/phase0_*.jsonl`. Tools: `tools/sample.c`, `tools/shift_copies.c`, `tools/draw_shift.c`.
