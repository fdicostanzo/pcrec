#!/usr/bin/env python3
"""Which finisher each way of finding a start can hand to, derived from what cand_rows[]
ALREADY states: a LOCATE row's `.u.locate.gives` against a FINISH row's `.take` (and the
askers it serves), per finisher route (tiearch, 2026-12-25).  join.py REPO [REV]
A pair here is ALLOWED BY THE DECLARED HANDS only: values (exact or not) are not read."""
import re, subprocess, sys
repo = sys.argv[1]; rev = sys.argv[2] if len(sys.argv) > 2 else 'HEAD'
s = subprocess.run(['git', '-C', repo, 'show', rev + ':src/gen/emit_dfa.c'],
                   capture_output=True, text=True, check=True).stdout
i = s.index('static const CandRow cand_rows[] = {')
b = re.sub(r'/\*.*?\*/', ' ', s[i:s.index('\n#define CAND_NROWS', i)], flags=re.S)
rows = re.split(r'\{ \.c = ', b)[1:]
loc, fin = [], []
for r in rows:
    n = re.search(r'"([^"]+)"', r).group(1)
    if 'CAND_SLOT_LOCATE,' in r and '.gives' in r:
        g = re.findall(r'\{ CAND_HAND_(\w+), CAND_ASK_(\w+) \}', r[r.index('.gives'):])
        loc.append((n, g))
    if '.slot = CAND_SLOT_FINISH' in r:
        t = {}
        for rt, c in re.findall(r'\[CAND_ROUTE_(\w+)\] *= \{((?: CAND_HAND_\w+,?)+) \}', r[r.index('.take'):]):
            t[rt] = re.findall(r'CAND_HAND_(\w+)', c)
        fin.append((n, t, re.findall(r'CAND_ASKER\(CAND_ASK_(\w+)\)', r)))
assert len(loc) == 6 and len(fin) == 5, (len(loc), len(fin))
print('locate\tfinisher\thand -> first row that takes it')
for n, g in loc:
    for rt in ('DFA', 'VM'):
        o = []
        for h, a in g:
            f = [x[0] for x in fin if h in x[1].get(rt, []) and (h != 'AT' or a in x[2])]
            o.append('%s->%s' % (h, f[0] if f else 'NOBODY'))
        print(n, rt, '; '.join(o), sep='\t')
