"""Differential test against cubff's own interpreters. python3 tests/diff_cubff.py <path to cubff checkout>
Runs both engines on the same tapes with step limits 1, 2, 3, ... so they are compared after every instruction."""
import random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from replicators import RSUBLEQ4_PAPER, SUBLEQ_OURS
R = Path(__file__).resolve().parent.parent; C = Path(sys.argv[1]).resolve(); tmp = Path(tempfile.mkdtemp())
OPS = b'[]+-.,<>{}\0'
rng = random.Random(1)
def uniform(): return rng.randbytes(128)
def op_rich(): return bytes(rng.choice(OPS) if rng.random() < .5 else rng.randrange(256) for _ in range(128))
def small():   return bytes(rng.randrange(128) if rng.random() < .7 else rng.choice([0,1,4,255,252,128,127]) for _ in range(128))
def seeded(p): return lambda: bytes(x & 255 for x in p) + rng.randbytes(128 - len(p))
def go(cmd, tapes): return subprocess.run([str(x) for x in cmd], input=tapes, stdout=subprocess.PIPE, check=True).stdout
def check(cu, struct, lang, gens):
    exe = tmp/cu
    subprocess.check_call(['g++','-std=c++17','-O2','-w',f'-DCU="{cu}.cu"',f'-DLANG={struct}',f'-I{C}',str(R/'tests/cubff_harness.cc'),str(C/'common.cc'),'-lbrotlienc','-lbrotlicommon','-o',str(exe)])
    def cmp(steps, n):
        t = b''.join(g() for g in gens for _ in range(n))
        a, b = go([exe, steps], t), go([R/'engine/spark','exec',R/f'langs/{lang}.lang',steps], t)
        assert len(a) == len(b) == len(t)
        return sum(a[i:i+128] != b[i:i+128] for i in range(0, len(t), 128)), len(t)//128, sum(a[i:i+128] != t[i:i+128] for i in range(0, len(t), 128))
    bad = tot = 0
    for s in range(1, 601): x = cmp(s, 100); bad += x[0]; tot += x[1]
    b, n, moved = cmp(8192, 20000)
    print(f'{cu}: step-by-step {bad}/{tot} differ; full runs {b}/{n} differ ({moved} tapes were changed by running)')
    return bad + b
jobs = [('bff_noheads','Bff','bff',[uniform,op_rich]), ('subleq','Subleq','subleq',[uniform,small,seeded(SUBLEQ_OURS)]), ('rsubleq4','RSubleq4','rsubleq4',[uniform,small,seeded(RSUBLEQ4_PAPER)])]
assert sum(check(*j) for j in jobs) == 0
print('engine agrees with cubff')
