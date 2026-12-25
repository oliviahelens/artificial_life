"""Engine tests. Independent checks run side by side, so the whole file takes about as long as its slowest one."""
import json, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from replicators import *
from diff_ref import random_language
R = Path(__file__).resolve().parent.parent
def soup(lang, seed, epochs, log2n=14):
    return json.loads(subprocess.check_output([str(R/'engine/spark'), 'soup', str(R/f'langs/{lang}.lang'), str(seed), str(log2n), str(epochs)]))
def positive_control():
    r = soup('ca_half', 1003, 500, 11);  assert r['ignited_epoch'] > 0 and r['takeover_epoch'] > 0 and r['takeover_held'], r
def negative_control():
    r = soup('no_copy', 1, 500);     assert r['ignited_epoch'] < 0 and r['takeover_epoch'] < 0 and r['entropy_epoch'] < 0, r
def entropy_false_alarm():
    r = soup('dense4', 1006, 192);   assert r['entropy_epoch'] == 176 and r['ignited_epoch'] < 0 and r['takeover_epoch'] < 0, r
def deterministic():
    assert soup('half_start', 1009, 100) == soup('half_start', 1009, 100)
def shortest_half_start_copier_is_5():
    e = subprocess.check_output([str(R/'engine/spark'), 'enum', str(R/'langs/half_start.lang'), '5', '8', '1'], text=True).splitlines()
    assert e[3].split()[1] == '0' and e[4].split()[1] == '6', e
def loop_shortcut_changes_nothing():
    # Values recorded from the same engine before the shortcut was added. Step counts are the sensitive part.
    for lang, steps, entropy in [('bff', 1253929615, 0.3584), ('dense4', 5253575362, 1.1828), ('rsubleq4', 627822181, -0.0041), ('subleq', 24507102, -0.0083)]:
        r = soup(lang, 7, 600, 13);  assert (r['steps'], r['entropy']) == (steps, entropy), (lang, r)
def replicators_breed_true():
    # Four generations over fresh random food; every descendant still matches the ancestor in >= 60 of 64 bytes.
    rng = random.Random(5)
    for lang, p in [('subleq', SUBLEQ_OURS), ('rsubleq4', RSUBLEQ4_PAPER)]:
        line = parents = [bytes(x & 255 for x in p) + rng.randbytes(64-len(p)) for _ in range(500)]
        for _ in range(4):
            o = subprocess.run([str(R/'engine/spark'), 'exec', str(R/f'langs/{lang}.lang')], input=b''.join(x + rng.randbytes(64) for x in line), stdout=subprocess.PIPE, check=True).stdout
            line = [o[i+64:i+128] for i in range(0, len(o), 128)]
            assert min(sum(a == b for a, b in zip(k, q)) for k, q in zip(line, parents)) >= 60, lang
def score(lang, make, n=2048, epochs=None):
    # Share of a hand-made soup that passes the copy test; with epochs, the share that is passed-on material instead.
    with tempfile.NamedTemporaryFile(delete=False) as f: f.write(b''.join(bytes(make()) for _ in range(n)))
    x = subprocess.check_output([str(R/'engine/spark'), 'test', lang if '/' in lang else str(R/f'langs/{lang}.lang'), f.name, str(n.bit_length()-1)] + ([str(epochs)] if epochs else []), text=True).split()
    os.unlink(f.name); return float(x[-1])
def copy_test_finds_real_copiers():
    rng = random.Random(8); tab = [int(x) for x in (R/'langs/half_start.lang').read_text().split()][3:]
    junk = lambda n: bytes(rng.choice([i for i in range(1, 256) if not tab[i]]) for _ in range(n))
    assert score('bff', lambda: BFF_OFF_BY_ONE) > .95                                                          # copies land one byte off
    assert score('half_start', lambda: HALF_START_LOOP + junk(59)) > .95                                      # ordinary
    assert score('half_start', lambda: (HALF_START_LOOP + junk(15) + b'\0' + rng.randbytes(64))[:64]) > .7   # only 20 bytes long
    assert score('half_start', lambda: HALF_START_SECOND + junk(59)) > .3                                     # second half only, often fails
    assert .03 < score('half_start', lambda: HALF_START_LOOP + junk(59) if rng.random() < .05 else rng.randbytes(64)) < .08
def copy_test_rejects_impostors():
    # The loop with 4 head moves in front: every copy lands 4 bytes further on, so the line soon falls off the end.
    assert score('half_start', lambda: b'}}}}' + HALF_START_LOOP + b'x'*55) < .05
    rng = random.Random(9); tab = [int(x) for x in (R/'langs/no_copy.lang').read_text().split()][3:]; ops = [i for i in range(256) if tab[i]]
    def filler(): b = bytes([rng.choice(b'xyzw')]); return b*20 + HALF_START_FILLER + b*40
    assert score('half_start', filler) == 0
    for make in [lambda: bytes([rng.randrange(256)])*64, lambda: rng.randbytes(8)*8, lambda: (lambda b: b+b[::-1])(rng.randbytes(32)),
                 lambda: bytes(rng.choices(ops, k=64)), lambda: rng.randbytes(64)]:
        assert score('no_copy', make) == 0
def labels_do_not_change_runs():
    rng = random.Random(4); tapes = rng.randbytes(128*3000)
    with tempfile.TemporaryDirectory() as d: compare_labels(tapes, sorted((R/'langs').glob('*.lang')) + [random_language(d, k) for k in range(20)])
def compare_labels(tapes, paths):
    for p in paths:
        plain, tagged = [subprocess.run([str(R/'engine/spark'), 'exec', str(p), '8192'] + x, input=tapes, stdout=subprocess.PIPE, check=True).stdout for x in ([], ['1'])]
        assert plain == tagged and len(plain) == len(tapes), p.stem
def takeover_test_tracks_copying():
    rng = random.Random(6)
    few = lambda p: lambda: bytes(x & 255 for x in p) + rng.randbytes(64-len(p)) if rng.random() < .05 else rng.randbytes(64)
    assert score('subleq', few(SUBLEQ_OURS), epochs=32) > .9 and score('rsubleq4', few(RSUBLEQ4_PAPER), epochs=32) > .9   # labels survive arithmetic copying
    assert score('bff', lambda: BFF_OFF_BY_ONE, epochs=32) > .9
    for l in ['subleq', 'rsubleq4', 'bff', 'no_copy', 'dense4']: assert score(l, lambda: rng.randbytes(64), epochs=32) < .1, l
    with tempfile.NamedTemporaryFile('w', suffix='.lang', delete=False) as f: f.write('0 64 1\n' + ' '.join(['0']*56 + ['20']*80 + ['2']*40 + ['4']*40 + ['9']*20 + ['10']*20))
    try: assert score(f.name, lambda: rng.randbytes(64), epochs=32) == 0      # swapping moves bytes without copying them
    finally: os.unlink(f.name)
def matches_reference_interpreter():
    subprocess.run([sys.executable, str(R/'tests/diff_ref.py')], check=True, stdout=subprocess.DEVNULL)
tests = [positive_control, negative_control, entropy_false_alarm, deterministic, shortest_half_start_copier_is_5, loop_shortcut_changes_nothing, replicators_breed_true, copy_test_finds_real_copiers, copy_test_rejects_impostors, labels_do_not_change_runs, takeover_test_tracks_copying, matches_reference_interpreter]
with ThreadPoolExecutor() as ex:
    for t, f in [(t, ex.submit(t)) for t in tests]: f.result(); print('ok', t.__name__)
print('all engine tests passed')
