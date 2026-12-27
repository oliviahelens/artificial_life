"""The ancestry tool must follow the very soup the engine runs, and find a family that is there. python3 tests/test_ancestry.py"""
import json, subprocess, tempfile, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; D = Path(tempfile.mkdtemp()); X = D/'ancestry'
sys.path.insert(0, str(R/'scripts')); from exceptions import build
build(X)
def line(lang, seed, epochs, least=8, log2n=12): return json.loads(subprocess.run([X, 'line', R/f'langs/{lang}.lang', str(seed), str(log2n), str(epochs), str(least), D/'a'], capture_output=True, text=True, check=True).stdout)
for lang in ('families/inv_fenced_ladder', 'families/inv_domino', 'families/mix_20', 'dense4'):
    x = line(lang, 3, 40); subprocess.run([R/'engine/spark', 'soup', R/f'langs/{lang}.lang', '3', '12', '40', D/'b'], capture_output=True, check=True)
    assert (D/'a').read_bytes() == (D/'b').read_bytes(), lang; l = x['line']
    assert l[0]['epoch'] == 0 and all(p['epoch'] < q['epoch'] and p['living'] >= q['living'] for p, q in zip(l, l[1:])) and all(q['got'] >= 8 for q in l[1:]), lang
    print('ok: same soup as the engine, and an orderly family line,', lang)
x = line('families/inv_fenced_ladder', 3, 80); assert x['line'][0]['living'] > 50 and x['founders_left'] < 4096; print('ok: a founder with', x['line'][0]['living'], 'living descendants')
c = json.loads(subprocess.run([X, 'census', R/'langs/families/inv_all_or_nothing.lang', '1', '12', '16', '16'], capture_output=True, text=True, check=True).stdout)['copiers']
assert c[0][1] > 40 and c[-1][1] > c[0][1]; print('ok: copiers counted from the start, and growing:', c)
