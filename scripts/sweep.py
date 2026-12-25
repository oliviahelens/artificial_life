"""Resumable sweep. python3 scripts/sweep.py --langs bff dense4 --seeds 1-10 --epochs 4000 --log2n 14 --out runs/pilot.jsonl"""
import argparse, hashlib, json, os, random, subprocess, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
R = Path(__file__).resolve().parent.parent
a = argparse.ArgumentParser()
a.add_argument('--langs', nargs='*'); a.add_argument('--seeds', default='1-10')
a.add_argument('--epochs', type=int, default=4000); a.add_argument('--log2n', type=int, default=14)
a.add_argument('--jobs', type=int, default=os.cpu_count()); a.add_argument('--out', required=True)
a = a.parse_args()
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()[:12]
engine = sha(R/'engine/spark.c')
lo, hi = map(int, a.seeds.split('-'))
names = a.langs or sorted(p.stem for p in (R/'langs').glob('*.lang'))
out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
key = lambda r: (r['lang'], r['lang_sha'], r['seed'], r['epochs'], r['log2n'], r['engine'])
done = {key(json.loads(l)) for l in out.read_text().splitlines()} if out.exists() else set()
jobs = []
for n in names:
    ls = sha(R/f'langs/{n}.lang')
    for s in range(lo, hi+1):
        r = dict(lang=n, lang_sha=ls, seed=s, epochs=a.epochs, log2n=a.log2n, engine=engine)
        if key(r) not in done: jobs.append(r)
random.Random(0).shuffle(jobs)   # an interrupted sweep stays unbiased across languages
print(len(jobs), 'runs to do,', len(done), 'already logged')
def go(r):
    t = time.time()
    p = subprocess.run([str(R/'engine/spark'), 'soup', str(R/f"langs/{r['lang']}.lang"), str(r['seed']), str(r['log2n']), str(r['epochs'])], capture_output=True, text=True, check=True)
    return {**r, **json.loads(p.stdout), 'sec': round(time.time()-t, 1)}
with ThreadPoolExecutor(a.jobs) as ex, out.open('a') as f:
    for r in as_completed([ex.submit(go, j) for j in jobs]):   # log each run as it ends, so a crash loses nothing finished
        r = r.result()
        f.write(json.dumps(r)+'\n'); f.flush()
        print(r['lang'], r['seed'], 'takeover ' + str(r['takeover_epoch']) if r['takeover_epoch'] > 0 else 'no', r['last_epoch'], r['sec'], 's')
