#!/usr/bin/env python3
"""census.py WORK OLD NEW [option..]: every corpus pattern compiled by two built
trees, default engine and --engine=vm. Prints the patterns whose stamp differs
(old new; 0 is no limit) and those of which any other byte does. PROCS (1)."""
import glob, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
W, old, new, extra = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
P = int(os.environ.get('PROCS', '1'))
pats = []
for f in sorted(glob.glob(new + '/tests/**/*.rxt', recursive=True)):
    o = subprocess.run([new + '/build/pcrec', '--list-source', f], capture_output=True).stdout.decode('utf8', 'replace')
    for l in o.split('\n'):
        c = l.split('\t')
        if c[0] == 'pattern' and len(c) > 4 and c[4]:
            pats.append(re.sub(r'\\(.)', lambda m: {'\\': '\\', 't': '\t', 'n': '\n'}.get(m[1], m[0]), c[4]))
pats = [p for p in dict.fromkeys(pats) if '\0' not in p]
rx = re.compile(rb'\.subject_ceiling = (-?\d+)')
exe = '/build/pcrec-harness' if any(x.startswith('--harness') for x in extra) else '/build/pcrec'
def one(lane, p, eng):
    r = []
    for k, t in enumerate((old, new)):
        d = '%s/c%d_%d' % (W, lane, k)
        os.makedirs(d, exist_ok=True)
        q = subprocess.run(['timeout', '--foreground', '60', t + exe, '-p', 'rx', '--features', 'all', *eng, *extra,
                            '-o', 'x.c', '--pattern', p], capture_output=True, cwd=d)
        b = open(d + '/x.c', 'rb').read() if q.returncode == 0 else b'%d ' % q.returncode + q.stderr
        m = rx.search(b)
        r.append((int(m[1]) if m else None, rx.sub(b'', b)))
    return p, eng, r
jobs = [(p, e) for p in pats for e in ([], ['--engine=vm'])]
def lane(k): return [one(k, *j) for j in jobs[k::P]]
up = down = other = both = 0
with ThreadPoolExecutor(P) as ex:
    for p, eng, ((a, x), (b, y)) in (z for l in ex.map(lane, range(P)) for z in l):
        both += a is not None
        if a != b:
            print('STAMP', a, b, 'vm' if eng else 'auto', p[:200])
            u, w = a or 1 << 60, b or 1 << 60
            up += w > u
            down += w < u
        if x != y:
            other += 1
            print('OTHER', 'vm' if eng else 'auto', p[:200])
print('patterns %d, compiles %d, compiled %d: stamps up %d, down %d, other bytes %d' % (len(pats), len(jobs), both, up, down, other))
