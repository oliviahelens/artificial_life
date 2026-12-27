# Phase 6: the 20 languages improbability got most wrong

27 December 2026. Everything here was looked at after the held-out result, so it explains and suggests; it proves nothing about new languages. The 20 were picked by a fixed rule (`scripts/exceptions.py --pick`): the largest gap between the takeover time H2 predicted and the one seen, in doublings. Unless stated otherwise, traces cover 3 soups per language.

A copier here is a program that passes the copy test and passes again in 2 of 3 repeats, the same rule as the H2 scores. My first counts skipped the repeats and let some lucky scraps through; all were redone on 27 December and no cause changed.

## In short

H2 asks: how likely is a random program to copy itself? The misses show six things that question leaves out.

| What the score missed | Languages | Effect |
|---|---|---|
| **One meeting makes far more copiers than there were** | `inv_domino` `inv_crystal` `set_bothip_4` `mix_11` `mix_05` | sooner |
| **Stepping stones** | `inv_fenced_ladder` `inv_locked_ladder` | sooner |
| **Fragments that spread without ever copying themselves properly** | `inv_stub` `inv_conveyor` (and partly `mix_05`) | sooner |
| **Copiers arrive on time, then stall or crash** | `mix_21` `inv_anchor` `inv_second_seat` `mix_06` | later |
| **The first copiers are too poor to spread** | `mix_20` `mix_04` `inv_zebra` `inv_ladder` | later |
| **No luck in the first draw, then a long wait for a mutant** | `mix_38` (measured), `mix_35` `skew_copy_16` (likely) | later |

## Sooner than predicted

**Copiers are made, not drawn.** Copiers per million programs, in the random soup and after every program has met one random partner:

| Language | Random | After one meeting | Programs tried |
|---|---|---|---|
| `inv_crystal` | 63 | 857,417 | 1 million |
| `inv_domino` | 0 | 93,576 | 1 million |
| `mix_05` | 0.9 (14 found) | 168 | 16 million |
| `mix_11` | 0.9 (15 found) | 15 | 16 million |
| `set_bothip_4` | 0.3 (4 found) | 6.8 | 16 million |

In `inv_domino`, any program whose first byte is a copy instruction turns the whole tape into that one byte. The parent looks nothing like its child, so it fails the copy test, but the child copies itself perfectly.

Traced back, the winning family's founder failed the copy test in all 15 soups of these five languages (3 each). In 12 of the 15, a descendant one to three births later passed it (the first child in 10). The other three were `mix_05` (2), where 8-byte fragments also spread, and `mix_11` (1).

**That is not special to these five.** The referee asked for a control, so I traced every other language, training ones included, whose seeds 1-3 were all taken over by epoch 512: 69 languages, 207 soups.

| H2, bits | Soups | No copier in the random soup | Founder is a copier | First copier 1-3 births later | Later | None in the line |
|---|---|---|---|---|---|---|
| 0-10 | 54 | 0 | 45 | 7 | 2 | 0 |
| 10-14 | 69 | 6 | 39 | 16 | 7 | 7 |
| 14-18 | 54 | 39 | 9 | 31 | 10 | 4 |
| 18-24 | 30 | 29 | 0 | 22 | 5 | 3 |

Where copiers are common, a random one founds the family. Where they are rare, the soup makes its first copier out of programs that are not: at 18-24 bits, 29 of the 30 random soups held no copier at all, and 21 of those 29 had one in the winning family by epoch 48. Mutation is unlikely to explain that. By then it has changed about 12,000 programs, and copiers are rarer than 1 in 260,000. So H2 is not literally the wait for a lucky draw. It ranks languages well because the odds of drawing a copier and of making one usually go together. These five are the ones where they do not. (Only fast takeovers could be traced, so slow languages may differ.)

**The same count does not explain every miss.** One meeting also multiplies copiers in `inv_anchor` (50 to 577 per million) and `mix_21` (21 to 150), which were taken over *later* than predicted.

**Stepping stones.** No program in the six random soups passed the copy test. The founders of the winning families left between 0 and 4 bytes of themselves in a random partner, averaged over both seats, and their descendants left more and more. Share of programs that copy at least this many of their own bytes into a random partner, `inv_fenced_ladder`, mean of 3 soups:

| Epoch | 2 bytes | 4 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|
| 0 | 25% | 6% | 2% | 0.40% | 0.11% | 0.04% |
| 16 | 76% | 30% | 8% | 2% | 0.68% | 0.28% |
| 32 | 99% | 84% | 40% | 12% | 3% | 1% |
| 48 | 100% | 100% | 89% | 49% | 16% | 5% |
| 64 | 100% | 100% | 100% | 93% | 57% | 21% |
| 80 | 100% | 100% | 100% | 100% | 95% | 66% |

Each step becomes common before the next one takes off. That is H3 as PLAN.md first meant it, a supply of partial copiers that improve step by step, and here it is real: H2 put the chance of a copier at 1 in 2^41, and all 10 soups were taken over by epoch 72. `inv_locked_ladder` climbed the same way, more slowly: its 10 soups took 200 to 352 epochs.

**Why ladders do not always work.** `inv_ladder` has the same one-byte copy instruction and far more partial copiers at the start, yet nothing climbed for 240 epochs in any of the 3 soups. (All 10 of its soups were taken over later, at epochs 896 to 2,112.) A likely reason, from reading the rules rather than testing them: with no halt instruction the partner's copy instructions also work for the first program, so being a better copier earns little.

**Fragments.** `inv_stub` copies 10 bytes and can never reach the 12 the copy test needs. `inv_conveyor` copies everything 3 bytes out of place each time, which the test rejects. Neither ever produced a program that passed. Both show takeover at epoch 512 in every soup only because that is the first time the rule looks at soups without copiers; the real moment was probably earlier.

## Later than predicted

**On time, then stalled.** In `mix_21`, `inv_anchor` and `inv_second_seat`, copiers reached 5% of the soup by epoch 72 in all 30 soups. Then they usually stayed a minority. (`inv_second_seat` is a mixed case: 5 of its 10 soups were taken over by epoch 32, and the three traced are among the other five.) Copiers left after a copier meets one other program (2 = it copied itself, 1 = no gain), at epoch 64, one figure per soup:

| Language | Meets another copier | Meets any other resident |
|---|---|---|
| `mix_21` | 0.83, 0.61, 0.89 | 0.65, 0.51, 0.71 |
| `inv_anchor` | 1.81, 1.77, 1.17 | 0.94, 0.91, 0.92 |
| `inv_second_seat` | 1.32, 1.58, 1.46 | 0.62, 0.68, 0.71 |

So copiers lose ground whenever they meet the rest of the soup. In `mix_21` they even spoil each other at first.

**Boom and bust.** In `mix_06`, copiers passed 5% in 8 of 10 soups and never lasted. In one soup they reached 90% by epoch 128 and were down to a single program by epoch 512; in another they went from 60% at epoch 512 to none at 1,024. Its programs still held the family's bytes, but scrambled: the commonest opening (24 bytes) went from 4,067 programs to 114 between epochs 128 and 256.

**Poor first copiers.** `mix_20` starts with about 35 copiers and `mix_04` with about 5, but most cannot hold their numbers. In `mix_20` a copier meeting a random program left about 0.5 copiers at epoch 64. By epoch 1,024 copiers were the majority in two of the three soups, and there they left 1.2-1.3: they had waited for a better copier. The third soup counts as taken over from epoch 352 on copied material alone, with copiers still under 5%. In `inv_zebra` one copier in about 500 founds a family, which H3 does account for.

**Long waits.** H2 is the chance for a fresh random program, but a soup gets only one fresh draw, at the start. After that, about 250 programs an epoch change by one byte, and far fewer of those are copiers. In `mix_38` that was 1.7 per million changed programs at the start, 3 at epoch 256 and 6 at epoch 1,024 (5, 9 and 18 found in 3 million each), against 26 per million fresh programs. That means one new copier every 700 to 2,400 epochs. The 8 soups taken over took 448 to 10,400. So the supply did not dry up as those soups aged; it rose. `mix_35` and `skew_copy_16` look the same, but too few copiers turned up to measure a rate.

## What this suggests

1. **Count copiers after a meeting, not before.** The chance that one meeting of two random programs leaves a copier is as easy to measure as H2.
2. **Count only copiers that spread.** H3's founding chance asks whether the copies look like the parent. It should ask whether they can copy themselves.
3. **Stepping stones need their own score.** Having many partial copiers is not enough (`inv_ladder`); a better partial copier must also leave more offspring.

**The first suggestion, tried on all 244 languages.** It helps, but mostly in the five languages that gave me the idea. I counted copiers after one meeting in 1 million programs per language (80,000 or more in the 14 languages below 8 bits, cut to save time before looking at the data). Only 97 languages gave the 5 copiers needed for an estimate; the rest kept H2.

| Lead in C over H2 (95%) | Count after one meeting | H3 | H3 using the new count |
|---|---|---|---|
| Held-out, 119 languages | +0.020 (0.004 to 0.038) | +0.021 (0.007 to 0.042) | +0.040 (0.021 to 0.069) |
| Held-out without those five | +0.005 (−0.004 to 0.017) | +0.018 (0.005 to 0.040) | +0.024 (0.009 to 0.048) |
| Training, 125 languages | +0.005 (−0.001 to 0.011) | +0.025 (0.002 to 0.052) | +0.029 (0.007 to 0.057) |

After a meeting, copiers were more than twice as common as H2 says in 37 languages and clearly rarer (over 0.5 bits) in 3. The row without the five was added after I saw the other two. A fair test needs new languages.

## Limits

- Causes were assigned by me from traces, not by an automatic rule. Only three soups per language were traced, and copier counts in the late ones stop at epoch 4,096.
- A family line follows bytes: a program counts as a child if one meeting leaves it with 8 or more different bytes of its partner (1 for `inv_domino`, whose copies are all the same byte).

Data: `runs/phase6_*.jsonl`, all made with engine `939bce3d93f9` (older rows lack the `engine` field). Code: `scripts/exceptions.py`, `scripts/founders.py`, `scripts/children.py`, `tools/ancestry.c`; `tests/test_ancestry.py` checks that the tool follows exactly the soups the engine ran.
