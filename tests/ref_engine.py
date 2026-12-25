#!/usr/bin/env python3
"""Reference interpreter, written only from docs/SPEC.md, for differential testing.

Slow and literal on purpose. Do not "fix" it by looking at the C engine: if the two
disagree, go back to the spec.

    python3 tests/ref_engine.py exec langs/x.lang [steps] < tapes > final_tapes

load_lang returns a Lang whose fields carry the spec's names: mode, h1_start, loop_rule,
J, B, L, and ops, where ops[byte] is the op number for that byte value.
"""
import sys
from collections import namedtuple

TAPE = 128
STEPS = 8192
LOOP_START, LOOP_END = 9, 10
LAST_OP = 30
LAST_LOOP_RULE = 4

Lang = namedtuple("Lang", "mode h1_start loop_rule ops J B L", defaults=(8, 4, 4))


def load_lang(path):
    with open(path) as f:
        header = [int(word) for word in f.readline().split()]
        ops = tuple(int(word) for word in f.read().split())
    if len(header) not in (3, 6):
        raise ValueError(f"{path}: expected 3 or 6 integers on the first line, found {len(header)}")
    if len(ops) != 256:
        raise ValueError(f"{path}: expected 256 op numbers after the first line, found {len(ops)}")
    mode, h1_start, loop_rule = header[:3]
    lang = Lang(mode, h1_start, loop_rule, ops, *header[3:])  # J B L default if absent
    if lang.mode not in (0, 1, 2):
        raise ValueError(f"{path}: unknown mode {lang.mode}")
    if not 0 <= lang.loop_rule <= LAST_LOOP_RULE:
        raise ValueError(f"{path}: unknown loop rule {lang.loop_rule}")
    if not all(0 <= op <= LAST_OP for op in lang.ops):
        raise ValueError(f"{path}: op numbers must be 0-{LAST_OP}")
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


def loop_holds(rule, tape, h0, h1):
    """Does the loop go round (again)?"""
    if rule == 0:
        return tape[h0] != 0
    if rule == 1:
        return True
    if rule == 2:
        return tape[h1] != 0
    if rule == 3:
        return tape[h0] != tape[h1]
    if rule == 4:
        return h0 != 0  # the head's position, not the byte under it
    raise ValueError(f"unknown loop rule {rule}")


def run_bff(lang, tape, steps):
    ip = 0
    h0 = 0
    h1 = lang.h1_start % TAPE

    for _ in range(steps):
        if ip >= TAPE:
            return
        op = lang.ops[tape[ip]]

        if op == 0:
            pass
        elif op == 1:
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
            # The start jumps when the rule fails, the end jumps when it holds.
            if loop_holds(lang.loop_rule, tape, h0, h1) == (op == LOOP_END):
                ip = find_match(lang.ops, tape, ip)
                if ip is None:
                    return
        elif op == 11:
            tape[h1] = tape[h0]
            h0 = (h0 + 1) % TAPE
            h1 = (h1 + 1) % TAPE
        elif op == 12:
            h1 = (h1 + 64) % TAPE
        elif op == 13:
            h0 = (h0 + lang.J) % TAPE
        elif op == 14:
            h0 = (h0 - lang.J) % TAPE
        elif op == 15:
            h1 = (h1 + lang.J) % TAPE
        elif op == 16:
            h1 = (h1 - lang.J) % TAPE
        elif op == 17:
            tape[h1] = tape[h0]
            h0 = (h0 - 1) % TAPE
            h1 = (h1 - 1) % TAPE
        elif op == 18:
            tape[h1] = tape[h0]
            h0 = (h0 + 1) % TAPE
            h1 = (h1 - 1) % TAPE
        elif op == 19:
            tape[h0] = tape[h1]
            h0 = (h0 + 1) % TAPE
            h1 = (h1 + 1) % TAPE
        elif op == 20:
            tape[h0], tape[h1] = tape[h1], tape[h0]
        elif op == 21:
            for i in range(lang.B):  # one byte at a time: overlapping blocks feed forward
                tape[(h1 + i) % TAPE] = tape[(h0 + i) % TAPE]
        elif op == 22:
            h0 = ip
        elif op == 23:
            h1 = ip
        elif op == 24:
            ip -= lang.L
            if ip < 0:
                return
            continue  # the target itself runs next, so no ip += 1
        elif op == 25:
            tape[h0] = (tape[h0] + tape[h1]) % 256
        elif op == 26:
            tape[h0] ^= tape[h1]
        elif op == 27:
            tape[h0] ^= 255
        elif op == 28:
            h0 = 0
        elif op == 29:
            h1 = lang.h1_start % TAPE
        elif op == 30:
            h0, h1 = h1, h0

        ip += 1  # also after a bracket jump: resume just past the matching bracket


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
