"""The rarity estimator must agree with plain random drawing where plain drawing is feasible. About 25 s on 2 cores: python3 tests/test_odds.py"""
import json, math, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent.parent; T = Path(tempfile.mkdtemp())
libs = subprocess.run(['pkg-config', '--libs', 'libbrotlienc'], capture_output=True, text=True).stdout.split() or ['-lbrotlienc']
subprocess.run(['cc', '-O3', '-march=native', '-w', '-o', T/'odds', R/'tools/odds.c', *libs, '-lm'], check=True)
odds = lambda *x: subprocess.run([T/'odds', *map(str, x)], capture_output=True, text=True, check=True).stdout
def check(name, ops):
    p = R/f'langs/{name}.lang'; odds('cores', p, 1, T/name, .3)
    a = json.loads(odds('score', p, 1, T/name, 10)); b = json.loads(odds('plain', p, 1, 10))
    gap, se = a['bits']-b['plain_bits'], math.hypot(a['rel_se'], b['rel_se'])/math.log(2)
    return name, a['bits'], b['plain_bits'], abs(gap) < 4*se + .1, a['fewest_ops'] == ops
with ThreadPoolExecutor(2) as ex: res = list(ex.map(lambda x: check(*x), [('ca_half', 3), ('half_start', 5)]))
p = R/'langs/no_copy.lang'; odds('cores', p, 1, T/'n', .1); z = json.loads(odds('score', p, 1, T/'n', 3))
print(res, z['bits'], z['fewest_ops']); assert all(r[3] and r[4] for r in res) and z['bits'] == -1 and z['fewest_ops'] == -1
print('estimator agrees with plain drawing')
