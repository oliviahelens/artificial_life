"""Score languages without running any soup: H1 (fewest ops), H2 (bits) and simple H3 candidates, with tools/odds.c. Resumable.
python3 scripts/score.py --seeds 1-3 --out runs/phase2_scores.jsonl            all languages in langs/families.csv
Languages with the same ops and header, differing only in how many byte codes each op has, share one core file in langs/cores/."""
import argparse, csv, hashlib, json, shutil, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
R = Path(__file__).resolve().parent.parent
a = argparse.ArgumentParser(); a.add_argument('--langs', nargs='*', help='names; default all'); a.add_argument('--seeds', default='1-3'); a.add_argument('--out', required=True)
a.add_argument('--jobs', type=int, default=4); a.add_argument('--secs', default='60'); a = a.parse_args()
code = hashlib.sha256(b''.join((R/p).read_bytes() for p in ['engine/spark.c', 'tools/odds.c'])).hexdigest()[:12]
tmp = Path(tempfile.mkdtemp()); (tmp/'t').mkdir(); shutil.copytree(R/'engine', tmp/'engine'); shutil.copy(R/'tools/odds.c', tmp/'t/odds.c')      # a private copy, so edits cannot change a run half way
libs = subprocess.run(['pkg-config', '--libs', 'libbrotlienc'], capture_output=True, text=True, check=True).stdout.split()
subprocess.run(['cc', '-O3', '-march=native', '-w', '-o', tmp/'odds', tmp/'t/odds.c', *libs, '-lm'], check=True)
rows = [r for r in csv.DictReader(open(R/'langs/families.csv')) if not a.langs or r['name'] in a.langs]
def machine(r):
    """Everything about a language except op density."""
    ops = sorted(o.split(':')[0] for o in r['ops'].split()); has = lambda *x: bool(set(x) & set(ops))
    return ' '.join(ops) + f" h1={r['h1']}" + (f" rule={r['rule']}" if has('LB', 'RB') else '') + (f" J={r['J']}" if has('H0F', 'H0B', 'H1F', 'H1B') else '') + (f" B={r['B']}" if has('BLOCK') else '') + (f" L={r['L']}" if has('BACK') else '')
key = lambda m: hashlib.sha256((code+m).encode()).hexdigest()[:10]
D = R/'langs/cores'; D.mkdir(exist_ok=True); path = lambda r: R/f"langs/families/{r['name']}.lang"
def cores(m, r):
    f = D/f'{key(m)}.txt'
    if not f.exists():
        t = subprocess.run([tmp/'odds', 'cores', path(r), '1', tmp/f.name], capture_output=True, text=True, check=True).stdout.strip()
        f.write_text((tmp/f.name).read_text() + f'# {m} | {t}\n'); print(r['name'], t, flush=True)
def score(r, s):
    m = machine(r); x = json.loads(subprocess.run([tmp/'odds', 'score', path(r), str(s), D/f'{key(m)}.txt', a.secs], capture_output=True, text=True, check=True).stdout)
    return {**x, 'family': r['family'], 'op_bytes': int(r['op_bytes']), 'cores_file': key(m), 'code': code, 'secs': float(a.secs), 'lang_sha': hashlib.sha256(path(r).read_bytes()).hexdigest()[:12]}
out = Path(a.out); old = [json.loads(l) for l in out.open()] if out.exists() else []; assert all(x['code'] == code for x in old), 'log was made by different code: use a new file'
done = {(x['lang'], x['seed']) for x in old}; lo, hi = (a.seeds.split('-')*2)[:2]; todo = [(r, s) for s in range(int(lo), int(hi)+1) for r in rows if (r['name'], s) not in done]
ms = {machine(r): r for r in rows}; print(len(ms), 'machines;', len(todo), 'scores to do,', len(done), 'already logged', flush=True)
with ThreadPoolExecutor(a.jobs) as ex, out.open('a') as f:
    list(ex.map(lambda x: cores(*x), ms.items()))
    for q in as_completed([ex.submit(score, *t) for t in todo]):
        x = q.result(); f.write(json.dumps(x)+'\n'); f.flush(); print(x['lang'], x['seed'], 'bits', x['bits'], '+-', round(1.44*x['rel_se'], 2), 'ops', x['fewest_ops'], flush=True)
shutil.rmtree(tmp)
