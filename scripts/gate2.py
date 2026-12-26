"""Phase 2 gate: on how many language pairs do H1 (fewest ops) and H2 (bits) disagree? python3 scripts/gate2.py runs/phase2_scores.jsonl [runs/phase2_h1.jsonl]
A pair counts only if one language has the shorter copier but the other has the likelier one, by more than 1 bit and more than 2 standard errors."""
import csv, math, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import load, merge
def error(rows):
    """Standard error of the merged bits: the larger of what the runs claim and what the spread between seeds shows."""
    p = [2**-r['bits'] for r in rows]; m = sum(p); claimed = math.sqrt(sum((q*r['rel_se'])**2 for q, r in zip(p, rows)))/m
    mean = m/len(p); spread = math.sqrt(sum((q-mean)**2 for q in p)/(len(p)-1)/len(p))/mean if len(p) > 1 else 0
    return 1.4427*max(claimed, spread)
def disagree(S, err, gap=1.):
    """(a, b): a has the shorter copier, b the likelier one."""
    return [(a, b) for a in S for b in S if S[a]['fewest_ops'] < S[b]['fewest_ops'] and S[a]['bits']-S[b]['bits'] > max(gap, 2*math.hypot(err[a], err[b]))]
if __name__ == '__main__':
    R = Path(__file__).resolve().parent.parent; rows = load(sys.argv[1]); h1 = load(sys.argv[2]) if len(sys.argv) > 2 else (); by = defaultdict(list)
    for r in rows: by[r['lang']].append(r)
    A = merge(rows, h1); none = sorted(l for l in A if A[l]['bits'] >= 99); S = {l: x for l, x in A.items() if l not in none}; err = {l: error([r for r in by[l] if r['fewest_ops'] > 0]) for l in S}
    print(len(A), 'languages scored;', 'no known copier:', len(none), *none); D = disagree(S, err); fam = lambda l: S[l]['family']
    held = {x for l in open(R/'langs/heldout.txt') if not l.startswith('#') for x in l.split()}
    print('pairs with both scores:', len(S)*(len(S)-1)//2, '| H1 and H2 disagree:', len(D), '| inside one family:', sum(fam(a) == fam(b) for a, b in D),
          '| both held out:', sum(fam(a) in held and fam(b) in held for a, b in D), '| both training:', sum(fam(a) not in held and fam(b) not in held for a, b in D), '| languages involved:', len({x for d in D for x in d}))
    print('same length, bits differ by > 3:', sum(S[a]['fewest_ops'] == S[b]['fewest_ops'] and S[a]['bits']-S[b]['bits'] > max(3, 2*math.hypot(err[a], err[b])) for a in S for b in S))
    print('fewest ops:', sorted(Counter(x['fewest_ops'] for x in S.values()).items())); print('bits, in steps of 4:', sorted(Counter(int(x['bits']//4*4) for x in S.values()).items()))
    print('standard error above 1 bit:', *(f"{l} {S[l]['bits']:.1f}+-{err[l]:.1f}" for l in sorted(S, key=lambda l: -err[l]) if err[l] > 1))
    for f in sorted({fam(l) for l in S}):
        b = sorted(S[l]['bits'] for l in S if fam(l) == f); print(f"{f:12} {len(b):3} languages, bits {b[0]:.1f} to {b[-1]:.1f}, median {b[len(b)//2]:.1f}", '(held out)' if f in held else '')
