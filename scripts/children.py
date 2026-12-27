"""Phase 6, exploratory: does it help to count copiers after one meeting instead of before it? python3 scripts/children.py
Written before looking at runs/phase6_after.jsonl. 'after' = -log2(share of programs that are copiers after every program has met one random partner), if at least 5 were found; otherwise H2.
'sooner of the two' = min(H2, after). 'H3 after' = H3 with 'after' in place of H2. Training and held-out languages are shown apart; neither is a fresh test, since the idea came from the held-out misses."""
from analyze import *
FIVE = 'inv_domino', 'inv_crystal', 'set_bothip_4', 'mix_11', 'mix_05'      # the held-out misses that gave the idea (this check was added after seeing the first results)
R = Path(__file__).resolve().parent.parent; S = merge(load(R/'runs/phase2_scores.jsonl'), load(R/'runs/h1.jsonl')); D = defaultdict(lambda: [0, 0])
for r in load(R/'runs/phase6_after.jsonl'): d = D[r['key'][0]]; d[0] += r['programs']; d[1] += r['after_one_meeting']
def drawn():
    """language -> (copiers, random programs) from plain drawing: every program here before its meeting, plus runs/phase2_plain.jsonl and runs/phase6_draws.jsonl"""
    P = defaultdict(lambda: [0, 0])
    for r in load(R/'runs/phase2_plain.jsonl'): P[Path(r['lang']).stem][0] += r['hits']; P[Path(r['lang']).stem][1] += r['draws']
    own = {tuple(r['key']): r for r in load(R/'runs/phase6_draws.jsonl', R/'runs/phase6_after.jsonl')}      # the two logs share some seeds: count each once
    for (l, _), r in own.items(): P[l][0] += r['copiers']; P[l][1] += r['programs']
    return P
def after(l): n, k = D[l]; return -math.log2(k/n) if k >= 5 else S[l]['bits']
if __name__ == '__main__':
    assert len(D) == len(S) and min(n for l, (n, _) in D.items() if S[l]['bits'] >= 8) == 10**6, f'{len(D)} of {len(S)} languages, or too few programs'
    print(f'{len(D)} languages, 1,000,000 programs each (at least 80,000 where H2 is below 8 bits); {sum(k >= 5 for _, k in D.values())} with at least 5 copiers after one meeting')
    P = {l: v for l, v in drawn().items() if v[0] >= 10}; gap = {l: S[l]['bits']+math.log2(k/n) for l, (k, n) in P.items()}; g = sorted(gap.values()); q = lambda t: g[int(t*(len(g)-1))]
    print(f"H2 against plain drawing, languages with at least 10 copiers drawn: {len(g)}, H2 from {min(S[l]['bits'] for l in P):.1f} to {max(S[l]['bits'] for l in P):.1f} bits; H2 minus drawn: median {q(.5):+.2f}, 5% to 95% {q(.05):+.2f} to {q(.95):+.2f}; off by more than 1 bit: "+', '.join(f'{l} {x:+.1f} ({P[l][0]} drawn)' for l, x in gap.items() if abs(x) > 1))
    most = {l: v[1]*2**-S[l]['bits'] for l, v in drawn().items()}; print('languages where H2 expects at least 20 copiers but fewer than 10 were drawn: '+(', '.join(f'{l} ({e:.0f} expected, {drawn()[l][0]} drawn)' for l, e in most.items() if e >= 20 and l not in P) or 'none'))
    fall = {l: S[l]['bits']-after(l) for l in S}; print(f"more than 1 bit commoner after a meeting: {sum(x > 1 for x in fall.values())} languages; more than 0.5 bits rarer: {sum(x < -.5 for x in fall.values())}")
    far = sorted(S, key=lambda l: after(l)-S[l]['bits']); print('largest falls in bits: '+', '.join(f"{l} {S[l]['bits']:.1f} to {after(l):.1f}" for l in far[:12])); print('largest rises: '+', '.join(f"{l} {S[l]['bits']:.1f} to {after(l):.1f}" for l in far[:-6:-1]))
    F = {'H2 bits': lambda l: S[l]['bits'], 'after': after, 'sooner of the two': lambda l: min(S[l]['bits'], after(l)), 'H3 waiting time': lambda l: waiting(S[l]), 'H3 after': lambda l: waiting({**S[l], 'bits': after(l)}) if S[l]['bits'] < 99 else after(l)}
    for title, log in (('TRAINING', 'runs/train.jsonl'), ('HELD OUT', 'runs/heldout.jsonl')):
        T = defaultdict(list)
        for r in load(R/log): T[r['lang'].split('/')[-1]].append(seen(r))
        show(title, {k: {l: f(l) for l in T} for k, f in F.items()}, *pair_table(T), {l: S[l]['cores_file'] for l in T}, n=2000)
        show(title+', H3 after against H3', {k: {l: F[k](l) for l in T} for k in ('H3 waiting time', 'H3 after')}, *pair_table(T), {l: S[l]['cores_file'] for l in T}, n=2000)
    U = {l: v for l, v in T.items() if l not in FIVE}; show('HELD OUT WITHOUT THE FIVE LANGUAGES THAT GAVE THE IDEA', {k: {l: f(l) for l in U} for k, f in F.items()}, *pair_table(U), {l: S[l]['cores_file'] for l in U}, n=2000)
