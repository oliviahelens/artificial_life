"""H1 for every language: the shortest known copier that really copies itself in that language. python3 scripts/h1.py --scores S.jsonl --logs H.jsonl ... --out runs/h1.jsonl
Candidates are all copiers found in any language with the same ops and header (core file, score.py logs, --shorten logs). Whether a candidate works can still depend on
how common each op is, because the random food contains ops too. So each is tried in the language itself, shortest first, in up to a million layouts, and counts if
one layout passes the copy test in at least half of 100 repeats (tools/layouts.c). If none does, the shortest one the language's own scoring runs found stands ("checked": false).
python3 scripts/h1.py --every runs/h1.jsonl --out runs/phase2_h1_every.jsonl     first tries every sequence of up to 5 ops, once per set of ops, where that could still
shorten something, sharing 10 million layouts among the sequences of one length (at most 100,000 each); then rerun the command above with the result added to --logs."""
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
def shortest(tool, lang, cores, layouts=1000000):
    """The shortest candidate that really copies itself in this language; fewest_ops is -1 if none does."""
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as f:
        f.write('\n'.join(f"{len(c)} {' '.join(map(str, c))}" for c in sorted(cores, key=lambda c: (len(c), c)))+'\n'); f.flush()
        return json.loads(subprocess.run([tool, lang, f.name, str(layouts)], capture_output=True, text=True, check=True).stdout)
def every(tool, lang, longest, layouts=10**7):
    """All copiers of the shortest length that has any, up to `longest` ops."""
    return json.loads(subprocess.run([tool, lang, 'every', str(longest), str(layouts)], capture_output=True, text=True, check=True).stdout)
def build(t):
    libs = subprocess.run(['pkg-config', '--libs', 'libbrotlienc'], capture_output=True, text=True, check=True).stdout.split()
    s = (R/'tools/odds.c').read_text(); assert s.count('int main(') == 1
    (t/'odds_lib.c').write_text(s.replace('int main(', 'int odds_main(').replace('"../engine/', f'"{R}/engine/'))
    subprocess.run(['cc', '-O3', '-march=native', '-w', f'-I{t}', '-o', t/'layouts', R/'tools/layouts.c', *libs, '-lm'], check=True); return t/'layouts'
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--scores'); a.add_argument('--logs', nargs='+'); a.add_argument('--out', required=True); a.add_argument('--every')
    a.add_argument('--jobs', type=int, default=4); a.add_argument('--layouts', type=int, default=1000000); a = a.parse_args()
    load = lambda p: [json.loads(l) for l in open(p)]
    if a.every:
        sets = {}
        for r in load(a.every): k = r['fewest_ops'] if r['fewest_ops'] > 0 else 99; sets[r['cores_file']] = max(sets.get(r['cores_file'], (0, '')), (k, r['lang']))
        with tempfile.TemporaryDirectory() as t, ThreadPoolExecutor(a.jobs) as ex, open(a.out, 'w') as f:
            tool = build(Path(t)); jobs = [(c, l, min(5, k-1)) for c, (k, l) in sorted(sets.items()) if k > 1]
            for (c, l, k), x in zip(jobs, ex.map(lambda j: every(tool, R/f'langs/families/{j[1]}.lang', j[2]), jobs)):
                e = x['found']; f.write(json.dumps(dict(lang=l, cores_file=c, tried_to=k, fewest_ops=len(e[0].split()) if e else -1, example=e[0] if e else '', short_cores=e, layouts=x['layouts']))+'\n'); f.flush()
        raise SystemExit
    rows = load(a.scores); C = candidates(rows, [r for p in a.logs for r in load(p)]); own, home = {}, {}
    for r in rows:
        home[r['lang']] = r['cores_file']
        if r['fewest_ops'] > 0: own[r['lang']] = min(own.get(r['lang'], (99, '')), (r['fewest_ops'], r['example']))
    with tempfile.TemporaryDirectory() as t, ThreadPoolExecutor(a.jobs) as ex, open(a.out, 'w') as f:
        tool = build(Path(t))
        def go(l):
            n, e = own.get(l, (-1, '')); x = shortest(tool, R/f'langs/families/{l}.lang', C[home[l]], a.layouts); ok = x['fewest_ops'] > 0
            return dict(lang=l, cores_file=home[l], **(x if ok else {**x, 'fewest_ops': n, 'example': e}), checked=ok, own=n, pooled=min(map(len, C[home[l]]), default=-1))
        for x in ex.map(go, sorted(home)): f.write(json.dumps(x)+'\n'); f.flush()
