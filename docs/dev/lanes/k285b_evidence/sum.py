"""sum.py FILE..: counts of sweep.py outputs, and the refusals where an explicit factor fits."""
import collections
import json
import sys
C, seen, fits = collections.Counter(), set(), []
for fn in sys.argv[1:]:
    for l in open(fn):
        d = json.loads(l)
        if (fn, d['i']) in seen:
            continue
        seen.add((fn, d['i']))
        C[d['b'][0], d['s'][0], 'same' if d['b'] == d['s'] else 'diff'] += 1
        k = d.get('k', {})
        if 'ok' in k.values():
            fits.append((d['i'], d['o'], [x for x in k if k[x] == 'ok'], 'try --unroll' in d['s'][1], d['b'][0], len(d['p'])))
        if d['b'][0] == 'ok' and d['b'] != d['s']:
            print('MOVED', d['i'], d['o'], d['s'], d['p'][:60])
print(len(seen), C)
print('a factor fits:', len(fits))
for f in fits[:60]:
    print(f)
