"""Differential test of the engine against tests/ref_engine.py, which was written from docs/SPEC.md without sight of the engine.
Covers every hand-made .lang file, plus random languages that mix all 30 ops, every loop rule and odd jump, block and back-jump sizes."""
import random, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ref_engine
R = Path(__file__).resolve().parent.parent
def check(path):
    lang = ref_engine.load_lang(str(path)); rng = random.Random(path.stem)
    ops = [i for i, o in enumerate(lang.ops) if o] + [0]
    def tape(kind):
        if kind == 0: return rng.randbytes(128)
        if kind == 1: return bytes(rng.choice(ops) if rng.random() < .5 else rng.randrange(256) for _ in range(128))
        half = bytes(rng.choice(ops) if rng.random() < .3 else rng.randrange(256) for _ in range(64))
        return half + half[::-1]                       # mirrored programs, as BFF copiers are
    bad = n = 0
    for steps, count in [(s, 6) for s in range(1, 129)] + [(300, 60), (1000, 60), (8192, 90)]:
        tapes = [tape(i % 3) for i in range(count)]
        out = subprocess.run([str(R/'engine/spark'), 'exec', str(path), str(steps)], input=b''.join(tapes), stdout=subprocess.PIPE, check=True).stdout
        for i, t in enumerate(tapes): n += 1; bad += ref_engine.run(lang, t, steps) != out[128*i:128*i+128]
    return path.stem, bad, n
def random_language(d, k):
    rng = random.Random(k); ops = rng.sample(range(1, 31), rng.randint(6, 30)) + [9, 10, 7]; share = rng.choice([.1, .3, .6])
    head = f"0 {rng.choice([0, 64, rng.randrange(128)])} {k % 5} {rng.choice([1, 2, 8, 63, 100])} {rng.choice([1, 4, 16, 64, 128])} {rng.choice([1, 2, 5, 12])}"
    p = Path(d)/f'random{k}.lang'; p.write_text(head + '\n' + ' '.join(str(rng.choice(ops) if rng.random() < share else 0) for _ in range(256)) + '\n'); return p
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex, tempfile.TemporaryDirectory() as d:
        res = list(ex.map(check, sorted((R/'langs').glob('*.lang')) + [random_language(d, k) for k in range(20)]))
    for r in res: print('%-14s %d/%d differ' % r)
    assert not any(r[1] for r in res)
    print('engine agrees with the reference interpreter')
