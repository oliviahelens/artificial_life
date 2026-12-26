"""Choose the stepping-stone measure (H3) on training families only. python3 scripts/pick_h3.py --scores S.jsonl --h1 H.jsonl --runs R.jsonl
Every candidate is computed from random programs alone, without a soup. The one with the best concordance on all training languages is picked; the script
refuses held-out families. How well such a pick carries over is estimated by leaving out one family at a time: pick on the others, then test on pairs with it."""
import argparse, math, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import load, merge, pair_table, concordance, boot
R = Path(__file__).resolve().parent.parent
lg = lambda p: -math.log2(p) if p > 0 else 99.
def candidates():
    """name -> function(language row) giving predicted lateness; higher = later."""
    C = {f'rarity of {n}': (lambda x, k=k: lg(x[k])) for k, n in dict(part8='>= 8 bytes copied', part16='>= 16 bytes copied', part32='>= 32 bytes copied', clear1='a child', clear2='a grandchild', moved8='moving >= 8 bytes').items()}
    known = lambda x: x['bits'] < 99
    # the longest single step, if each kind of partial copier spreads far enough to be the starting point for the next
    C['largest step to a copier'] = lambda x: max(lg(x['clear1']), lg(x['clear2'])-lg(x['clear1']), x['bits']-lg(x['clear2'])) if known(x) else 99.
    C['largest step after a child'] = lambda x: max(lg(x['clear2'])-lg(x['clear1']), x['bits']-lg(x['clear2'])) if known(x) else 99.
    # copiers and partial copiers both count: a weighted mean of their rarities
    for w in (.25, .5, .75):
        for k, n in (('clear1', 'child'), ('clear2', 'grandchild'), ('part32', '32 bytes')): C[f'{w} copier + {1-w} {n}'] = lambda x, w=w, k=k: w*x['bits']+(1-w)*lg(x[k])
    # blind search, but new programs come from copying between programs as well as from mutation (0.0154 per program and epoch), and a copier must also get established
    for c in (0, .01, .1, 1): C[f'waiting time, {c} x moved bytes'] = lambda x, c=c: x['bits']+lg(max(x['settle'], 1e-3))+lg(.0154+c*x['moved8']) if known(x) else 99.
    C['copier + chance to get established'] = lambda x: x['bits']+lg(max(x['settle'], 1e-3)) if known(x) else 99.
    return C
def sub(L, W, fam, f):
    """Only pairs with exactly one language, or both, in family f."""
    return {k: (v if f in (fam[k[0]], fam[k[1]]) else 0) for k, v in W.items()}
def drop(L, fam, f): return [l for l in L if fam[l] != f]
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--scores', required=True); a.add_argument('--h1'); a.add_argument('--runs', required=True); a = a.parse_args()
    held = {x for l in open(R/'langs/heldout.txt') if not l.startswith('#') for x in l.split()}
    S = merge(load(a.scores), load(a.h1) if a.h1 else ()); times = defaultdict(list); runs = load(a.runs); assert len({(r['engine'], r['epochs'], r['log2n']) for r in runs}) == 1, 'mixed runs'
    for r in runs: times[r['lang'].split('/')[-1]].append(r['takeover_epoch'])
    fam = {l: S[l]['family'] for l in times}; assert not held & set(fam.values()), 'held-out runs in the training log'
    L, W = pair_table(times, None); C = candidates(); V = {n: {l: f(S[l]) for l in L} for n, f in C.items()}
    base = {'H1 fewest ops': {l: S[l]['fewest_ops'] for l in L}, 'H2 bits': {l: S[l]['bits'] for l in L}}
    print(len(L), 'languages,', len(runs), 'runs,', sum(r['takeover_epoch'] > 0 for r in runs), 'takeovers')
    for n, v in sorted({**base, **V}.items(), key=lambda q: -concordance(q[1], L, W)): print(f'  {concordance(v, L, W):.3f}  {n}')
    best = max(V, key=lambda n: concordance(V[n], L, W)); print('pick:', best); num = defaultdict(float); den = 0
    for f in sorted(set(fam.values())):
        T = drop(L, fam, f); n = max(V, key=lambda n: concordance(V[n], T, W)); w = sub(L, W, fam, f); size = sum(w.values()); den += size
        row = {'H1': concordance(base['H1 fewest ops'], L, w), 'H2': concordance(base['H2 bits'], L, w), 'H3': concordance(V[n], L, w)}
        for k, v in row.items(): num[k] += v*size
        print(f'  without {f:11} picks "{n}"; on pairs with {f}:', *(f'{k} {v:.3f}' for k, v in row.items()))
    print('left-out families together:', *(f'{k} {v/den:.3f}' for k, v in num.items()))
    for k, v in boot({**base, 'H3 '+best: V[best]}, L, W).items(): print(f'{k:40} C {v[0]:.3f} ({v[1]:.3f}-{v[2]:.3f})   lead over H1 {v[3]:+.3f} ({v[4]:+.3f} to {v[5]:+.3f})')
