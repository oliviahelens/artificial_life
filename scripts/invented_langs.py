"""45 invented languages for the study, designed blind to all results. Designs only: this file writes nothing and imports nothing from the project.

INVENTED is a list of dicts: name, codes (op name -> number of byte codes), h1, rule, J, B, L, note, aim.
Op names are those of make_langs.py, and every design is mode 0. Run this file directly to check the designs.

Words used in the notes. First seat / second seat: the program fills tape bytes 0-63 / 64-127. "N ops" is the shortest copier
found by hand, not by search. "1 in N" is a pencil estimate of how many random programs already copy, good to about a factor of 3.
RB without LB is used as a halt: with loop rule 1 it always stops the run.
"""
INVENTED = []


def add(aim, name, codes, note, h1=0, rule=0, J=8, B=4, L=4):
    INVENTED.append(dict(name='inv_' + name, codes=codes, h1=h1, rule=rule, J=J, B=B, L=L, note=note, aim=aim))


# ---- H1 against H2: length and probability pull apart ----
A = 'H1vsH2'
add(A, 'needle', dict(BLOCK=1, RB=200), h1=64, rule=1, B=64,
    note='One op copies the whole program, but most other bytes halt the run, so I expect the shortest possible copier, about 1 random program in 200, and a fast takeover because halting neighbours never overwrite it.')
add(A, 'mine_pair', dict(HALFJ=1, BLOCK=1, RB=128), rule=1, B=64,
    note='A 2-op copier whose two ops each have one code and must both run before any of the 128 halt codes, so it is very short yet only about 1 in 17,000, and I expect it to be slower than its length suggests.')
add(A, 'tight_two', dict(CPADV=1, BACK=1), h1=64, L=1,
    note='The jump back reaches only one byte, so the 2-op copier works only when its ops touch (about 1 in 1,000), and I expect it to lose to the 3-op inv_loose_three.')
add(A, 'loose_three', dict(LB=2, CPADV=2, RB=2), h1=64,
    note='The plainest loop copier, 3 ops with any gaps allowed and about 1 in 50, which is longer but far commoner than inv_tight_two and also serves as the first-seat twin of inv_second_seat.')
add(A, 'noisy_three', dict(LB=2, CPADV=2, RB=2, DEC=50, INC=50, NOT=50), h1=64,
    note='The same 3-op copier and the same codes as inv_loose_three plus 150 arithmetic codes that ruin any loop they fall into, so length is unchanged, probability drops to about 1 in 12,000, and I expect a much slower takeover.')
add(A, 'flood', dict(CPADV=128), h1=64,
    note='Half of all bytes copy one byte and step on and there are no loops, so the shortest copier needs about 12 ops yet nearly every random program is one, and I expect takeover almost at once.')
add(A, 'two_routes', dict(CPADV=100, LB=1, RB=1), h1=64,
    note='A rare 3-op loop copier sits beside the certain 12-op loop-free route of inv_flood, so length says 3 but the long route does all the work, and I expect it to behave like inv_flood.')
add(A, 'brickwork', dict(BLOCK=40, H0F=40, H1F=40), h1=64, J=4, B=4,
    note='Copies are laid as 4-byte bricks with no loops, so the shortest copier needs 7 ops, but all three ops are very common and many orders work, and I expect it to be faster than its length suggests.')
add(A, 'long_walk', dict(H1I=56, LB=36, CPADV=44, RB=12), h1=56,
    note='The second head starts 8 short and must be walked home by 8 very common steps, giving an 11-op copier at about 1 in 300, and I expect it to beat the 4-op inv_short_ride.')
add(A, 'short_ride', dict(H1F=1, LB=1, CPADV=1, RB=1), h1=56, J=8,
    note='The same missing 8 steps as inv_long_walk are covered by one rare jump, giving a 4-op copier at only about 1 in 7,000, so length and probability rank this pair in opposite orders.')
add(A, 'xor_forge', dict(XOR=24, H0F=12, H1F=24, H0I=12, H1I=12, LB=8, RB=8), rule=3, J=64,
    note='There is no copy op, so a copier must blank each target byte by XORing it with itself and then XOR in the source, which takes 9 common ops (about 1 in a million), and I expect takeover rarely or never.')
add(A, 'jostled_four', dict(HALFJ=1, LB=1, CPADV=1, RB=1, H0D=24, H0I=24, H1D=24, H1I=24),
    note='A 4-op copier with one code per op among 96 codes that push the heads out of line, so it is short but about 1 in a million, and I expect it to be much slower than its length suggests.')
add(A, 'one_long', dict(HALFJ=6, CP01=6, H0I=6, H1I=6, LB=6, RB=6),
    note='A 6-op copier with only one recipe apart from the order inside the loop, which is the baseline for inv_many_long and inv_disguise.')
add(A, 'many_long', dict(HALFJ=6, H0F=6, H0B=6, H1F=6, H1B=6, CP01=6, CP10=6, H0I=6, H1I=6, LB=6, RB=6), J=64,
    note='The shortest copier has 6 ops as in inv_one_long but five times as many first-seat recipes, while five more kinds of op get in the way, so it tests whether the number of solutions or the interference wins.')
add(A, 'disguise', dict(HALFJ=2, H1F=2, H1B=2, CP01=3, BLOCK=3, H0I=6, H1I=6, LB=6, RB=6), J=64, B=1,
    note='With J=64 and B=1 several ops are exact synonyms, so this is inv_one_long in disguise with six times as many recipes made of rarer ops, and I expect the same speed as inv_one_long.')
add(A, 'palindrome', dict(LB=12, CPMIR=12, RB=12), h1=127,
    note='Every copy comes out backwards, so the 3-op loop breeds dead children and a lasting copier must read the same both ways (5 ops), yet the ops are common enough that I expect it to be about as likely as inv_loose_three.')

# ---- H3 against H2: partial copying and complete copiers pull apart ----
A = 'H3vsH2'
add(A, 'ladder', dict(CPADV=8), h1=64,
    note='The only op copies one byte and steps on, so every program copies a few bytes and each further op adds one, and with complete copiers under 1 in 100 I expect a takeover only if partial copying really builds up.')
add(A, 'locked_ladder', dict(CPADV=8, HALFJ=2),
    note='The ladder of inv_ladder does nothing until a rare op moves the second head to the other half, so partial copying is cut to a small fraction, and I expect it to be clearly slower than inv_ladder.')
add(A, 'fenced_ladder', dict(CPADV=20, RB=20), h1=64, rule=1,
    note='The one-byte ladder plus an equally common halt, so 12 copies in a row before a halt is about 1 in 4,000, but the first program always wins and each extra copy op helps it, and I expect a steady climb.')
add(A, 'stub', dict(BLOCK=6), h1=64, B=10,
    note='The only op copies the first 10 bytes and nothing can move the heads, so no complete copier exists by the 12-byte test although most programs spread a fragment, and I expect fragments to drift through the soup.')
add(A, 'stairs8', dict(BLOCK=10, H0F=5, H1F=5), h1=64, J=8, B=8,
    note='Each block op copies 8 bytes, enough to carry its own code but too little to count as a copier, and two moves and another block add 8 more, so I expect useful half-steps to make it faster than its complete copiers suggest.')
add(A, 'all_or_nothing', dict(HALFJ=1, BLOCK=1), B=64,
    note='One op moves the second head and one copies all 64 bytes, so a program copies everything or nothing with no half-steps at all, and at about 1 in 30 I expect a fast takeover without any partial copying.')
add(A, 'rare_key', dict(HALFJ=1, LB=12, CPADV=12, RB=12),
    note='Copy loops are common, but both heads start on the same byte, so they copy nothing until one rare op separates them, leaving no useful half-steps, and I expect speed to follow the complete copiers alone.')
add(A, 'mule', dict(CPMIR=6, BACK=6), h1=127, L=1,
    note='A copy op touching a jump back makes one perfect but reversed and sterile child, and only the triple copy-jump-copy breeds true, so I expect many one-generation copies and far fewer lasting ones.')
add(A, 'confetti', dict(H0IP=30, H1IP=30, HALFJ=30, CP01=60),
    note='Programs constantly throw single bytes of themselves into the other half, but with no loops or steps each byte costs about four ops, so I expect heavy partial copying and never a complete copier.')
add(A, 'musical_chairs', dict(SWAP=16, H0I=16, H1I=16, LB=8, RB=8), h1=64,
    note='Bytes can only be swapped, never duplicated, so copying is impossible although material crosses between programs all the time, and any takeover reported here is a false alarm.')
add(A, 'one_step_up', dict(CPADV=12, BACK=1), h1=64, L=60,
    note='A few copy ops copy a few bytes, and a single rare jump back in the last 4 bytes turns that into a complete copy, so nearly every partial copier is one lucky mutation from success, and I expect a fast takeover.')
add(A, 'two_way_street', dict(CPADV=24, CP10A=24), h1=64,
    note='Half of the copy ops export a byte and half import one, so programs blend instead of one winning and a complete copier needs a run of exports, and I expect plenty of partial copying that leads nowhere quickly.')
add(A, 'half_is_enough', dict(BLOCK=3, H0F=3, H1F=3), h1=64, J=32, B=32,
    note='One block op already copies half the program including itself and a full copy needs 4 ops, so the half-step is as good as the goal, and I expect it to be very easy.')
add(A, 'frozen_draft', dict(LB=6, CPADV=6, RB=6), h1=64, rule=3,
    note='The copy loop stops at the first byte that already matches, so partial copies are never finished on a second meeting, and I expect the 3-op copier to spread while its half-steps go to waste.')
add(A, 'crystal', dict(BLOCK=4), h1=8, B=128,
    note='The block overlaps itself, so one op tiles both programs with the first 8 bytes of the tape, and since no random parent survives its own copying the copy test should see almost nothing at the start while crystals form at once.')

# ---- Free inventions ----
A = 'free'
add(A, 'anchor', dict(H1IP=2, CP10A=2, LB=2, RB=2), rule=2,
    note='A 4-op copier reads from its own position and writes from byte 0, so it slides to the front of its child, after which it copies itself from the second seat and does no harm from the first, and I expect it to beat its odds.')
add(A, 'compass', dict(H0IP=4, H1IP=4, H1D=4, HALFJ=4, CPADV=4, BACK=4), L=1,
    note='A 6-op copier finds itself wherever it sits and so can win from both seats, which makes it long and rare but I expect unusually fast growth once it appears.')
add(A, 'drifter', dict(H0IP=6, H1IP=6, HALFJ=6, CPADV=6, LB=6, RB=6), rule=4,
    note='Copiers can find themselves, but the two heads can never be set from the same place, so every simple copy lands at least one byte off and family lines fall off the end, and I expect bursts that may or may not last.')
add(A, 'domino', dict(CPADV=24), h1=1,
    note='A copy op in the very first byte overwrites each next byte just before it runs, so one op at one position turns the whole tape into copies of itself, while any other first byte smears dead matter, and I expect a coin-flip war.')
add(A, 'conveyor', dict(BLOCK=4), h1=63, B=128,
    note='One op copies the whole program about 3 bytes out of place, and code pushed off the front comes back at the end, so I expect it to fail any test that demands a fixed position and yet to live for ever.')
add(A, 'doorstep', dict(LB=6, CPADV=6, RB=6), h1=64, rule=4,
    note='Loops run only while the first head is off byte 0, where it starts, so the obvious 3-op copier never enters its own loop and a copy op is needed on the doorstep, and I expect a modest delay against a plain loop.')
add(A, 'second_seat', dict(LB=2, CPRET=2, RB=2), h1=64,
    note='The twin of inv_loose_three with the same length, codes and odds, but copying runs backwards, so it wins only from the second seat when the neighbour lets it run and wrecks itself from the first, and I expect slow growth or none.')
add(A, 'origami', dict(CPMIR=6, H1I=6, LB=6, RB=6), h1=64,
    note='The obvious 3-op loop folds each program onto itself and passes almost nothing across, while a 5-op loop with two extra steps undoes the mirror and copies perfectly, and I expect the fold to slow things down.')
add(A, 'one_legged', dict(H0I=8, XCH=8, CP01=8, LB=8, RB=8), h1=64,
    note='The second head can move only by trading places with the first, so the natural 5-op loop smears one byte and the real copier needs 7 ops with two exchanges, and I expect it to be hard.')
add(A, 'zebra', dict(CP01=3, H0F=3, H1F=3, LB=3, RB=3), h1=64, J=65,
    note='Heads leap 65 bytes, so even bytes are exported and odd bytes imported, and only a 5-op copier lying entirely on even places (or odd ones, from the second seat) survives, so I expect it to be rare with two lanes that can coexist.')
add(A, 'add_forge', dict(LB=16, DEC=16, RB=16, ADD=16, H0I=16, H1I=16, H0F=16, BACK=16), J=64, L=6,
    note='With no copy op, each byte must be counted down to zero and then added to, by 8 ops of which 7 must touch, and the step limit stops it after about 30 bytes, so I expect it to be nearly impossible.')
add(A, 'borrowed_floor', dict(CP10A=2, BACK=1), h1=64, L=64,
    note='The jump back is one whole program long, so a 2-op copier can loop only through its neighbour and is stopped by the arrival of its own jump, copying exactly what it needs while staying nearly harmless in the first seat, and I expect it to be easy.')
add(A, 'salmon', dict(XOR=24, H0F=12, H1F=24, H0I=12, H1I=12, LB=8, RB=8), J=64,
    note='The same codes and the same 9-op copier as inv_xor_forge, but under this loop rule it does not stop when the copy is done, so it makes a healthy child and then erases its own loop, and with one death per birth I expect no takeover.')
add(A, 'fallow', dict(XOR=12, H0I=12, H1I=12, LB=12, RB=12), h1=64, rule=2,
    note='XOR copies only onto zeros, and almost nothing here makes zeros, so the 5-op loop copies perfectly into blank ground but scrambles everything else, and I expect it to be nearly impossible.')

if __name__ == '__main__':
    import re
    from collections import Counter
    OPS = set('H0D H0I H1D H1I DEC INC CP01 CP10 LB RB CPADV HALFJ H0F H0B H1F H1B CPRET CPMIR CP10A SWAP BLOCK '
              'H0IP H1IP BACK ADD XOR NOT H0Z H1Z XCH'.split())
    KEYS = {'name', 'codes', 'h1', 'rule', 'J', 'B', 'L', 'note', 'aim'}
    LIMITS = dict(h1=(0, 127), rule=(0, 4), J=(1, 128), B=(1, 128), L=(1, 64))
    assert len(OPS) == 30 and len(INVENTED) == 45, len(INVENTED)
    everyone = {d['name'] for d in INVENTED}
    names, designs = set(), {}
    for d in INVENTED:
        n = d['name']
        assert set(d) == KEYS, (n, 'keys')
        assert re.fullmatch(r'inv_[a-z0-9_]+', n) and n not in names, (n, 'name is malformed or repeated')
        names.add(n)
        assert d['codes'] and set(d['codes']) <= OPS, (n, 'unknown op')
        assert all(type(k) is int and k >= 1 for k in d['codes'].values()), (n, 'code counts')
        assert sum(d['codes'].values()) <= 250, (n, 'too many op bytes')
        for key, (lo, hi) in LIMITS.items():
            assert type(d[key]) is int and lo <= d[key] <= hi, (n, key)
        assert d['aim'] in ('H1vsH2', 'H3vsH2', 'free'), (n, 'aim')
        assert d['note'].endswith('.') and '\n' not in d['note'] and '. ' not in d['note'], (n, 'the note must be one sentence')
        assert set(re.findall(r'inv_[a-z0-9_]+', d['note'])) <= everyone, (n, 'note names an unknown language')
        assert len(d['codes']) <= 16, (n, 'engine/spark enum has room for 16 kinds of op')
        # J, B and L count as different only if an op uses them
        c = d['codes']
        used = (d['h1'], d['rule'] if {'LB', 'RB'} & set(c) else None, d['J'] if {'H0F', 'H0B', 'H1F', 'H1B'} & set(c) else None,
                d['B'] if 'BLOCK' in c else None, d['L'] if 'BACK' in c else None, tuple(sorted(c.items())))
        assert used not in designs, (n, 'same design as', designs.get(used))
        designs[used] = n
    unused = OPS - {o for d in INVENTED for o in d['codes']}
    print(f"{len(INVENTED)} languages pass", dict(Counter(d['aim'] for d in INVENTED)))
    print('kinds of op per language', min(len(d['codes']) for d in INVENTED), 'to', max(len(d['codes']) for d in INVENTED),
          '| op bytes', min(sum(d['codes'].values()) for d in INVENTED), 'to', max(sum(d['codes'].values()) for d in INVENTED))
    print('second head starts', sorted({d['h1'] for d in INVENTED}), '| loop rules', dict(sorted(Counter(d['rule'] for d in INVENTED).items())), '| ops never used', sorted(unused))
