"""Differential test of the engine against tests/ref_engine.py, which was written from docs/SPEC.md without sight of the engine.
Covers every .lang file, including ops and settings that cubff does not have."""
import random, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ref_engine
R = Path(__file__).resolve().parent.parent
def check(path):
    lang = ref_engine.load_lang(str(path)); rng = random.Random(path.stem)
    table = [int(x) for x in path.read_text().split()][3:]
    ops = [i for i, o in enumerate(table) if o] + [0]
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
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(check, sorted((R/'langs').glob('*.lang'))))
    for r in res: print('%-14s %d/%d differ' % r)
    assert not any(r[1] for r in res)
    print('engine agrees with the reference interpreter')
