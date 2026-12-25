"""Do language rankings survive changes to the copy test? python3 scripts/phase1_grid.py [runs/phase1_grid.jsonl]
A language's score is its mean log2 ignition epoch over seeds, with 'not by 16,000' counted as 16,000. Rankings are compared with Kendall's tau-b."""
import json, math, sys
from collections import defaultdict
R = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else 'runs/phase1_grid.jsonl')]
V = ['standard', 'bytes12', 'bytes24', 'bytes32', 'bytes45', 'tries4', 'need3', 'need8', 'old']; LV = R[0]['levels']
langs = sorted({r['lang'] for r in R}); by = defaultdict(list)
for r in R: by[r['lang']].append(r)
t = lambda e, E: math.log2(max(e, 8)) if e >= 0 else math.log2(E)
def score(v, l): return {g: sum(t(r[v][l], r['epochs']) for r in by[g])/len(by[g]) for g in langs}
def tau(a, b):
    c = d = ta = tb = 0
    for i, x in enumerate(langs):
        for y in langs[:i]:
            p, q = a[x]-a[y], b[x]-b[y]
            if p*q > 0: c += 1
            elif p*q < 0: d += 1
            elif p == 0 and q != 0: ta += 1
            elif q == 0 and p != 0: tb += 1
    return (c-d)/math.sqrt((c+d+ta)*(c+d+tb)), d
base = score('standard', 3)
print(len(R), 'runs. Runs ignited (of', len(by[langs[0]]), 'seeds) and mean log2 epoch, standard test at 25%:')
for g in sorted(langs, key=base.get): print(f"  {g:13} {sum(r['standard'][3] >= 0 for r in by[g]):2}  {base[g]:5.2f}")
print("\nAgreement with that ranking: Kendall tau (pairs of languages that swap)\n" + ' '*10 + ''.join(f'{x:>12}%' for x in LV))
for v in V: print(f'{v:10}' + ''.join('{:>9.2f} ({})'.format(*tau(base, score(v, l))) for l in range(5)))
print('\nRuns counted as ignited, of', len(R)); 
for v in V: print(f'{v:10}' + ''.join(f'{sum(r[v][l] >= 0 for r in R):>9}' for l in range(5)))
print('\nAny copiers (2%) in no_copy:', sum(r[v][0] >= 0 for r in by['no_copy'] for v in V))
