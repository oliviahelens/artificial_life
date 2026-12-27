"""Extra checks asked for by the hostile review of the paper (27 December 2026). Post hoc: none of this was preregistered. python3 scripts/review.py (about 40 s)"""
import re
from analyze import *
R = Path(__file__).resolve().parent.parent; S = merge(load(R/'runs/phase2_scores.jsonl'), load(R/'runs/h1.jsonl')); H1 = {r['lang']: r for r in load(R/'runs/h1.jsonl')}; F = {r['name']: r for r in csv.DictReader(open(R/'langs/families.csv'))}
ENUM = re.findall(r'\w+', re.search(r'enum\s*\{([^}]*)\}', (R/'engine/spark.c').read_text())[1]); INF = math.inf
for l in S: S[l]['op_kinds'] = len(F[l]['ops'].split())
def own(l):
    """Rarity of the shortest known copier's own ops: the sum of log2(256 / byte codes of that op). naive() in analyze.py uses the language's average instead."""
    if S[l]['fewest_ops'] == 99: return 999
    codes = {ENUM.index(o.split(':')[0]): int(o.split(':')[1]) for o in F[l]['ops'].split()}
    ex = next(r['example'] for r in [H1[l], *load(R/'runs/phase2_scores.jsonl')] if r['lang'] == l and r['fewest_ops'] == S[l]['fewest_ops']); return sum(math.log2(256/codes[int(o)]) for o in ex.split())
def soups(log, f=seen):
    T = defaultdict(list)
    for r in load(R/log): T[r['lang'].split('/')[-1]].append(f(r))
    return T
if __name__ == '__main__':
    V = lambda T: {'H1 fewest ops': {l: S[l]['fewest_ops'] for l in T}, 'H2 bits': {l: S[l]['bits'] for l in T}, 'H3 waiting time': {l: waiting(S[l]) for l in T}}
    twin = {l: S[l]['cores_file'] for l in S}; known = lambda l: S[l]['bits'] < 99; aim = {l: F[l]['note'].split(':')[0] for l in S if S[l]['family'] == 'invented'}; O = {l: own(l) for l in S}
    for t, log in (('training', 'runs/train.jsonl'), ('held out', 'runs/heldout.jsonl')):
        T = soups(log); L, W = pair_table(T)
        for n, f in (("the copier's own ops", O.get), ('the average op, as locked', lambda l: naive(S[l]))): show(f'1. {t}, H2 against length x rarity of {n}', {'length x rarity': {l: f(l) for l in L}, 'H2 bits': V(L)['H2 bits']}, L, W, twin, n=2000)
    show('2. without the 16 languages designed to split H1 from H2', V(L), *pair_table({l: v for l, v in T.items() if aim.get(l) != 'H1vsH2'}), twin, .975, 2000)
    for a in ('H1vsH2', 'H3vsH2', 'free'): show(f'2. only the {sum(x == a for x in aim.values())} invented languages labelled {a}', V(L), *pair_table({l: v for l, v in T.items() if aim.get(l) == a}), twin)
    show('3. within 4 bits of each other', V(L), L, only(W, lambda a, b: known(a) and known(b) and abs(S[a]['bits']-S[b]['bits']) < 4), twin)
    show('4. without the skew family', V(L), *pair_table({l: v for l, v in T.items() if S[l]['family'] != 'skew'}), twin)
    show('5. takeovers without copiers counted as if at epoch 8', V(L), *pair_table(soups('runs/heldout.jsonl', lambda r: (8, 8) if when(r) > 0 and r['appeared_epoch'] < 0 else seen(r))), twin)
    show('6. instead of takeover: entropy above 1 (says nothing about copying, but does not use the copy test)', V(L), *pair_table(soups('runs/heldout.jsonl', lambda r: (r['entropy_epoch'],)*2 if r['entropy_epoch'] > 0 else (INF, r['last_epoch']))), twin)
    v = V(L)['H1 fewest ops']; rng = random.Random(1); low = sorted(concordance({l: x-1 if 1 < x < 99 and rng.random() < .5 else x for l, x in v.items()}, L, W) for _ in range(200))
    print(f'7. H1 lowered by 1 in a random half of the languages: C {low[100]:.3f} ({low[5]:.3f} to {low[194]:.3f} in 95% of 200 tries)')
    cur = dict(v); tot = sum(W.values()); goal = concordance(V(L)['H2 bits'], L, W); c = concordance(cur, L, W); part = lambda l, x: sum(W[l, b] if x < cur[b] else W[b, l] if x > cur[b] else (W[l, b]+W[b, l])/2 for b in L if b != l); worst = []
    while c < goal and len(worst) < 60:
        g, l, x = max(((part(l, x)-part(l, cur[l]))/tot, l, x) for l in L for x in range(1, min(cur[l], 14))); worst.append((l, cur[l], x)); cur[l] = x; c += g
    print(f'8. fewest H1 values that must be too high, chosen by hindsight, to erase the lead: {len(worst)}; {sum(a-b >= 4 for _, a, b in worst)} of them by 4 or more'); print('  ', ', '.join(f'{l} {a}->{b}' for l, a, b in worst))
    print('9. density and skew: takeovers of 10, by which ops have more byte codes'); T |= soups('runs/train.jsonl')
    for k in ('dens', 'skew_heads', 'skew_loop', 'skew_copy', 'skew_arith'): print(f'  {k:10}', ', '.join(f"{l.split('_')[-1]} codes: {sum(e < INF for e, _ in T[l])}" for l in sorted((l for l in T if l.startswith(k+'_') and l.split('_')[-1].isdigit()), key=lambda l: int(l.split('_')[-1]))))
    T = soups('runs/heldout.jsonl'); mid = lambda l: 14 <= S[l]['bits'] <= 40; show('10. held out, H2 between 14 and 40 bits (the range the larger soups were picked from)', V(T), *pair_table({l: v for l, v in T.items() if mid(l)}), twin); show('10. held out, H2 below 14 bits', V(T), *pair_table({l: v for l, v in T.items() if S[l]['bits'] < 14}), twin)
    big = load(R/'runs/large.jsonl'); keys = {(r['lang'], r['seed']) for r in big}; sizes = {'131,072': defaultdict(list), '16,384': defaultdict(list)}; late = {k: defaultdict(float) for k in sizes}
    for k, rows in (('131,072', big), ('16,384', [r for r in load(R/'runs/heldout.jsonl') if (r['lang'], r['seed']) in keys])):
        for r in rows: l = r['lang'].split('/')[-1]; sizes[k][l].append(seen(r)); late[k][l] += math.log2(when(r) if when(r) > 0 else 2*r['epochs'])/5
    fall = {l: late['16,384'][l]-late['131,072'][l] for l in late['16,384']}; f = sorted(fall.values())
    for k, other in (('16,384', '131,072'), ('131,072', '16,384')): print(f"11. the 20 languages at {k} programs, seeds 1-5: {sum(e < INF for v in sizes[k].values() for e, _ in v)} of 100 taken over"); show(f'    each score, and the mean lateness seen at {other}', {**V(sizes[k]), 'other size': dict(late[other])}, *pair_table(sizes[k]), twin, n=2000)
    print(f'    times sooner in the larger soups, none counted as 32,000: median {2**((f[9]+f[10])/2):.1f}; '+', '.join(f'{l} {2**x:.1f}' for l, x in sorted(fall.items(), key=lambda t: t[1])))
    from children import drawn      # 12: does the result depend on how H2 is estimated?
    P = {l: -math.log2(k/n) for l, (k, n) in drawn().items() if k >= 10}; T = soups('runs/heldout.jsonl'); plain = lambda T: {**V(T), 'plain count': {l: P.get(l, S[l]['bits']) for l in T}}; U = {l: v for l, v in T.items() if l in P}
    show('12. only held-out languages where plain random drawing gave at least 10 copiers', plain(U), *pair_table(U), twin, n=2000); show('12. all held out, plain count in place of H2 where there is one', plain(T), *pair_table(T), twin, n=2000)
    L, W = pair_table(T); rng = random.Random(1)
    for sd in (1, 2, 3): c = sorted(concordance({l: S[l]['bits']+(rng.gauss(0, sd) if 14 < S[l]['bits'] < 99 else 0) for l in L}, L, W) for _ in range(200)); print(f'12. extra random error of {sd} bits in every H2 above 14 bits: C {c[100]:.3f} ({c[5]:.3f} to {c[194]:.3f} in 95% of 200 tries)')
