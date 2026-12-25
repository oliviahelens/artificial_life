import json, subprocess
from pathlib import Path
R = Path(__file__).resolve().parent.parent
def soup(lang, seed, epochs):
    return json.loads(subprocess.check_output([str(R/'engine/spark'), 'soup', str(R/f'langs/{lang}.lang'), str(seed), '14', str(epochs)]))
r = soup('ca_half', 1003, 400);  assert r['ignited_epoch'] > 0, r            # positive control
r = soup('no_copy', 1, 500);     assert r['ignited_epoch'] < 0 and r['entropy_epoch'] < 0, r   # negative control
r = soup('dense4', 1006, 192);   assert r['entropy_epoch'] == 176 and r['ignited_epoch'] < 0, r  # entropy false alarm
assert soup('half_start', 1009, 100) == soup('half_start', 1009, 100)        # deterministic
e = subprocess.check_output([str(R/'engine/spark'), 'enum', str(R/'langs/half_start.lang'), '5', '8', '1'], text=True).splitlines()
assert e[3].split()[1] == '0' and e[4].split()[1] == '6', e                  # shortest half_start copier = 5 instructions
print('all engine tests passed')
