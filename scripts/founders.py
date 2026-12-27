"""Phase 6, post hoc: are first copiers drawn or made? python3 scripts/founders.py
Reads runs/phase6_control.jsonl (scripts/exceptions.py --control): in the 69 languages outside the 20 whose seeds 1-3 were taken over by epoch 512, the family line of
the program with the most living descendants at takeover, and how many copiers the random soup held."""
from analyze import *
R = Path(__file__).resolve().parent.parent; B = {l: x['bits'] for l, x in merge(load(R/'runs/phase2_scores.jsonl')).items()}; G = defaultdict(list); X = load(R/'runs/phase6_control.jsonl'); START = {tuple(r['key'][:2]): r['copiers'][0][1] for r in X if r['key'][2] == 'start'}
for r in X:
    if r['key'][2] == 'line':
        l, s = r['key'][:2]; first = next((i for i, x in enumerate(r['line']) if x['passes'] >= 5), None); ep = r['line'][first]['epoch'] if first is not None else math.inf      # first: births before the first copier
        G[next(b for b in ((0, 10), (10, 14), (14, 18), (18, 24)) if b[0] <= B[l] < b[1])].append((l, first, START[l, s], ep, r['epochs']))
for b, v in sorted(G.items()):
    f = [x[1] for x in v]; none = [x for x in v if x[2] == 0]; ep = sorted(x[3] for x in none)
    print(f'H2 {b[0]}-{b[1]} bits: {len({x[0] for x in v})} languages, {len(v)} soups. Founder a copier {f.count(0)}; first copier 1-3 births later {sum(x in (1, 2, 3) for x in f)}, later {sum(x is not None and x > 3 for x in f)}, none in the line {f.count(None)}. '
          f'No copier in the random soup: {len(none)}'+(f'; there, a copier in the line by epoch 48 in {sum(e <= 48 for e in ep)}, median takeover {sorted(x[4] for x in none)[len(none)//2]}' if none else ''))
