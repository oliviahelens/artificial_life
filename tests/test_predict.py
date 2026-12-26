"""python3 tests/test_predict.py (about 10 s; needs numpy)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'scripts'))
from predict import *
# made-up runs from known numbers, cut off at epoch 16,000: the fit must recover them although almost half the runs are cut
rng = np.random.default_rng(1); x = np.linspace(10, 40, 300); c = math.log2(16000); true = (0., .5, 1.5, 1., 0); t = draw(true, x, np.zeros(300, bool), 10, c, rng)
assert .3 < np.isnan(t).mean() < .6; M = fit(x, t, c); assert abs(M[0]) < 1.2 and abs(M[1]-.5) < .05 and abs(M[2]-1.5) < .25 and abs(M[3]-1) < .1, M
# predicted chances must match the share of simulated runs that got there
assert abs(chance(true, x, c).mean()-(~np.isnan(t)).mean()) < .03 and chance(true, [0], c)[0] > .999 and chance(true, [75], c)[0] < 1e-6
# the test must find a real lead, and rarely claim one when the first score is the truth
n = 60; a, b = rng.uniform(10, 40, n), rng.uniform(10, 40, n); none = np.zeros(n, bool); g = list(range(n))
u, C, k = power(('B', true), {'A': a, 'B': b}, none, g, c, sims=30, draws=200); assert u['B'][0] > .95 and C['B'] > .85 and .4 < C['A'] < .6, (u, C)
u, C, k = power(('A', true), {'A': a, 'B': b}, none, g, c, sims=30, draws=200); assert u['B'] == (0, 1), u
ks, o = compare([dict(language='a', family='x', chance_H1='.5'), dict(language='b', family='y', chance_H1='.1')], [dict(lang='f/a', takeover_epoch=e) for e in (5, -1)]+[dict(lang='f/b', takeover_epoch=9, takeover_held=0)])
assert ks == ['chance_H1'] and o == [('x', 2, 1, 1.), ('y', 1, 0, .1), ('all', 3, 1, 1.1)], o
print('prediction tests passed')
