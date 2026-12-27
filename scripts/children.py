"""Phase 6, exploratory: does it help to count copiers after one meeting instead of before it? python3 scripts/children.py
Written before looking at runs/phase6_after.jsonl. 'after' = -log2(share of programs that are copiers after every program has met one random partner), if at least 5 were found; otherwise H2.
'sooner of the two' = min(H2, after). 'H3 after' = H3 with 'after' in place of H2. Training and held-out languages are shown apart; neither is a fresh test, since the idea came from the held-out misses."""
from analyze import *
R = Path(__file__).resolve().parent.parent; S = merge(load(R/'runs/phase2_scores.jsonl'), load(R/'runs/h1.jsonl')); D = defaultdict(lambda: [0, 0])
for r in load(R/'runs/phase6_after.jsonl'): d = D[r['key'][0]]; d[0] += r['programs']; d[1] += r['after_one_meeting']
def after(l): n, k = D[l]; return -math.log2(k/n) if k >= 5 else S[l]['bits']
if __name__ == '__main__':
    assert len(D) == len(S) and len({n for n, _ in D.values()}) == 1, f'{len(D)} of {len(S)} languages'
    print(f'{len(D)} languages, {next(iter(D.values()))[0]:,} programs each; {sum(k >= 5 for _, k in D.values())} with at least 5 copiers after one meeting')
    far = sorted(S, key=lambda l: after(l)-S[l]['bits']); print('largest falls in bits: '+', '.join(f"{l} {S[l]['bits']:.1f} to {after(l):.1f}" for l in far[:12])); print('largest rises: '+', '.join(f"{l} {S[l]['bits']:.1f} to {after(l):.1f}" for l in far[:-6:-1]))
    F = {'H2 bits': lambda l: S[l]['bits'], 'after': after, 'sooner of the two': lambda l: min(S[l]['bits'], after(l)), 'H3 waiting time': lambda l: waiting(S[l]), 'H3 after': lambda l: waiting({**S[l], 'bits': after(l)}) if S[l]['bits'] < 99 else after(l)}
    for title, log in (('TRAINING', 'runs/train.jsonl'), ('HELD OUT', 'runs/heldout.jsonl')):
        T = defaultdict(list)
        for r in load(R/log): T[r['lang'].split('/')[-1]].append(seen(r))
        show(title, {k: {l: f(l) for l in T} for k, f in F.items()}, *pair_table(T), {l: S[l]['cores_file'] for l in T}, n=2000)
        show(title+', H3 after against H3', {k: {l: F[k](l) for l in T} for k in ('H3 waiting time', 'H3 after')}, *pair_table(T), {l: S[l]['cores_file'] for l in T}, n=2000)
