"""Write the Phase 2 language families to langs/families/ and list them in langs/families.csv. python3 scripts/make_langs.py
Each family changes one feature of BFF, crossed with op density (byte codes per op) so that equal-length languages differ in improbability."""
import csv, itertools, random
from pathlib import Path
R = Path(__file__).resolve().parent.parent; D = R/'langs/families'; D.mkdir(exist_ok=True)
N = dict(H0D=1, H0I=2, H1D=3, H1I=4, DEC=5, INC=6, CP01=7, CP10=8, LB=9, RB=10, CPADV=11, HALFJ=12, H0F=13, H0B=14, H1F=15, H1B=16,
         CPRET=17, CPMIR=18, CP10A=19, SWAP=20, BLOCK=21, H0IP=22, H1IP=23, BACK=24, ADD=25, XOR=26, NOT=27, H0Z=28, H1Z=29, XCH=30)
HEADS, ARITH, COPY, LOOP = ['H0D', 'H0I', 'H1D', 'H1I'], ['DEC', 'INC'], ['CP01', 'CP10'], ['LB', 'RB']
BFF = HEADS + ARITH + COPY + LOOP
rows = []
def lang(family, name, codes, h1=0, rule=0, J=8, B=4, L=4, note=''):
    """codes: op name -> number of byte codes. Which bytes get which op is random but fixed per language name; byte 0 is never an op."""
    assert sum(codes.values()) <= 250, name
    rng = random.Random('codes:' + name); free = rng.sample(range(1, 256), 255); t = [0]*256
    for o, k in codes.items():
        for _ in range(k): t[free.pop()] = N[o]
    (D/f'{name}.lang').write_text(f'0 {h1} {rule} {J} {B} {L}\n' + '\n'.join(' '.join(map(str, t[i:i+32])) for i in range(0, 256, 32)) + '\n')
    rows.append(dict(name=name, family=family, h1=h1, rule=rule, J=J, B=B, L=L, ops=' '.join(f'{o}:{k}' for o, k in codes.items()), op_bytes=sum(codes.values()), note=note))
even = lambda ops, k: {o: k for o in ops}
# 1. Density: every op has k codes
for k in [1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24]: lang('density', f'dens_{k}', even(BFF, k))
# 2. Skew: only one group of ops is common; the rest have 2 codes
for g, ops in dict(heads=HEADS, arith=ARITH, copy=COPY, loop=LOOP).items():
    for k in [4, 8, 16, 32]: lang('skew', f'skew_{g}_{k}', {o: k if o in ops else 2 for o in BFF})
# 3. Head start: where the second head begins
for h in [4, 16, 32, 48, 60, 64, 68, 96]:
    for k in [1, 2, 4]: lang('head_start', f'head_{h}_{k}', even(BFF, k), h1=h)
# 4. Copy style: which copy ops exist
STYLES = {'01': ['CP01'], '10': ['CP10'], 'adv': ['CPADV'], 'ret': ['CPRET'], 'mir': ['CPMIR'], 'adv10': ['CP10A'], 'swap': ['SWAP'], 'block4': ['BLOCK'], 'block16': ['BLOCK']}
for n, c in STYLES.items():
    for k in [1, 2, 4]: lang('copy_style', f'copy_{n}_{k}', even(HEADS + ARITH + c + LOOP, k), B=16 if n == 'block16' else 4)
# 5. Loop rule: when a loop goes round again, or a plain jump back instead of brackets
for n, r in dict(always=1, h1=2, differ=3, head=4).items():
    for k in [1, 2, 4, 8]: lang('loop_rule', f'loop_{n}_{k}', even(BFF, k), rule=r)
for d in [3, 5, 8]:
    for k in [2, 4]: lang('loop_rule', f'loop_back{d}_{k}', even(HEADS + ARITH + COPY + ['BACK'], k), L=d)
# 6. Arithmetic
for n, a in {'none': [], 'inc': ['INC'], 'dec': ['DEC'], 'add': ['ADD'], 'xor': ['XOR'], 'not': ['NOT']}.items():
    for k in [2, 4, 8]: lang('arithmetic', f'arith_{n}_{k}', even(HEADS + a + COPY + LOOP, k))
# 7. Jumps: BFF plus long moves of the second head, or of both
for j in [2, 4, 8, 16, 32, 64]:
    for k in [1, 2, 4]: lang('jump', f'jump_{j}_{k}', even(BFF + ['H1F'] + (['H1B'] if j < 64 else []), k), J=j)
for j in [8, 32]:
    for k in [1, 2]: lang('jump', f'jumpboth_{j}_{k}', even(BFF + ['H0F', 'H0B', 'H1F', 'H1B'], k), J=j)
# 8. Head tricks: BFF plus one op that sets heads
for n, a in {'h0ip': ['H0IP'], 'h1ip': ['H1IP'], 'bothip': ['H0IP', 'H1IP'], 'reset': ['H0Z', 'H1Z'], 'exchange': ['XCH']}.items():
    for k in [1, 2, 4]: lang('head_set', f'set_{n}_{k}', even(BFF + a, k))
for k in [1, 2, 4]: lang('head_set', f'set_reset64_{k}', even(BFF + ['H0Z', 'H1Z'], k), h1=64)
# 9. Mixtures: random combinations of all of the above
rng = random.Random('mixtures')
for i in range(40):
    while True:
        copy = rng.sample(['CP01', 'CP10', 'CPADV', 'CPRET', 'CPMIR', 'CP10A', 'SWAP', 'BLOCK'], rng.choice([1, 1, 2, 3])); heads = rng.sample(HEADS, rng.randint(2, 4))
        extra = rng.sample(['HALFJ', 'H0F', 'H0B', 'H1F', 'H1B', 'H0IP', 'H1IP', 'H0Z', 'H1Z', 'XCH'], rng.choice([0, 1, 1, 2, 3])); ar = rng.sample(['DEC', 'INC', 'ADD', 'XOR', 'NOT'], rng.choice([0, 1, 2]))
        lp = rng.choice([LOOP, LOOP, LOOP, ['BACK'], LOOP + ['BACK']]); k = rng.choice([1, 1, 2, 2, 3, 4, 6])
        codes = {o: max(1, round(k*rng.choice([.5, 1, 1, 2]))) for o in heads + ar + copy + lp + extra}
        if sum(codes.values()) <= 200: break
    lang('mixture', f'mix_{i:02d}', codes, h1=rng.choice([0, 0, 0, 16, 32, 64, 64, 96]), rule=rng.choice([0, 0, 0, 1, 2, 3, 4]), J=rng.choice([2, 4, 8, 16, 32]), B=rng.choice([2, 4, 8]), L=rng.choice([3, 4, 6, 10]))
# 10. Invented by an agent that had not seen any soup results
import sys; sys.path.insert(0, str(R/'scripts')); from invented_langs import INVENTED
for d in INVENTED: lang('invented', d['name'], d['codes'], h1=d['h1'], rule=d['rule'], J=d['J'], B=d['B'], L=d['L'], note=f"{d['aim']}: {d['note']}")
with open(R/'langs/families.csv', 'w', newline='') as f: w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r['family'] for r in rows))
