# Interpreter spec

Everything an independent implementation needs. If code and spec disagree, one of them has a bug.

## Tape and run

- A program is 64 bytes. A run concatenates two programs into a 128-byte tape, executes it, and splits it back into two programs.
- Code and data share the tape. Bytes are unsigned and all byte arithmetic wraps mod 256.
- Execution stops after at most `S` executed positions (default 8192), or when the instruction pointer leaves the tape.

## `.lang` files

Whitespace-separated integers: `mode h1_start always_loop`, then 256 op numbers. Entry `i` is the op for byte value `i`. In modes 1 and 2 the op table is ignored.

## Mode 0, BFF-like

State: `ip = 0`, `h0 = 0`, `h1 = h1_start`. Heads always wrap mod 128.
At each position, look up the op for the byte at `ip` *now* (code may have changed), perform it, then `ip += 1`. Every position visited counts as one step, including no-ops.

| No. | Op |
|---|---|
| 0 | nothing |
| 1 / 2 | `h0 -= 1` / `h0 += 1` |
| 3 / 4 | `h1 -= 1` / `h1 += 1` |
| 5 / 6 | `tape[h0] -= 1` / `tape[h0] += 1` |
| 7 | `tape[h1] = tape[h0]` |
| 8 | `tape[h0] = tape[h1]` |
| 9 | loop start: if `tape[h0] == 0`, set `ip` to the matching loop end |
| 10 | loop end: if `tape[h0] != 0`, set `ip` to the matching loop start |
| 11 | `tape[h1] = tape[h0]`, then `h0 += 1`, `h1 += 1` |
| 12 | `h1 += 64` |

- After a jump the usual `ip += 1` still applies, so execution resumes just after the matching bracket.
- Brackets match with nesting, scanning the current tape for ops 9 and 10. If there is no match, the run stops.
- The zero test is on the byte value 0, whatever op byte 0 maps to.
- If `always_loop` is 1: loop start does nothing, and loop end always jumps back.

## Mode 1, SUBLEQ

`pc = 0`. While `pc + 2 <= 127` and fewer than `S` instructions have run:

1. `a = tape[pc] mod 128`, `b = tape[pc+1] mod 128`
2. `tape[a] -= tape[b]`
3. If `tape[a]`, read as signed 8-bit, is `<= 0`: `pc = tape[pc+2]` (unsigned, read *after* the write in step 2). Otherwise `pc += 3`.

## Mode 2, RSUBLEQ4

`pc = 0`. While `0 <= pc` and `pc + 3 <= 127` and fewer than `S` instructions have run:

1. `a = (pc + tape[pc]) mod 128`, and likewise `b` from `tape[pc+1]` and `c` from `tape[pc+2]`
2. `tape[a] = tape[b] - tape[c]`
3. If `tape[a]`, read as signed 8-bit, is `<= 0`: `pc += tape[pc+3]` (signed 8-bit, read *after* the write). Otherwise `pc += 4`.

## Soup

One epoch: shuffle all programs, pair them off, run every pair once and write both halves back, then replace each byte of the soup with a random byte with probability 0.00024.
