#!/usr/bin/env python3
"""Each row of cand_rows[]: its .routes mask against what the row already states of
the same thing on each route (tiearch, 2026-12-25). Reads the SOURCE TEXT:
  masks.py REPO [REV]
stated-by: `emit` = the LOCATE walk's own per-route text hook; `take` = the hand cells
of FINISH/RECOVER; `text` = the NEXT/BOUND payload fields that write the text (emit = the
DFA loop, emit_vm = the VM loop, start_max = the attempt loop, attempt_max = the VM)."""
import re, subprocess, sys
repo = sys.argv[1]; rev = sys.argv[2] if len(sys.argv) > 2 else 'HEAD'
src = subprocess.run(['git', '-C', repo, 'show', rev + ':src/gen/emit_dfa.c'],
                     capture_output=True, text=True, check=True).stdout
i = src.index('static const CandRow cand_rows[] = {')
body = src[i:src.index('\n#define CAND_NROWS', i)]
body = re.sub(r'/\*.*?\*/', ' ', body, flags=re.S)
body = re.sub(r'"(?:[^"\\]|\\.)*"', lambda m: m.group(0).replace('{', '(').replace('}', ')'), body)
rows, depth, start = [], 0, None
for k, c in enumerate(body):
    if c == '{':
        depth += 1
        if depth == 2: start = k
    elif c == '}':
        if depth == 2: rows.append(body[start:k + 1])
        depth -= 1
R = ('DFA', 'ATTEMPT', 'VM')
def cells(row, field):
    m = re.search(r'\.%s = \{' % field, row)
    if not m: return None
    d, j = 0, m.end() - 1
    for k in range(j, len(row)):
        d += (row[k] == '{') - (row[k] == '}')
        if d == 0: return frozenset(r for r in R if '[CAND_ROUTE_%s]' % r in row[j:k])
print('slot\trow\tmask\tstated\tby\tverdict')
tot = {}
for r in rows:
    name = re.search(r'\.c = \{ (?:\.name = )?"([^"]+)"', r).group(1)
    slot = re.search(r'\.slot = CAND_SLOT_(\w+)', r).group(1)
    mt = re.search(r'\.routes = ([^,]+),', r).group(1)
    mask = frozenset(R) if 'ALL' in mt else frozenset(x for x in R if 'CR_' + x in mt)
    st, by = None, '-'
    if slot == 'LOCATE': st, by = cells(r, 'emit'), 'emit'
    elif slot in ('FINISH', 'RECOVER'): st, by = cells(r, 'take'), 'take'
    elif slot == 'NEXT':
        st = set()
        if re.search(r'\.emit = pf_', r): st.add('DFA')
        if '.emit_vm = ' in r: st.add('VM')
        st, by = frozenset(st), 'text'
    elif slot == 'BOUND':
        st = set()
        if '.start_max = ' in r: st.add('ATTEMPT')
        if '.attempt_max = ' in r: st.add('VM')
        st, by = frozenset(st), 'text'
    v = 'all-routes' if len(mask) == 3 else 'not-stated' if st is None else \
        'same' if st == mask else 'DIFFERS'
    tot[v] = tot.get(v, 0) + 1
    f = lambda s: '-' if not s else '|'.join(x for x in R if x in s)
    print(slot, name, f(mask), f(st), by, v, sep='\t')
print('# rows', len(rows), tot, file=sys.stderr)
