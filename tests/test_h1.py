"""H1 must accept a copier that works only in rare layouts, and refuse one that passes the copy test only by luck. About 10 s: python3 tests/test_h1.py"""
import sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R/'scripts')); import h1
t = Path(tempfile.mkdtemp()); tool = h1.build(t); go = lambda l, cores, n: h1.shortest(tool, R/f'langs/families/{l}.lang', {tuple(c) for c in cores}, n)
rare = (9, 1, 10, 2, 9, 19, 10); lucky = (9, 2, 10, 11, 9, 11, 10)      # copies in 1 layout of 1,400 or so, every time / at best 29 times in 100
x = go('copy_adv10_4', [rare, rare+(2,), (9, 10)], 100000); assert x['fewest_ops'] == 7 and x['passes'] > 90, x
y = go('copy_adv_4', [lucky, (9, 10)], 100000); assert y['fewest_ops'] == -1, y
z = go('copy_adv_4', [], 100000); assert z['fewest_ops'] == -1, z
e = h1.every(tool, R/'langs/families/inv_crystal.lang', 1); assert e['found'] == ['21'], e      # one block copy is enough, in 1 layout of 12,000
C = h1.candidates([dict(cores_file='a', fewest_ops=2, example='1 2', short_cores=['3 4 5'])], [dict(cores_file='a', fewest_ops=1, example='7'), dict(cores_file='b', fewest_ops=-1, example='')], lambda k: t/'none')
assert C == {'a': {(1, 2), (3, 4, 5), (7,)}, 'b': set()}, C
print('H1 recheck: rare layouts found, lucky passes refused', x['layouts'], y['layouts'])
