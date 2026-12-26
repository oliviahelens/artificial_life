"""Which score best ranks languages by how soon copiers take over? python3 scripts/analyze.py --scores S.jsonl --runs R.jsonl [--families ...]
Concordance C: over all pairs of runs from two different languages where it is known which took over first, how often does the score call it?
0.5 = coin toss, 1 = perfect; a tied score counts half. Runs with no takeover are treated as 'later than the last epoch'.
Intervals resample languages, not runs. The main ones are 97.5%, because two scores each get a chance to beat H1, and draw languages that share their ops and header together."""
import argparse, csv, json, math, random, subprocess
from collections import defaultdict
from pathlib import Path
def load(*paths): return [json.loads(l) for p in paths for l in open(p)]
def when(run, mark='takeover_epoch'):
    """Takeover epoch, or -1. One in the last 256 epochs was never seen to last (takeover_held 0), so it is not counted. mark: another outcome instead."""
    return run[mark] if mark != 'takeover_epoch' or run.get('takeover_held', 1) else -1
def scored(r):
    """False if this run found no copier. The marker is exactly -1; a sure thing can come out as -0.01. fewest_ops can be known even so, from another run."""
    return r['bits'] > -.9
def merge(rows, h1=()):
    """One row per language from several scoring seeds: chances are averaged (so bits comes from the mean chance).
    fewest_ops is the smallest found for that very language; h1 rows (scripts/h1.py) already hold what works among the copiers of languages with the same ops."""
    few = defaultdict(lambda: 99)
    for r in [*rows, *h1]:
        if r['fewest_ops'] > 0: few[r['lang']] = min(few[r['lang']], r['fewest_ops'])
    by = defaultdict(list)
    for r in rows: by[r['lang']].append(r)
    out = {}
    for l, v in by.items():
        x = dict(v[0]); p = [min(1, 2**-r['bits']) if scored(r) else 0 for r in v]; m = sum(p)/len(p)
        x['bits'] = -math.log2(m) if m else 99; x['fewest_ops'] = few[l]      # 99: no copier known
        for k in ('part8', 'part16', 'part32', 'clear1', 'clear2', 'change1', 'moved8'):
            if k in x: x[k] = sum(r[k] for r in v)/len(v)
        for k in ('litter', 'settle', 'robust', 'half'):      # -1: that run met no copier, so it could not measure this
            if k in x: q = [r[k] for r in v if r[k] >= 0]; x[k] = sum(q)/len(q) if q else -1
        out[l] = x
    return out
def seen(run, mark='takeover_epoch'):
    """(epoch of the event or inf, last epoch up to which we know it had not happened). Soups stop some time after a takeover, so for the other outcomes a soup that
    stopped early says nothing about later epochs."""
    t = when(run, mark); return (t, t) if t > 0 else (math.inf, run['epochs'] if mark == 'takeover_epoch' else run['last_epoch'])
def pair_table(times, last=None):
    """times: language -> its runs, each an epoch (-1 = never seen) or a pair from seen(). For each ordered pair of languages, how many run pairs a won (known to be first).
    Two soups with the event at the same check, or neither with it, decide nothing."""
    T = {l: [t if isinstance(t, tuple) else (t, t) if t >= 0 else (math.inf, math.inf) for t in v] for l, v in times.items()}; L = sorted(T); W = {}
    for a in L:
        for b in L:
            if a != b: W[a, b] = sum(s < t and s <= max(t if t < math.inf else 0, c) for s, _ in T[a] for t, c in T[b])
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
def naive(x):
    """Length and how common the ops are, nothing else: ops in the shortest copier x log2(256 / mean number of byte codes per op)."""
    return x['fewest_ops']*math.log2(256*x['op_kinds']/x['op_bytes']) if x['fewest_ops'] < 99 else 999.
# higher = later. H1 comes first: every lead is measured against it. H3 was picked on the training families by scripts/pick_h3.py
SCORES = {'H1 fewest ops': lambda x: x['fewest_ops'], 'H2 bits': lambda x: x['bits'], 'H3 waiting time': waiting}
SPREAD = .0743      # the most programs that receive >= 8 bytes from their partner in one meeting, in any training language (copy_block16_4: .0742)
def only(W, keep):
    """Just the language pairs for which keep(a, b) is true."""
    return {k: (v if keep(*k) else 0) for k, v in W.items()}
def show(title, V, L, W, group, level=.95, n=1000):
    if not any(W.values()): return print(title+': no pairs')
    used = {l for k, v in W.items() if v for l in k}; g = len({group[l] for l in used} if group else used)
    print(f'{title}: {len(used)} languages in {g} groups, {sum(W.values())} decided pairs of soups, '+(f'{level:.1%} intervals' if g > 1 else 'no interval: only one group')); base = next(iter(V)).split()[0]
    for k, v in boot(V, L, W, n=n if g > 1 else 1, group=group, level=level).items():
        i = (lambda q: f' ({q[0]:+.3f} to {q[1]:+.3f})') if g > 1 else (lambda q: ''); print(f'  {k:18} C {v[0]:.3f}{i(v[1:3])}   lead over {base} {v[3]:+.3f}{i(v[4:6])}')
FULL = dict(engine='939bce3d93f9', epochs=16000, log2n=14)
LOCKED = ['scripts/analyze.py', 'runs/phase2_scores.jsonl', 'runs/h1.jsonl', 'langs', 'engine/spark.c', 'docs/prereg.md', 'docs/predictions.csv']
def complete(runs, names):
    """The held-out sweep must be whole before anyone looks: every language, seeds 1-10, standard settings, no extras."""
    assert all(r[k] == v for r in runs for k, v in FULL.items()), 'wrong engine or settings'; got = sorted((r['lang'].split('/')[-1], r['seed']) for r in runs)
    assert got == sorted((l, s) for l in names for s in range(1, 11)), f'{len(set(got))} of {10*len(names)} soups'
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--scores', required=True); a.add_argument('--h1', nargs='*', default=[], help='from scripts/h1.py'); a.add_argument('--runs', required=True); a.add_argument('--families', nargs='*')
    a.add_argument('--final', action='store_true', help='the held-out analysis: refuses unless the sweep is whole and nothing changed since the prereg tag'); a = a.parse_args()
    S = merge(load(a.scores), load(*a.h1)); runs = load(a.runs); assert len({(r['engine'], r['epochs'], r['log2n']) for r in runs}) == 1, 'mixed runs'; R = Path(__file__).resolve().parent.parent
    for r in csv.DictReader(open(R/'langs/families.csv')):
        if r['name'] in S: S[r['name']]['op_kinds'] = len(r['ops'].split())
    held = {x for l in open(R/'langs/heldout.txt') if not l.startswith('#') for x in l.split()}
    if a.final:
        complete(runs, [l for l in S if S[l]['family'] in held]); assert subprocess.run(['git', 'diff', '--quiet', 'prereg', '--', *LOCKED], cwd=R).returncode == 0, 'something locked has changed since the prereg tag'
    runs = [(r['lang'].split('/')[-1], r) for r in runs]; runs = [(l, r) for l, r in runs if not a.families or S[l]['family'] in a.families]
    assert a.final or not any(S[l]['family'] in held for l, _ in runs), 'held-out runs: use --final'
    def times(mark='takeover_epoch', keep=lambda l: True, count=lambda r: True):
        t = defaultdict(list)
        for l, r in runs:
            if keep(l): t[l].append(seen(r, mark) if count(r) else (math.inf, r['last_epoch']))
        return t
    T = times(); V = {k: {l: f(S[l]) for l in T} for k, f in SCORES.items()}; twin = {l: S[l]['cores_file'] for l in T}; fam = {l: S[l]['family'] for l in T}; L, W = pair_table(T)
    print(len(L), 'languages,', len(runs), 'soups,', sum(t < math.inf for v in T.values() for t, _ in v), 'takeovers')
    show('MAIN', V, L, W, twin, .975, 4000); show('main, 95%', V, L, W, twin, n=4000); show('main, languages drawn one by one', V, L, W, None)
    known = lambda l: S[l]['bits'] < 99; short = lambda l: S[l]['fewest_ops']
    print('\nDOES IT HOLD UP?')
    show('A. pairs whose shortest copiers differ (length always makes a call)', V, L, only(W, lambda a, b: short(a) != short(b)), twin)
    show(f'B. without languages where fragments spread more than in any training language (moved8 > {SPREAD})', V, *pair_table(times(keep=lambda l: S[l]['moved8'] <= SPREAD)), twin)
    show('C. a takeover counts only if at least 5% of programs copied themselves at some check', V, *pair_table(times(count=lambda r: r['takeover_epoch'] < 0 or r['appeared_epoch'] > 0)), twin)
    print('\nSECONDARY')
    show('1. only languages with a known copier', V, *pair_table(times(keep=known)), twin)
    show('2. pairs with equally short copiers (length can only tie)', V, L, only(W, lambda a, b: short(a) == short(b) < 99), twin)
    show('3. pairs within 1 bit of each other (does length still say something?)', V, L, only(W, lambda a, b: known(a) and known(b) and abs(S[a]['bits']-S[b]['bits']) < 1), twin)
    show('4. pairs from different families', V, L, only(W, lambda a, b: fam[a] != fam[b]), twin)
    for f in sorted(set(fam.values())): show(f'5. inside {f}', V, *pair_table(times(keep=lambda l: fam[l] == f)), twin)
    for m, n in (('ignited_epoch', '25% of programs copy themselves'), ('appeared_epoch', '5% of programs copy themselves')): show(f'6. other outcome: {n}', V, *pair_table(times(m)), twin)
    show('7. H3 against H2', {k: V[k] for k in list(V)[1:]}, L, W, twin, n=4000)
    show('8. H2 against length x rarity of the ops', {'length x rarity': {l: naive(S[l]) for l in L}, 'H2 bits': V['H2 bits'], 'H1 fewest ops': V['H1 fewest ops']}, L, W, twin, n=4000)
