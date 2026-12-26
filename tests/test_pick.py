"""python3 tests/test_pick.py (5 s): on made-up languages whose takeover times follow the grandchild rate, pick_h3.py must pick that, and it must refuse held-out runs."""
import json, math, random, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent; T = Path(tempfile.mkdtemp()); r = random.Random(1); s = []; q = []
for f in ('density', 'jump', 'copy_style', 'head_start'):
    for i in range(12):
        n = f'{f}_{i}'; c1 = 2**-r.uniform(6, 12); c2 = c1*2**-r.uniform(4, 12)
        s.append(dict(lang=n, family=f, bits=r.uniform(18, 34), rel_se=.1, fewest_ops=r.randint(3, 9), cores_file=n, part8=c1, part16=c1/2, part32=c1/4, clear1=c1, clear2=c2, moved8=.01, settle=.3))
        for z in range(5): e = 2**(r.gauss(-math.log2(c2)*.8-2, 1)); q.append(dict(lang='families/'+n, seed=z, engine='x', epochs=16000, log2n=14, takeover_epoch=int(e) if e < 16000 else -1))
def go():
    (T/'s').write_text('\n'.join(map(json.dumps, s))); (T/'r').write_text('\n'.join(map(json.dumps, q)))
    return subprocess.run([sys.executable, R/'scripts/pick_h3.py', '--scores', T/'s', '--runs', T/'r'], capture_output=True, text=True)
x = go(); assert 'pick: rarity of a grandchild' in x.stdout, x.stdout+x.stderr
s[0]['family'] = 'skew'; x = go(); assert x.returncode and 'held-out runs' in x.stderr
print('measure picker tests passed')
