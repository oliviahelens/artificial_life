"""Score languages without running any soup: H1 (fewest ops), H2 (bits) and the first H3 candidates, with tools/odds.c. Resumable.
python3 scripts/score.py --langs langs/families/*.lang --seeds 1-3 --out runs/phase2_scores.jsonl"""
import argparse, hashlib, json, shutil, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
R = Path(__file__).resolve().parent.parent
a = argparse.ArgumentParser(); a.add_argument('--langs', nargs='+'); a.add_argument('--seeds', default='1-3'); a.add_argument('--out'); a.add_argument('--jobs', type=int, default=4)
a.add_argument('--planted', default='60', help='thousands'); a.add_argument('--plain', default='2', help='millions'); a = a.parse_args()
tag = hashlib.sha256(b''.join((R/p).read_bytes() for p in ['engine/spark.c', 'tools/odds.c'])).hexdigest()[:12]
tmp = Path(tempfile.mkdtemp()); (tmp/'t').mkdir(); shutil.copytree(R/'engine', tmp/'engine'); shutil.copy(R/'tools/odds.c', tmp/'t/odds.c')
libs = subprocess.run(['pkg-config', '--libs', 'libbrotlienc'], capture_output=True, text=True, check=True).stdout.split()
subprocess.run(['cc', '-O3', '-march=native', '-w', '-o', tmp/'odds', tmp/'t/odds.c', *libs, '-lm'], check=True)      # a private copy, so edits cannot change a run half way
lo, hi = (a.seeds.split('-')*2)[:2]; out = Path(a.out); done = set()
if out.exists():
    old = [json.loads(l) for l in out.open()]; assert all(r['code'] == tag for r in old), 'log was made by different code: use a new file'
    done = {(r['lang'], r['seed']) for r in old}
todo = [(p, s) for s in range(int(lo), int(hi)+1) for p in map(Path, a.langs) if (p.stem, s) not in done]
print(len(todo), 'to do,', len(done), 'already logged', flush=True)
def one(p, s):
    t = time.time(); r = json.loads(subprocess.run([tmp/'odds', p, str(s), a.planted, a.plain], capture_output=True, text=True, check=True).stdout)
    return {**r, 'code': tag, 'planted_k': float(a.planted), 'plain_m': float(a.plain), 'secs': round(time.time()-t, 1)}
with ThreadPoolExecutor(a.jobs) as ex, out.open('a') as f:
    for x in as_completed([ex.submit(one, *t) for t in todo]):
        r = x.result(); f.write(json.dumps(r)+'\n'); f.flush(); print(r['lang'], r['seed'], 'bits', r['bits'], 'ops', r['fewest_ops'], r['secs'], 's', flush=True)
shutil.rmtree(tmp)
