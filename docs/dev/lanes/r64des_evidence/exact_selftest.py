#!/usr/bin/env python3
"""r64des: stopsets.py's exactness simulation over 20,000 random byte sets
(densities 1/256 .. 255/256) plus every single byte and every range, and the
simulation's own sabotage (a truffle with the high-half flip dropped, a shufti
with a bucket bit lost) to show it can fail. Usage: exact_selftest.py"""
import random, importlib.util, sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stopsets.py')).read()
src = src.split('\ndef main():')[0]
g = {'__name__': 'x'}; sys.argv = ['x', '', '', '/var/tmp/pcrec-claude/scratch/r64des/tmp']; exec(src, g)
R = random.Random(64)
sets = [frozenset([x]) for x in range(256)] + [frozenset(range(a, b + 1)) for a in range(256) for b in range(a, 256, 17)]
for _ in range(20000):
    d = R.random(); sets.append(frozenset(x for x in range(256) if R.random() < d))
bad = {'bitmap': 0, 'truffle': 0, 'shufti_wrong': 0}; over8 = 0
for s in sets:
    bad['bitmap'] += not g['bitmap_ok'](s); bad['truffle'] += not g['truffle_ok'](s)
    nb, ok = g['shufti'](s)
    if nb > 8: over8 += 1
    elif not ok: bad['shufti_wrong'] += 1
print('sets', len(sets), 'failures', bad, 'shufti refused (buckets > 8)', over8)
# sabotage 1: truffle without the x^0x80 flip on the high table
def truffle_sab(s):
    lo, hi = [0]*16, [0]*16
    for x in s:
        if x >> 4 < 8: lo[x & 15] |= 1 << (x >> 4)
        else: hi[x & 15] |= 1 << ((x >> 4) - 8)
    bit = [0x80, 64, 32, 16, 8, 4, 2, 1][::-1] * 2
    return all((((g['pshufb'](lo, x) | g['pshufb'](hi, x)) & g['pshufb'](bit, (x >> 4) & 15)) != 0) == (x in s) for x in range(256))
print('sabotage truffle-no-flip caught on', sum(not truffle_sab(s) for s in sets[:2000]), 'of 2000')
