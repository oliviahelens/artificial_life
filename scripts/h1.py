"""H1 for every language: the shortest known copier that really copies itself in that language. python3 scripts/h1.py --scores S.jsonl --logs H.jsonl ... --out runs/h1.jsonl
Candidates are all copiers found in any language with the same ops and header (core file, score.py logs, --shorten logs). Whether a candidate works can still depend on
how common each op is, because the random food contains ops too. So each is tried in the language itself, by the rule score.py uses: at least one of 300 placements
passes the copy test, here with 3 seeds. Candidates longer than the shortest one the language's own runs found are skipped."""
import argparse, json, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent.parent
def candidates(rows, logs, corefile=lambda k: R/f'langs/cores/{k}.txt'):
    """cores file -> set of op sequences (tuples)."""
    C = {}
    for r in [*rows, *logs]:
        s = C.setdefault(r['cores_file'], set())
        if r['fewest_ops'] > 0: s.add(tuple(map(int, r['example'].split())))
        s.update(tuple(map(int, c.split())) for c in r.get('short_cores', ()))
    for k, s in C.items():
        if corefile(k).exists(): s.update(tuple(map(int, l.split()[1:])) for l in corefile(k).read_text().splitlines()[1:] if l[0] != '#')
    return C
def shortest(tool, lang, cores, seeds=(1, 2, 3)):
    """Fewest ops among the candidates that work in this language, and an example; (-1, '') if none does."""
    best = (99, '')
    with tempfile.TemporaryDirectory() as t:
        f = Path(t)/'c'
        for k in sorted({len(c) for c in cores}):
            L = sorted(c for c in cores if len(c) == k); f.write_text(f'1 {len(L)}\n'+'\n'.join(f"{k} {' '.join(map(str, c))}" for c in L)+'\n')
            for s in seeds:
                x = json.loads(subprocess.run([tool, 'shorten', lang, str(s), f, '0'], capture_output=True, text=True, check=True).stdout)      # 0 seconds of search: only checks
                if x['fewest_ops'] > 0: return k, x['example']
    return -1, ''
def build(t):
    libs = subprocess.run(['pkg-config', '--libs', 'libbrotlienc'], capture_output=True, text=True, check=True).stdout.split()
    subprocess.run(['cc', '-O3', '-march=native', '-w', '-o', t/'odds', R/'tools/odds.c', *libs, '-lm'], check=True); return t/'odds'
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--scores', required=True); a.add_argument('--logs', nargs='+', required=True); a.add_argument('--out', required=True); a.add_argument('--jobs', type=int, default=4); a = a.parse_args()
    load = lambda p: [json.loads(l) for l in open(p)]; rows = load(a.scores); C = candidates(rows, [r for p in a.logs for r in load(p)]); own, home = {}, {}
    for r in rows:
        home[r['lang']] = r['cores_file']
        if r['fewest_ops'] > 0: own[r['lang']] = min(own.get(r['lang'], (99, '')), (r['fewest_ops'], r['example']))
    with tempfile.TemporaryDirectory() as t, ThreadPoolExecutor(a.jobs) as ex, open(a.out, 'w') as f:
        tool = build(Path(t))
        def go(l):
            n = own.get(l, (99, ''))[0]; k, e = shortest(tool, R/f'langs/families/{l}.lang', {c for c in C[home[l]] if len(c) < n}); k, e = (k, e) if k > 0 else own.get(l, (-1, ''))
            return dict(lang=l, cores_file=home[l], fewest_ops=k, example=e, own=n if n < 99 else -1, pooled=min(map(len, C[home[l]]), default=-1))
        for x in ex.map(go, sorted(home)): f.write(json.dumps(x)+'\n')
