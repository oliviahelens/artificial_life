"""python3 tests/test_analyze.py (1 s)"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'scripts'))
from analyze import *
# by hand: a beats b in 3 of 4 run pairs and loses none (none vs none is unknown); c never takes over
t = {'a': [10, 20], 'b': [15, -1], 'c': [-1, -1]}; L, W = pair_table(t, None)
assert (W['a', 'b'], W['b', 'a'], W['a', 'c'], W['c', 'a'], W['b', 'c']) == (3, 1, 4, 0, 2), W
assert concordance({'a': 1, 'b': 2, 'c': 3}, L, W) == 9/10 and concordance({'a': 3, 'b': 2, 'c': 1}, L, W) == 1/10 and concordance({'a': 0, 'b': 0, 'c': 0}, L, W) == .5
# 40 made-up languages whose takeover times follow a known quality: the true score must win, noise must sit at 0.5, and the interval must exclude 0
rng = random.Random(3); q = {f'l{i}': rng.random() for i in range(40)}
t = {l: [(e if (e := 2**rng.gauss(20*x, 2)) < 16000 else -1) for _ in range(10)] for l, x in q.items()}; L, W = pair_table(t, None)
b = boot({'noise': {l: rng.random() for l in L}, 'true': q}, L, W, n=300)
assert .4 < b['noise'][0] < .6 and b['true'][0] > .9 and b['true'][4] > .2, b
# five copies of every language add nothing new: drawing the copies together must give a much wider interval than pretending they are independent
L5 = [f'{l}_{i}' for l in list(q)[:12] for i in range(5)]; t5 = {l: t[l.rsplit('_', 1)[0]] for l in L5}; o = lambda l: l.rsplit('_', 1)[0]; A, B = pair_table(t5, None); z = {l: rng.random() for l in q}
sc = {'noise': {l: z[o(l)] for l in A}, 'true': {l: q[o(l)] for l in A}}; one, two = boot(sc, A, B, n=200), boot(sc, A, B, n=200, group={l: o(l) for l in A})
assert two['noise'][2]-two['noise'][1] > 1.4*(one['noise'][2]-one['noise'][1]) and one['noise'][0] == two['noise'][0], (one, two)
w = boot(sc, A, B, n=200, level=.975); assert w['noise'][1] <= one['noise'][1] and w['noise'][2] >= one['noise'][2]
m = merge([{'lang': 'x', 'bits': 10, 'fewest_ops': 5, 'part8': .1}, {'lang': 'x', 'bits': 12, 'fewest_ops': 4, 'part8': .3}, {'lang': 'y', 'bits': -1, 'fewest_ops': -1, 'part8': 0}])
assert abs(2**-m['x']['bits'] - (2**-10+2**-12)/2) < 1e-9 and m['x']['fewest_ops'] == 4 and m['y']['bits'] == m['y']['fewest_ops'] == 99
m = merge([{'lang': l, 'bits': 9, 'fewest_ops': o, 'cores_file': 'k'} for l, o in (('a', 7), ('b', 5))], [{'lang': 'a', 'fewest_ops': 6, 'cores_file': 'k'}])
assert (m['a']['fewest_ops'], m['b']['fewest_ops']) == (6, 5)      # a sister language's copier may not work here: scripts/h1.py checks that, merge must not assume it
m = merge([{'lang': 'x', 'bits': 38, 'fewest_ops': 9, 'settle': .3}, {'lang': 'x', 'bits': -1, 'fewest_ops': 9, 'settle': -1}]); assert m['x']['settle'] == .3      # not measured
m = merge([{'lang': 'x', 'bits': b, 'fewest_ops': 1} for b in (-.01, .01)]); assert m['x']['bits'] < .02, m      # a noisy estimate just above certainty is not 'no copier' (-1)
m = merge([{'lang': 'x', 'bits': b, 'fewest_ops': 9} for b in (38, -1)]); assert m['x']['bits'] == 39, m      # a run that knows a copier but never met one counts as chance 0, not as certainty
from gate2 import disagree, error
S = {'short_rare': {'fewest_ops': 3, 'bits': 30}, 'long_likely': {'fewest_ops': 6, 'bits': 20}, 'long_rare': {'fewest_ops': 6, 'bits': 35}}
assert disagree(S, dict.fromkeys(S, .1)) == [('short_rare', 'long_likely')] and disagree(S, dict.fromkeys(S, 5)) == []
assert abs(error([{'bits': 10, 'rel_se': .1}]*2)-1.4427*.1/2**.5) < 1e-6 and error([{'bits': 10, 'rel_se': .1}, {'bits': 14, 'rel_se': .1}]) > 1
assert [when(dict(takeover_epoch=e, takeover_held=h)) for e, h in ((900, 1), (15900, 0), (-1, 0))] == [900, -1, -1]
assert when(dict(takeover_epoch=900, takeover_held=0, ignited_epoch=950), 'ignited_epoch') == 950
Z = only(W1 := {('a', 'b'): 3, ('b', 'a'): 1, ('a', 'c'): 4, ('c', 'a'): 0}, lambda a, b: {a, b} == {'a', 'b'}); assert Z == {('a', 'b'): 3, ('b', 'a'): 1, ('a', 'c'): 0, ('c', 'a'): 0}, Z
x = dict(bits=20, settle=.25, moved8=.0156); assert abs(waiting(x)-(20+2-math.log2(.031))) < 1e-9 and waiting(dict(x, bits=99)) == 99 and waiting(dict(x, moved8=.2)) < waiting(x) < waiting(dict(x, settle=.1))
# soups that stopped early are unknown after that, for outcomes other than takeover
r = dict(takeover_epoch=500, takeover_held=1, ignited_epoch=-1, last_epoch=1524, epochs=16000); assert seen(r) == (500, 500) and seen(r, 'ignited_epoch') == (math.inf, 1524) and seen(dict(r, takeover_epoch=-1)) == (math.inf, 16000)
_, W = pair_table({'a': [seen(r, 'ignited_epoch')], 'early': [(1000, 1000)], 'late': [(2000, 2000)], 'same': [(1000, 1000)]}); assert (W['early', 'a'], W['late', 'a'], W['a', 'late'], W['early', 'late'], W['early', 'same']) == (1, 0, 0, 1, 0), W
assert naive(dict(fewest_ops=5, op_kinds=10, op_bytes=20)) == 35 and naive(dict(fewest_ops=99, op_kinds=1, op_bytes=1)) == 999
ok = [dict(lang='families/'+l, seed=s, **FULL) for l in 'ab' for s in range(1, 11)]; complete(ok, 'ab')
for bad in (ok[1:], ok+ok[:1], [dict(ok[0], epochs=4000)]+ok[1:], [dict(ok[0], lang='families/c')]+ok[1:]):
    try: complete(bad, 'ab')
    except AssertionError: continue
    raise SystemExit('an incomplete or mixed sweep was accepted')
from scale import lateness, spearman, pick
u = {'a': 1, 'b': 2, 'c': 2, 'd': 4}; assert abs(spearman(u, u)-1) < 1e-9 and abs(spearman(u, {k: -v for k, v in u.items()})+1) < 1e-9
assert lateness([dict(lang='f/a', takeover_epoch=e, epochs=16) for e in (8, -1)]) == {'a': 4}
P = pick({str(i): dict(family='h' if i < 90 else 't', bits=i) for i in range(100)}, {'h'}, 9); assert len(P) == 9 and P[0] == '15' and all(14 <= int(l) <= 40 for l in P), P
from h1 import candidates
q = candidates([dict(cores_file='k', fewest_ops=2, example='1 2', short_cores=['1 2', '3 1 2'])], [dict(cores_file='k', fewest_ops=1, example='7'), dict(cores_file='n', fewest_ops=-1, example='')], lambda k: Path('/nowhere')); assert q == {'k': {(1, 2), (3, 1, 2), (7,)}, 'n': set()}, q
print('analysis tests passed')
