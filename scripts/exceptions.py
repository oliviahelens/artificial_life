"""Phase 6: the 20 held-out languages that improbability (H2) predicted worst, and what went on inside them.
python3 scripts/exceptions.py --pick                          the 20, by rule
python3 scripts/exceptions.py --out runs/phase6_lines.jsonl   family lines (early ones) and copier counts (late ones); resumable, like the next two
python3 scripts/exceptions.py --meet runs/phase6_meet.jsonl   late ones: what a copier leaves behind when it meets a random program, a copier or another resident
python3 scripts/exceptions.py --draws runs/phase6_draws.jsonl all 20: copiers among random programs, before and after one meeting
python3 scripts/exceptions.py --rungs runs/phase6_rungs.jsonl how far programs can copy themselves over time, in the three ladder languages
python3 scripts/exceptions.py --mutants runs/phase6_mutants.jsonl  the four that waited longest: does the supply of new copiers dry up?
python3 scripts/exceptions.py --control runs/phase6_control.jsonl  family lines for comparison, in every other language (training ones too) whose seeds 1-3 were all taken over by epoch 512
python3 scripts/exceptions.py --after runs/phase6_after.jsonl all 244 languages: copiers after one meeting (exploratory)
Rule: the model locked in docs/predictions.csv turns bits into an expected log2 takeover epoch. Both that and what was seen (mean over 10 seeds, no takeover = 15)
are held between 3 and 15; the 20 with the largest gap are taken. A language with no known copier is expected at 15."""
import argparse, hashlib, json, subprocess, sys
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
    a = argparse.ArgumentParser(); a.add_argument('--pick', action='store_true'); a.add_argument('--out'); a.add_argument('--meet'); a.add_argument('--draws'); a.add_argument('--rungs'); a.add_argument('--mutants'); a.add_argument('--after'); a.add_argument('--control'); a.add_argument('--seeds', type=int, default=3); a.add_argument('--epochs', type=int, default=4096); a.add_argument('--workers', type=int, default=4); a = a.parse_args(); P = pick()
    if a.pick:
        for g, l, s, e, t in P: print(f'{g:+5.1f}  {l:20} seen {s:4.1f}, expected {e:4.1f} (log2 epochs)  {sum(x > 0 for x in t.values())} of {len(t)} taken over')
    X = R/'engine/ancestry'
    H = [hashlib.sha256((R/f).read_bytes()).hexdigest()[:12] for f in ('engine/spark.c', 'tools/ancestry.c')]
    def sweep(path, jobs):
        """jobs: (key, arguments of tools/ancestry.c). Skips the ones already in the log."""
        out = Path(path); done = {tuple(x['key']) for x in load(out)} if out.exists() else set(); build(X)
        def go(j): x = json.loads(subprocess.run([X, *map(str, j[1])], capture_output=True, text=True, check=True).stdout); x['key'] = j[0]; x['engine'], x['tool'] = H; return x
        with ThreadPoolExecutor(a.workers) as ex, open(out, 'a') as f:
            for x in ex.map(go, [j for j in jobs if j[0] not in done]): f.write(json.dumps(x)+'\n'); f.flush()
        print(len(jobs), 'jobs in', path)
    F = lambda l: R/f'langs/families/{l}.lang'; S = range(1, a.seeds+1); early = [(l, t) for g, l, _, _, t in P if g < 0]; late = [l for g, l, *_ in P if g > 0]
    if a.out: sweep(a.out, [((l, s, 'line'), ('line', F(l), s, 14, t[s], 1 if l == 'inv_domino' else 8)) for l, t in early for s in S if t[s] > 0]+[((l, s, 'census'), ('census', F(l), s, 14, a.epochs)) for l in late for s in S])
    if a.meet: sweep(a.meet, [((l, s, e), ('meet', F(l), s, 14, e)) for e in (64, 256, 1024) for l in late for s in S])
    if a.draws: sweep(a.draws, [((l, s), ('draws', F(l), s, 250)) for _, l, *_ in P for s in range(1, (65 if l in ('set_bothip_4', 'mix_11', 'mix_05') else 5))])
    if a.rungs: sweep(a.rungs, [((l, s), ('rungs', F(l), s, 14, e)) for l, e in (('inv_fenced_ladder', 80), ('inv_locked_ladder', 256), ('inv_ladder', 256)) for s in S])
    if a.mutants: sweep(a.mutants, [((l, s, e), ('mutants', F(l), s, 14, e, 1000)) for e in (0, 256, 1024) for l in ('mix_38', 'mix_35', 'inv_zebra', 'skew_copy_16') for s in S])
    if a.control:
        T = defaultdict(dict); [T[r['lang'].split('/')[-1]].__setitem__(r['seed'], when(r)) for r in load(R/'runs/train.jsonl', R/'runs/heldout.jsonl')]; ok = sorted((l, t) for l, t in T.items() if all(0 < t[s] <= 512 for s in S) and l not in {x[1] for x in P}); sweep(a.control, [((l, s, 'line'), ('line', F(l), s, 14, t[s], 8)) for l, t in ok for s in S]+[((l, s, 'start'), ('census', F(l), s, 14, 0)) for l, t in ok for s in S])      # start: copiers in the random soup
    if a.after:
        have = lambda l: (R/f'langs/families/{l}.lang'); names = sorted(p.stem for p in (R/'langs/families').glob('*.lang')); bits = {l: x['bits'] for l, x in merge(load(R/'runs/phase2_scores.jsonl')).items()}
        sweep(a.after, [((l, s), ('draws', have(l), s, 20 if bits[l] < 8 else 250)) for s in range(1, 5) for l in names])      # copiers are plentiful below 8 bits and slow to test
