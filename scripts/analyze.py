"""Which score best ranks languages by how soon copiers take over? python3 scripts/analyze.py --scores S.jsonl --runs R.jsonl [--families ...]
Concordance C: over all pairs of runs from two different languages where it is known which took over first, how often does the score call it?
0.5 = coin toss, 1 = perfect; a tied score counts half. Runs with no takeover are treated as 'later than the last epoch'.
Intervals resample languages, not runs. The main ones are 97.5%, because two scores each get a chance to beat H1, and draw languages that share their ops and header together."""
import argparse, json, math, random
from collections import defaultdict
def load(*paths): return [json.loads(l) for p in paths for l in open(p)]
def when(run, mark='takeover_epoch'):
    """Takeover epoch, or -1. One in the last 256 epochs was never seen to last (takeover_held 0), so it is not counted. mark: another outcome instead."""
    return run[mark] if mark != 'takeover_epoch' or run.get('takeover_held', 1) else -1
def scored(r):
    """False if this run found no copier. The marker is exactly -1; a sure thing can come out as -0.01. fewest_ops can be known even so, from another run."""
    return r['bits'] > -.9
def merge(rows, h1=()):
    """One row per language from several scoring seeds: chances are averaged (so bits comes from the mean chance).
    fewest_ops does not depend on op density, so it is the smallest found in any language with the same ops and header (same cores_file), h1 rows included."""
    few = defaultdict(lambda: 99)
    for r in [*rows, *h1]:
        if r['fewest_ops'] > 0: few[r.get('cores_file', r['lang'])] = min(few[r.get('cores_file', r['lang'])], r['fewest_ops'])
    by = defaultdict(list)
    for r in rows: by[r['lang']].append(r)
    out = {}
    for l, v in by.items():
        x = dict(v[0]); p = [min(1, 2**-r['bits']) if scored(r) else 0 for r in v]; m = sum(p)/len(p)
        x['bits'] = -math.log2(m) if m else 99; x['fewest_ops'] = few[x.get('cores_file', l)]      # 99: no copier known
        for k in ('part8', 'part16', 'part32', 'clear1', 'clear2', 'change1', 'moved8', 'litter', 'settle', 'robust', 'half'):
            if k in x: x[k] = sum(r[k] for r in v)/len(v)
        out[l] = x
    return out
def pair_table(times, last):
    """times: language -> takeover epochs (-1 = none). For each ordered pair, how many run pairs a won (took over first)."""
    L = sorted(times); W = {}
    for a in L:
        for b in L:
            if a != b: W[a, b] = sum((0 <= s) and (t < 0 or s < t) for s in times[a] for t in times[b])
    return L, W
def concordance(score, L, W, weight=None):
    """score: language -> predicted lateness (higher = later)."""
    good = tot = 0.
    for i, a in enumerate(L):
        for b in L[:i]:
            w = (weight[a]*weight[b]) if weight else 1
            if not w: continue
            d = score[b]-score[a]; x, y = W[a, b], W[b, a]
            good += w*((x if d > 0 else y) if d else (x+y)/2); tot += w*(x+y)
    return good/tot if tot else float('nan')
def boot(scores, L, W, n=2000, seed=1, group=None, level=.95):
    """Concordance of every score, and of its lead over the first one, with intervals from the same resamples.
    group: language -> label; languages with the same label are then drawn together (for languages that share their ops and header)."""
    rng = random.Random(seed); names = list(scores); draws = []; G = defaultdict(list)
    for l in L: G[group[l] if group else l].append(l)
    G = list(G.values())
    for _ in range(n):
        w = defaultdict(int)
        for g in rng.choices(G, k=len(G)):
            for l in g: w[l] += 1
        draws.append([concordance(scores[k], L, W, w) for k in names])
    t = (1-level)/2; q = lambda v: (sorted(v)[int(t*n)], sorted(v)[min(n-1, int((1-t)*n))]); out = {}
    for i, k in enumerate(names):
        c = concordance(scores[k], L, W); c0 = concordance(scores[names[0]], L, W)
        out[k] = (c, *q([d[i] for d in draws]), c-c0, *q([d[i]-d[0] for d in draws]))
    return out
def rarity(p): return -math.log2(p) if p > 0 else 99.
def waiting(x):
    """H3: improbability of a copier, plus that of it founding a family, less the help from new programs being made by copying (moved8: share of programs that
    receive >= 8 bytes from their partner) on top of mutation (0.0154 new programs per program and epoch)."""
    return x['bits']+rarity(max(x['settle'], 1e-3))+rarity(.0154+x['moved8']) if x['bits'] < 99 else 99.
# higher = later. H1 comes first: every lead is measured against it. H3 was picked on the training families by scripts/pick_h3.py
SCORES = {'H1 fewest ops': lambda x: x['fewest_ops'], 'H2 bits': lambda x: x['bits'], 'H3 waiting time': waiting}
def only(W, keep):
    """Just the language pairs for which keep(a, b) is true."""
    return {k: (v if keep(*k) else 0) for k, v in W.items()}
def show(title, V, L, W, group, level=.95, n=1000):
    if not any(W.values()): return print(title+': no pairs')
    print(f'{title}: {len(L)} languages, {sum(W.values())} decided pairs of runs, {level:.1%} intervals')
    for k, v in boot(V, L, W, n=n, group=group, level=level).items(): print(f'  {k:16} C {v[0]:.3f} ({v[1]:.3f} to {v[2]:.3f})   lead over H1 {v[3]:+.3f} ({v[4]:+.3f} to {v[5]:+.3f})')
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--scores', required=True); a.add_argument('--h1', nargs='*', default=[], help='logs of score.py --shorten'); a.add_argument('--runs', required=True); a.add_argument('--families', nargs='*'); a = a.parse_args()
    S = merge(load(a.scores), load(*a.h1)); runs = load(a.runs); assert len({(r['engine'], r['epochs'], r['log2n']) for r in runs}) == 1, 'mixed runs'
    runs = [(r['lang'].split('/')[-1], r) for r in runs]; runs = [(l, r) for l, r in runs if not a.families or S[l]['family'] in a.families]
    def times(mark='takeover_epoch', keep=lambda l: True):
        t = defaultdict(list)
        for l, r in runs:
            if keep(l): t[l].append(when(r, mark))
        return t
    T = times(); V = {k: {l: f(S[l]) for l in T} for k, f in SCORES.items()}; twin = {l: S[l]['cores_file'] for l in T}; fam = {l: S[l]['family'] for l in T}; L, W = pair_table(T, None)
    print(len(L), 'languages in', len(set(twin.values())), 'groups with the same ops and header,', len(runs), 'runs,', sum(t > 0 for v in T.values() for t in v), 'takeovers')
    show('MAIN', V, L, W, twin, .975, 4000); show('main, 95%', V, L, W, twin, n=4000); show('main, languages drawn one by one', V, L, W, None)
    print('SECONDARY'); known = lambda l: S[l]['bits'] < 99; short = lambda l: S[l]['fewest_ops']
    show('only languages with a known copier', V, *pair_table(times(keep=known), None), twin)
    show('pairs with equally short copiers (H1 can only tie)', V, L, only(W, lambda a, b: short(a) == short(b) < 99), twin)
    show('pairs whose shortest copiers differ (H1 always makes a call)', V, L, only(W, lambda a, b: short(a) != short(b)), twin)
    show('pairs within 1 bit of each other (does length still say something?)', V, L, only(W, lambda a, b: known(a) and known(b) and abs(S[a]['bits']-S[b]['bits']) < 1), twin)
    show('only pairs from different families', V, L, only(W, lambda a, b: fam[a] != fam[b]), twin)
    for f in sorted(set(fam.values())): show(f'inside {f}', V, *pair_table(times(keep=lambda l: fam[l] == f), None), twin)
    for m, n in (('ignited_epoch', '25% of programs copy themselves'), ('appeared_epoch', '5% of programs copy themselves')): show(f'other outcome: {n}', V, *pair_table(times(m), None), twin)
    show('H3 against H2 (read "H1" as H2)', {k: V[k] for k in list(V)[1:]}, L, W, twin, n=4000)
