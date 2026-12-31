#!/usr/bin/env python3
"""vmtwin: the corpus blocks a default move took off the VM. Every block of the corpus (run.sh --dump, the runner's own
parse) compiled by an OLD and a NEW compiler with the block's own directives; the word is the engine that runs the search (RX_ENGINE, RX_VM_SEARCH).
  python3 -I movers.py TREE OLD_PCREC NEW_PCREC [JOBS] > movers.tsv      file:line, old engine, new engine, pattern"""
import glob, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
T, OLD, NEW = sys.argv[1:4]
J = int(sys.argv[4]) if len(sys.argv) > 4 else 6
files = [f for f in sorted(glob.glob(T + '/tests/**/*.rxt', recursive=True))
         if not re.search(r'/known_fail/|/findings/(adversarial|witness|golden)/', f)]


def dump(f):
    r = subprocess.run(['bash', T + '/tests/harness/run.sh', '--dump', f], capture_output=True, env=dict(os.environ, PCREC=NEW))
    return [l.split(b'\t') for l in r.stdout.splitlines() if l.startswith(b'block\t')]


def unesc(b):
    return re.sub(rb'\\(x[0-9a-f]{2}|.)', lambda m: {b't': b'\t', b'n': b'\n', b'r': b'\r', b'\\': b'\\'}.get(m[1]) or bytes([int(m[1][1:], 16)]), b)


def engine(exe, c, d):
    out = os.path.join(d, 'g.c')
    _, _, _, _, _, pat, flags, feat, _, enc, eng, sb, fb, perr = c[:14]
    a = [exe, '-p', 'rx', '-o', out]
    a += ['-i'] * (b'i' in flags) + ['--ucp'] * (b'u' in flags)
    for k, v in ((b'--features=', b''), (b'--encoding=', enc), (b'--engine=', eng), (b'--step-budget=', sb), (b'--backtrack-frames=', fb)):
        if v:
            a.append(k + v)
    if feat:
        a += ['--features', feat]
    r = subprocess.run(a + ['--pattern', unesc(pat)], capture_output=True)
    if r.returncode:
        return 'refused'
    s = open(out, encoding='latin-1').read()
    m = re.search(r'^#define RX_ENGINE "(.*)"$', s, re.M)
    v = re.search(r'^#define RX_VM_SEARCH +"(.*)"$', s, re.M)
    return 'dfa' if m[1] == 'dfa' or v and v[1] == 'dfa' else 'vm'


def one(c):
    if len(c) > 13 and c[13]:
        return None
    with tempfile.TemporaryDirectory(dir=os.environ['TMPDIR']) as d:
        return c, engine(OLD, c, d), engine(NEW, c, d)


with ThreadPoolExecutor(J) as ex:
    blocks = [b for bs in ex.map(dump, files) for b in bs]
    n = {}
    for r in ex.map(one, blocks):
        if r:
            c, o, w = r
            n[o, w] = n.get((o, w), 0) + 1
            if o != w:
                print(os.path.relpath(c[1].decode(), T) + ':' + c[2].decode(), o, w, c[5].decode('latin-1'), sep='\t')
print('#', len(blocks), 'blocks;', ' '.join('%s->%s %d' % (*k, v) for k, v in sorted(n.items())))
