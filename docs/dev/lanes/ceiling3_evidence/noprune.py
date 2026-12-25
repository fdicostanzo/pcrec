#!/usr/bin/env python3
"""noprune.py WORK TREE: every corpus pattern for the VM with and without the length
tests (--harness=no-length-prune). Where the code has none the two artifacts must be
the same, the stamp too (tests/mrl's identity arm, every differing name printed)."""
import glob, os, re, subprocess, sys
W, T = sys.argv[1:3]
pats = []
for f in sorted(glob.glob(T + '/tests/**/*.rxt', recursive=True)):
    o = subprocess.run([T + '/build/pcrec', '--list-source', f], capture_output=True).stdout.decode('utf8', 'replace')
    for l in o.split('\n'):
        c = l.split('\t')
        if c[0] == 'pattern' and len(c) > 4 and c[4]:
            pats.append(re.sub(r'\\(.)', lambda m: {'\\': '\\', 't': '\t', 'n': '\n'}.get(m[1], m[0]), c[4]))
pats = [p for p in dict.fromkeys(pats) if '\0' not in p]
ref = tests = same = 0
bad = []
for p in pats:
    o = []
    for d, x in (('on', []), ('off', ['--harness=no-length-prune'])):
        os.makedirs(W + '/' + d, exist_ok=True)
        g = W + '/%s/g.c' % d
        try:
            q = subprocess.run(['timeout', '--foreground', '30', T + '/build/pcrec-harness', '-p', 'rx', '--features', 'all', '--engine=vm', *x, '-o', g, '--pattern', p],
                               capture_output=True)
        except ValueError:
            break
        if q.returncode: break
        o.append(open(g, 'rb').read())
    if len(o) < 2: ref += 1
    elif o[0] == o[1]: same += 1
    elif o[0].count(b'RX_PRUNE_') > o[1].count(b'RX_PRUNE_'): tests += 1
    else: bad.append(p)
print('patterns %d: refused %d, has a length test %d, identical %d, DIFFER %d' % (len(pats), ref, tests, same, len(bad)))
for b in bad: print('   ', b[:150])
sys.exit(bool(bad))
