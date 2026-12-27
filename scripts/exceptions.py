"""Phase 6: the 20 held-out languages that improbability (H2) predicted worst, and what went on inside them.
python3 scripts/exceptions.py --pick                          the 20, by rule
python3 scripts/exceptions.py --out runs/phase6_lines.jsonl   family lines (early ones) and copier counts (late ones); resumable
Rule: the model locked in docs/predictions.csv turns bits into an expected log2 takeover epoch. Both that and what was seen (mean over 10 seeds, no takeover = 15)
are held between 3 and 15; the 20 with the largest gap are taken. A language with no known copier is expected at 15."""
import argparse, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from analyze import *
R = Path(__file__).resolve().parent.parent; A, B = -1.72, .592      # H2's line, fitted to the training soups before the tag (scripts/predict.py)
def build(out):
    flags = subprocess.run(['pkg-config', '--cflags', '--libs', 'libbrotlienc'], capture_output=True, text=True).stdout.split()
    subprocess.run(['cc', '-O3', '-march=native', '-w', '-o', out, R/'tools/ancestry.c', *flags, '-lm'], check=True)
def pick(n=20):
    """[(gap, language, seen, expected, takeover epochs)], largest gap first; gap < 0 means sooner than expected."""
    S = merge(load(R/'runs/phase2_scores.jsonl'), load(R/'runs/h1.jsonl')); T = defaultdict(list); out = []
    for r in load(R/'runs/heldout.jsonl'): T[r['lang'].split('/')[-1]].append((r['seed'], when(r)))
    for l, v in T.items():
        seen = sum(max(3, math.log2(t)) if t > 0 else 15 for _, t in v)/len(v); exp = min(max(A+B*min(S[l]['bits'], 75), 3), 15) if S[l]['bits'] < 99 else 15
        out.append((seen-exp, l, seen, exp, dict(sorted(v))))
    return sorted(out, key=lambda x: -abs(x[0]))[:n]
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--pick', action='store_true'); a.add_argument('--out'); a.add_argument('--seeds', type=int, default=3); a.add_argument('--epochs', type=int, default=4096); a.add_argument('--workers', type=int, default=4); a = a.parse_args(); P = pick()
    if a.pick:
        for g, l, s, e, t in P: print(f'{g:+5.1f}  {l:20} seen {s:4.1f}, expected {e:4.1f} (log2 epochs)  {sum(x > 0 for x in t.values())} of {len(t)} taken over')
    if a.out:
        out = Path(a.out); done = {(x['lang'], x['seed'], x['kind']) for x in load(out)} if out.exists() else set(); X = R/'engine/ancestry'; build(X)
        jobs = [(l, s, 'line', t[s]) for g, l, _, _, t in P if g < 0 for s in range(1, a.seeds+1) if t[s] > 0]+[(l, s, 'census', a.epochs) for g, l, _, _, t in P if g > 0 for s in range(1, a.seeds+1)]
        def go(j):
            l, s, k, e = j; x = json.loads(subprocess.run([X, k, R/f'langs/families/{l}.lang', str(s), '14', str(e)], capture_output=True, text=True, check=True).stdout); x['kind'] = k; return x
        with ThreadPoolExecutor(a.workers) as ex, open(out, 'a') as f:
            for x in ex.map(go, [j for j in jobs if j[:3] not in done]): f.write(json.dumps(x)+'\n'); f.flush(); print(x['lang'], x['seed'], x['kind'], flush=True)
