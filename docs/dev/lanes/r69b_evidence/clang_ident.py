#!/usr/bin/env python3
"""clang_ident.py CC_ARGS DIR ARM_A ARM_B OUTDIR J: compile DIR/c/ARM/ID.c for both arms with CC -O2 -w -fPIC -c, disassemble
rx__search and rx_search (objdump -d --no-show-raw-insn, the ONLY functions the walk lives in) and compare their text
instruction for instruction (addresses dropped). Lane r69b. Prints one line per differing row and
`clang_ident: COMPLETE rows R equal E differ D missing M`."""
import os, re, shlex, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
cc, d, a, b, out, j = sys.argv[1:7]
ids = sorted(f[:-2] for f in os.listdir(os.path.join(d, 'c', a)) if f.endswith('.c'))
def body(arm, i):
    src = os.path.join(d, 'c', arm, i + '.c'); o = os.path.join(out, arm, i + '.o')
    if not os.path.exists(src): return None
    os.makedirs(os.path.dirname(o), exist_ok=True)
    subprocess.run(shlex.split(cc) + ['-O2', '-w', '-fPIC', '-c', '-I', os.path.dirname(src), '-o', o, src], check=True)
    t = subprocess.run(['objdump', '-d', '--no-show-raw-insn', o], capture_output=True, text=True).stdout
    keep, cur = [], None
    for l in t.split('\n'):
        m = re.match(r'^[0-9a-f]+ <_?(\w+)>:', l)
        if m: cur = m.group(1) if m.group(1) in ('rx__search', 'rx_search') else None; keep.append('<%s>' % cur); continue
        m = re.match(r'^\s*[0-9a-f]+:\s+(.*)$', l)
        if m and cur: keep.append(re.sub(r'\s+', ' ', m.group(1)))
    return keep
def one(i):
    x, y = body(a, i), body(b, i)
    return i, None if x is None or y is None else x == y
with ThreadPoolExecutor(int(j)) as ex:
    R = list(ex.map(one, ids))
for i, e in R:
    if e is False: print('DIFFER', i)
    if e is None: print('MISSING', i)
print('clang_ident: COMPLETE rows %d equal %d differ %d missing %d' % (len(R), sum(1 for _, e in R if e), sum(1 for _, e in R if e is False), sum(1 for _, e in R if e is None)))
