"""Do rankings found in small soups hold in soups 8 times larger? python3 scripts/scale.py --scores S.jsonl --h1 runs/h1.jsonl --small runs/heldout.jsonl --large runs/large.jsonl
Languages and seeds: those in the large log. A language's lateness is the mean over seeds of log2(takeover epoch); a soup with none counts as twice the last epoch.
Descriptive only: prints both latenesses, Spearman's rank correlation between them, and the concordance of each score at each size.
python3 scripts/scale.py --scores S.jsonl --h1 runs/h1.jsonl --pick   prints the 20 languages: held-out, H2 from 14 to 40 bits, evenly spaced in H2 rank."""
import argparse
from analyze import *
def lateness(runs):
    """language -> mean log2 epoch"""
    t = defaultdict(list)
    for r in runs: t[r['lang'].split('/')[-1]].append(math.log2(when(r) if when(r) > 0 else 2*r['epochs']))
    return {l: sum(v)/len(v) for l, v in t.items()}
def ranks(v):
    """language -> rank; ties share their mean rank"""
    s = sorted(v.values()); return {l: s.index(x)+(s.count(x)-1)/2 for l, x in v.items()}
def spearman(a, b):
    a, b = ranks(a), ranks(b); n = len(a); m = (n-1)/2; cov = sum((a[l]-m)*(b[l]-m) for l in a); return cov/math.sqrt(sum((x-m)**2 for x in a.values())*sum((x-m)**2 for x in b.values()))
def pick(S, held, n=20):
    H = sorted((l for l in S if S[l]['family'] in held and 14 <= S[l]['bits'] <= 40), key=lambda l: (S[l]['bits'], l)); return [H[int((i+.5)*len(H)/n)] for i in range(n)]
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--scores', required=True); a.add_argument('--h1', nargs='*', default=[]); a.add_argument('--small'); a.add_argument('--large'); a.add_argument('--pick', action='store_true'); a = a.parse_args(); S = merge(load(a.scores), load(*a.h1))
    if a.pick: print(*pick(S, {x for l in open(Path(__file__).resolve().parent.parent/'langs/heldout.txt') if not l.startswith('#') for x in l.split()})); raise SystemExit
    big = load(a.large); keys = {(r['lang'], r['seed']) for r in big}; small = [r for r in load(a.small) if (r['lang'], r['seed']) in keys]; assert len(small) == len(keys) == len(big), 'the two sizes must have the same languages and seeds'
    A, B = lateness(small), lateness(big); print('language, H1, H2, H3, lateness (log2 epoch) small and large')
    for l in sorted(A, key=lambda l: S[l]['bits']): print(f"  {l:20} {S[l]['fewest_ops']:2} {S[l]['bits']:5.1f} {waiting(S[l]):5.1f}   {A[l]:5.1f} {B[l]:5.1f}")
    print(f'rank correlation between sizes: {spearman(A, B):.2f} ({len(A)} languages, {len(big)//len(A)} soups each)')
    for n, R in (('small', small), ('large', big)):
        t = defaultdict(list)
        for r in R: t[r['lang'].split('/')[-1]].append(seen(r))
        L, W = pair_table(t); print(f'{n}: '+', '.join(f'{k} C {concordance({l: f(S[l]) for l in L}, L, W):.3f}' for k, f in SCORES.items()))
