#!/usr/bin/env python3
"""Reference interpreter, written only from docs/SPEC.md, for differential testing.

Slow and literal on purpose. Do not "fix" it by looking at the C engine: if the two
disagree, go back to the spec.

    python3 tests/ref_engine.py exec langs/x.lang [steps] < tapes > final_tapes
"""
import sys
from collections import namedtuple

TAPE = 128
STEPS = 8192
LOOP_START, LOOP_END = 9, 10

Lang = namedtuple("Lang", "mode h1_start always_loop ops")


def load_lang(path):
    with open(path) as f:
        nums = [int(word) for word in f.read().split()]
    if len(nums) != 3 + 256:
        raise ValueError(f"{path}: expected 259 integers, found {len(nums)}")
    lang = Lang(nums[0], nums[1], nums[2], tuple(nums[3:]))
    if lang.mode not in (0, 1, 2):
        raise ValueError(f"{path}: unknown mode {lang.mode}")
    if not all(0 <= op <= 12 for op in lang.ops):
        raise ValueError(f"{path}: op numbers must be 0-12")
    return lang


def run(lang, tape, steps=STEPS):
    if len(tape) != TAPE:
        raise ValueError(f"tape must be {TAPE} bytes, got {len(tape)}")
    tape = bytearray(tape)
    if lang.mode == 0:
        run_bff(lang, tape, steps)
    elif lang.mode == 1:
        run_subleq(tape, steps)
    else:
        run_rsubleq4(tape, steps)
    return bytes(tape)


def signed(byte):
    return byte - 256 if byte >= 128 else byte


def find_match(ops, tape, ip):
    """Position of the bracket matching the one at ip, or None. Does not wrap."""
    step = 1 if ops[tape[ip]] == LOOP_START else -1
    depth = 0
    pos = ip
    while 0 <= pos < TAPE:
        op = ops[tape[pos]]
        if op == LOOP_START:
            depth += 1
        elif op == LOOP_END:
            depth -= 1
        if depth == 0:
            return pos
        pos += step
    return None


def run_bff(lang, tape, steps):
    ip = 0
    h0 = 0
    h1 = lang.h1_start % TAPE
    always = lang.always_loop == 1

    for _ in range(steps):
        if ip >= TAPE:
            return
        op = lang.ops[tape[ip]]

        if op == 1:
            h0 = (h0 - 1) % TAPE
        elif op == 2:
            h0 = (h0 + 1) % TAPE
        elif op == 3:
            h1 = (h1 - 1) % TAPE
        elif op == 4:
            h1 = (h1 + 1) % TAPE
        elif op == 5:
            tape[h0] = (tape[h0] - 1) % 256
        elif op == 6:
            tape[h0] = (tape[h0] + 1) % 256
        elif op == 7:
            tape[h1] = tape[h0]
        elif op == 8:
            tape[h0] = tape[h1]
        elif op == LOOP_START or op == LOOP_END:
            if op == LOOP_START:
                jump = not always and tape[h0] == 0
            else:
                jump = always or tape[h0] != 0
            if jump:
                ip = find_match(lang.ops, tape, ip)
                if ip is None:
                    return
        elif op == 11:
            tape[h1] = tape[h0]
            h0 = (h0 + 1) % TAPE
            h1 = (h1 + 1) % TAPE
        elif op == 12:
            h1 = (h1 + 64) % TAPE

        ip += 1  # also after a jump: resume just past the matching bracket


def run_subleq(tape, steps):
    pc = 0
    done = 0
    while pc + 2 <= 127 and done < steps:
        a = tape[pc] % 128
        b = tape[pc + 1] % 128
        tape[a] = (tape[a] - tape[b]) % 256
        if signed(tape[a]) <= 0:
            pc = tape[pc + 2]  # unsigned, read after the write
        else:
            pc += 3
        done += 1


def run_rsubleq4(tape, steps):
    pc = 0
    done = 0
    while 0 <= pc and pc + 3 <= 127 and done < steps:
        a = (pc + tape[pc]) % 128
        b = (pc + tape[pc + 1]) % 128
        c = (pc + tape[pc + 2]) % 128
        tape[a] = (tape[b] - tape[c]) % 256
        if signed(tape[a]) <= 0:
            pc += signed(tape[pc + 3])  # read after the write
        else:
            pc += 4
        done += 1


def main(argv):
    if len(argv) not in (3, 4) or argv[1] != "exec":
        sys.exit("usage: ref_engine.py exec LANG [steps] < tapes > final_tapes")
    lang = load_lang(argv[2])
    steps = int(argv[3]) if len(argv) == 4 else STEPS
    data = sys.stdin.buffer.read()
    if len(data) % TAPE:
        sys.exit(f"input is {len(data)} bytes, not a multiple of {TAPE}")
    for i in range(0, len(data), TAPE):
        sys.stdout.buffer.write(run(lang, data[i:i + TAPE], steps))


if __name__ == "__main__":
    main(sys.argv)
