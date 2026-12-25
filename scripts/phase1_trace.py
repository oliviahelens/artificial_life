"""Does the choice of ignition rule change language rankings? python3 scripts/phase1_trace.py [runs/phase1_trace.jsonl]
Each check is [epoch, copy share, passed on over 16 epochs, over 32, entropy]. Rules are applied to the same 140 soups."""
import json, math, sys
from collections import defaultdict
from statistics import median
sys.argv.append('runs/phase1_trace.jsonl')
R = [json.loads(l) for l in open(sys.argv[1])]; by = defaultdict(list)
for r in R: by[r['lang']].append(r)
langs = sorted(by)
def first(r, f):
    """First check meeting f that is still alive 256 epochs later (passed on >= 50% or copiers >= 5%); -1 if none."""
    t = r['trace']
    for x in t:
        if f(x):
            y = next((y for y in t if y[0] >= x[0]+256), None)
            if y is None: return x[0]                               # the log ends first; engine runs settle these
            if y[0] < x[0]+320 and (y[3] >= .5 or y[1] >= .05): return x[0]   # a gap in the log means under 0.4% copiers: it died
    return -1
RULES = {'takeover (either)': lambda x: x[3] >= .5 or x[1] >= .25, 'passed on 50%': lambda x: x[3] >= .5, 'passed on 30%': lambda x: x[3] >= .3, 'passed on 70%': lambda x: x[3] >= .7,
         'passed on 50%, 16 ep': lambda x: x[2] >= .5, 'copiers 25%': lambda x: x[1] >= .25, 'copiers 5%': lambda x: x[1] >= .05, 'entropy 1': lambda x: x[4] >= 1}
T = {k: {g: [first(r, f) for r in sorted(by[g], key=lambda r: r['seed'])] for g in langs} for k, f in RULES.items()}
lg = lambda e: math.log2(16000 if e < 0 else max(e, 8))
def tau(a, b):
    a, b = [{g: sum(map(lg, x[g]))/len(x[g]) for g in langs} for x in (a, b)]; c = d = ta = tb = 0
    for i, x in enumerate(langs):
        for y in langs[:i]:
            p, q = a[x]-a[y], b[x]-b[y]
            if p*q > 0: c += 1
            elif p*q < 0: d += 1
            elif p == 0 and q: ta += 1
            elif q == 0 and p: tb += 1
    return (c-d)/math.sqrt((c+d+ta)*(c+d+tb)), d
if __name__ == '__main__':
    main = T['takeover (either)']; print(len(R), 'runs')
    for g in sorted(langs, key=lambda g: sum(map(lg, main[g]))): print(f'{g:13}', sum(e >= 0 for e in main[g]), 'of', len(main[g]), main[g])
    print('\nrule                   runs  tau vs takeover (swaps)   epochs later than takeover: median, max')
    for k, x in T.items():
        lag = [b-a for g in langs for a, b in zip(main[g], x[g]) if a >= 0 and b >= 0]
        print(f"{k:22} {sum(e >= 0 for g in langs for e in x[g]):4}  {'%.2f (%d)' % tau(main, x):>10} {median(lag) if lag else '-':>28}  {max(lag, default='-')}")
    peak = max(((x[3], r['lang'], r['seed'], x[0]) for r in R if first(r, RULES['takeover (either)']) < 0 for x in r['trace']), default=None)
    print('\nHighest passed-on share in any run without a takeover:', peak)
    lo = [(max(x[3] for x in r['trace']), r['lang'], r['seed']) for r in R if first(r, RULES['takeover (either)']) >= 0]
    print('Lowest peak in any run with one:', min(lo, default=None))
    print('First reached by copiers alone (passed on under 50% at that check):', [(g, r['seed'], e) for g in langs for r, e in zip(sorted(by[g], key=lambda r: r['seed']), main[g]) if e >= 0 and next(x for x in r['trace'] if x[0] == e)[3] < .5])
