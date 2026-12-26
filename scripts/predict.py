"""Turn scores into numbers that can be wrong: how many soups of each language should see a takeover, and when. Needs numpy.
python3 scripts/predict.py --scores S.jsonl --h1 runs/h1.jsonl --runs runs/train.jsonl [--out docs/predictions.csv] [--power]
python3 scripts/predict.py --observed runs/heldout.jsonl      compares docs/predictions.csv with what happened
Model, fitted to the training runs for each score on its own: log2(takeover epoch) = a + b*score + noise between languages + noise between runs; a run past the
last epoch only counts as 'later than that'. Languages with no known copier are predicted never to take over.
First it leaves out one training family at a time, to show how far such predictions miss. --power simulates the held-out test."""
import argparse, csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import *
import numpy as np
R = Path(__file__).resolve().parent.parent; CAP = 75.      # scores beyond this are all 'practically never'
GX, GW = np.polynomial.hermite_e.hermegauss(31); GW = GW/GW.sum()
def tail(z): return .5*np.array([math.erfc(v/2**.5) for v in np.ravel(z)]).reshape(np.shape(z))
def fit(x, t, c):
    """x: score per language; t: languages x runs, log2 epoch or nan; c: log2 of the last epoch. Returns a, b, sd between languages, sd between runs, -log likelihood."""
    x = np.asarray(x, float); none = np.isnan(t).sum(1); n = (~np.isnan(t)).sum(1); s1 = np.nansum(t, 1); s2 = np.nansum(t*t, 1)
    def nll(p):
        sl, sr = math.exp(p[2]), math.exp(p[3]); mu = (p[0]+p[1]*x)[:, None]+sl*GX[None, :]
        ll = none[:, None]*np.log(np.maximum(tail((c-mu)/sr), 1e-300))-(s2[:, None]-2*mu*s1[:, None]+n[:, None]*mu*mu)/(2*sr*sr)-n[:, None]*math.log(sr)
        m = ll.max(1, keepdims=True); return -(m[:, 0]+np.log((np.exp(ll-m)*GW).sum(1))).sum()
    def search(start):      # Nelder-Mead
        P = [start]+[start+d for d in np.diag([3., .2, .5, .5])]; V = [nll(p) for p in P]
        for _ in range(600):
            o = np.argsort(V); P = [P[i] for i in o]; V = [V[i] for i in o]; m = np.mean(P[:-1], 0); r = 2*m-P[-1]; vr = nll(r)
            if V[-1]-V[0] < 1e-6: break
            if vr < V[0]: e = 3*m-2*P[-1]; ve = nll(e); P[-1], V[-1] = (e, ve) if ve < vr else (r, vr)
            elif vr < V[-2]: P[-1], V[-1] = r, vr
            else:
                k = (m+P[-1])/2; vk = nll(k)
                if vk < V[-1]: P[-1], V[-1] = k, vk
                else: P = [P[0]]+[(P[0]+p)/2 for p in P[1:]]; V = [V[0]]+[nll(p) for p in P[1:]]
        i = int(np.argmin(V)); return P[i], V[i]
    p, v = min((search(np.array([a, b, .8, .8])) for a, b in ((6., .3), (0., .6), (12., 0.))), key=lambda q: q[1])
    while True:      # start again from the best point until nothing is gained
        q, w = search(p)
        if w > v-1e-3: return p[0], p[1], math.exp(p[2]), math.exp(p[3]), v
        p, v = q, w
def chance(M, x, c):
    """Chance that one soup of a language with score x sees a takeover by the last epoch."""
    a, b, sl, sr, _ = M; return 1-tail((c-a-b*np.asarray(x, float))/math.hypot(sl, sr))
def draw(M, x, none, runs, c, rng):
    """One simulated outcome: log2 epochs, nan = not by the last epoch."""
    a, b, sl, sr, _ = M; t = (a+b*np.asarray(x, float)+sl*rng.standard_normal(len(x)))[:, None]+sr*rng.standard_normal((len(x), runs)); return np.where((t > c)|np.asarray(none)[:, None], np.nan, t)
def power(M, X, none, groups, c, runs=10, sims=200, draws=400, seed=5):
    """Share of simulated held-out sweeps in which the 97.5% interval for each score's lead over the first one excludes 0. X: score name -> values; M: the assumed truth."""
    rng = np.random.default_rng(seed); names = list(X); n = len(none); G = [[i for i in range(n) if groups[i] == g] for g in sorted(set(groups))]; up = defaultdict(int); down = defaultdict(int); C = []; count = []
    Y = {k: np.where(none, 999., X[k]) for k in names}; truth, m = M
    D = {k: (lambda d: (d > 0)+.5*(d == 0))(Y[k][None, :]-Y[k][:, None]) for k in names}
    for _ in range(sims):
        t = draw(m, X[truth], none, runs, c, rng); count.append(int((~np.isnan(t)).sum())); a = np.where(np.isnan(t), np.inf, np.round(t, 1)); W = (a[:, None, :, None] < a[None, :, None, :]).sum((2, 3)).astype(float); np.fill_diagonal(W, 0)
        w = np.zeros((draws, n))
        for r in range(draws):
            for g in rng.integers(len(G), size=len(G)): w[r, G[g]] += 1
        den = ((w@W)*w).sum(1); c_ = {k: ((w@(W*D[k]))*w).sum(1)/den for k in names}; C.append([(W*D[k]).sum()/W.sum() for k in names])
        for k in names[1:]: lo, hi = np.quantile(c_[k]-c_[names[0]], [.0125, .9875]); up[k] += lo > 0; down[k] += hi < 0
    return {k: (up[k]/sims, down[k]/sims) for k in names[1:]}, dict(zip(names, np.mean(C, 0).round(3))), (int(np.mean(count)), int(np.quantile(count, .025)), int(np.quantile(count, .975)))
def compare(table, runs):
    """Rows (family, soups, seen, then expected takeovers for each score) and one for all; table: rows of docs/predictions.csv."""
    hit = defaultdict(int); n = defaultdict(int)
    for r in runs: l = r['lang'].split('/')[-1]; n[l] += 1; hit[l] += when(r) > 0
    ks = [k for k in table[0] if k.startswith('chance_')]; F = sorted({r['family'] for r in table}); out = []
    for f in [*F, 'all']: T = [r for r in table if f in (r['family'], 'all')]; out.append((f, sum(n[r['language']] for r in T), sum(hit[r['language']] for r in T), *(sum(float(r[k])*n[r['language']] for r in T) for k in ks)))
    return ks, out
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--observed'); a.add_argument('--scores'); a.add_argument('--h1', nargs='*', default=[]); a.add_argument('--runs'); a.add_argument('--out'); a.add_argument('--power', action='store_true'); a = a.parse_args()
    if a.observed:
        ks, out = compare(list(csv.DictReader(open(R/'docs/predictions.csv'))), load(a.observed)); print('family, soups, takeovers seen |', *(k[7:] for k in ks))
        for f, n, h, *e in out: print(f'  {f:11} {n:4} {h:4} |', *(f'{x:.0f}' for x in e))
        raise SystemExit
    held = {x for l in open(R/'langs/heldout.txt') if not l.startswith('#') for x in l.split()}
    S = merge(load(a.scores), load(*a.h1)); runs = load(a.runs); assert len({(r['engine'], r['epochs'], r['log2n']) for r in runs}) == 1, 'mixed runs'; c = math.log2(runs[0]['epochs']); T = defaultdict(list)
    for r in runs: T[r['lang'].split('/')[-1]].append(when(r))
    assert not held & {S[l]['family'] for l in T}, 'held-out runs in the training log'; f = {k.split()[0]: (lambda x, g=g: min(g(x), CAP)) for k, g in SCORES.items()}
    known = lambda l: S[l]['bits'] < 99; tr = sorted(l for l in T if known(l)); t = np.array([[math.log2(v) if v > 0 else np.nan for v in T[l]] for l in tr]); X = {k: np.array([g(S[l]) for l in tr]) for k, g in f.items()}
    M = {k: fit(X[k], t, c) for k in f}
    for k, v in M.items(): print(f'{k}: a {v[0]:.2f}, b {v[1]:.3f}, sd between languages {v[2]:.2f}, between runs {v[3]:.2f} (doublings), log likelihood {-v[4]:.1f}')
    print('left-out families: takeovers seen, and predicted from the other families'); fam = np.array([S[l]['family'] for l in tr])
    for q in sorted(set(fam)):
        i = fam == q; print(f'  {q:11} {int((~np.isnan(t[i])).sum()):3} of {t[i].size:3} |', *(f'{k} {chance(fit(X[k][~i], t[~i], c), X[k][i], c).sum()*t.shape[1]:.0f}' for k in f))
    ho = sorted((l for l in S if S[l]['family'] in held), key=lambda l: (S[l]['family'], l)); none = np.array([not known(l) for l in ho]); Z = {k: np.array([g(S[l]) for l in ho]) for k, g in f.items()}; P = {k: np.where(none, 0, chance(M[k], Z[k], c)) for k in f}
    print('held-out families: predicted takeovers in 10 soups per language'); hf = np.array([S[l]['family'] for l in ho])
    for q in [*sorted(set(hf)), None]: i = hf == q if q else hf == hf; print(f'  {q or "all":11} of {10*i.sum():4} |', *(f'{k} {10*P[k][i].sum():.0f}' for k in f))
    if a.out:
        with open(a.out, 'w', newline='') as g:
            w = csv.writer(g); w.writerow(['language', 'family', 'group', *f, *(f'chance_{k}' for k in f)])
            for i, l in enumerate(ho): w.writerow([l, hf[i], S[l]['cores_file'], *(('none' if none[i] else f'{Z[k][i]:.2f}'.rstrip('0').rstrip('.')) for k in f), *(f'{P[k][i]:.3f}' for k in f)])
    if a.power:
        for k in f:
            u, C, n = power((k, M[k]), Z, none, [S[l]['cores_file'] for l in ho], c); print(f'if {k} were the truth: takeovers {n[0]} ({n[1]}-{n[2]}); mean concordance', *(f'{q} {v}' for q, v in C.items()), '|', *(f'{q} above {next(iter(f))} in {v[0]:.0%}, below in {v[1]:.0%} of sweeps;' for q, v in u.items()))
