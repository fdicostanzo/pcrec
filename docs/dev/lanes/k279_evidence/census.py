#!/usr/bin/env python3
"""Which corpus and bench patterns ship a count-collapsed prefilter?  census.py WORKTREE BENCH OUT.tsv
Each distinct pattern, byte and utf8, --features all, default options.  4 workers."""
import subprocess, sys, glob, os, re, concurrent.futures as cf, threading
W, BENCH, OUT = sys.argv[1:4]
SCR = '/var/tmp/pcrec-pcrec/scratch/k279/c'
def unesc(s):
    T = {b'\\':b'\\', b't':b'\t', b'n':b'\n', b'r':b'\r'}
    return re.sub(rb'\\(x[0-9a-fA-F]{2}|.)', lambda m: bytes([int(m[1][1:],16)]) if m[1][:1]==b'x' and len(m[1])==3 else T.get(m[1], m[0]), s)
pats = {}   # (kind, pattern bytes) -> set of sources
def add(kind, p, src): pats.setdefault((kind, p), set()).add(src)
for f in sorted(glob.glob(W+'/tests/**/*.rxt', recursive=True) + glob.glob(W+'/examples/**/*.rxt', recursive=True)):
    r = subprocess.run([W+'/build/pcrec', '--list-source', f], capture_output=True, timeout=60)
    hdr = None
    for line in r.stdout.split(b'\n'):
        c = line.split(b'\t')
        if c[0] == b'#kind': hdr = c; continue
        if c[0] == b'pattern' and hdr: add('raw', unesc(c[hdr.index(b'pattern')]), 'corpus:'+os.path.relpath(f, W)+':'+c[1].decode())
for f in sorted(glob.glob(BENCH+'/*/patterns/*.rx')):
    add('raw', open(f,'rb').read().rstrip(b'\n'), 'bench:'+os.path.relpath(f, BENCH))
print('distinct', len(pats), 'corpus', sum(any(s.startswith('corpus') for s in v) for v in pats.values()),
      'bench', sum(any(s.startswith('bench') for s in v) for v in pats.values()), flush=True)
def one(job):
    (kind, p), enc = job
    n = threading.get_ident()
    out = '%s/%d.c' % (SCR, n)
    cmd = ['nice', 'timeout', '40', W+'/build/pcrec', '-p', 'rx', '--features', 'all', '-e', enc, '-o', out,
           '--pattern', p]
    if 0 in p: return (kind, p, enc, 'nul', {})
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode: return (kind, p, enc, 'rc%d' % r.returncode, {})
    t = open(out,'rb').read()
    d = {m.group(1).decode(): m.group(2).decode('latin1') for m in re.finditer(rb'#define RX_(VM_PREFILTER\w*|ENGINE\w*|VM_RESEED\w*|VM_START)\s+(.*)', t)}
    return (kind, p, enc, 'ok', d)
jobs = [(k, e) for k in pats for e in ('byte','utf8')]
with cf.ThreadPoolExecutor(4) as ex, open(OUT,'wb') as o:
    res = {}
    for kind, p, enc, st, d in ex.map(one, jobs):
        res[st] = res.get(st, 0) + 1
        if d.get('VM_PREFILTER_LANG') == '"count-collapsed"':
            o.write(b'\t'.join([enc.encode(), kind.encode(), p.replace(b'\t',b'\\t').replace(b'\n',b'\\n'),
                d.get('VM_PREFILTER_LANG_WHY','').encode(), ';'.join(sorted(pats[(kind,p)])[:3]).encode()])+b'\n')
    print(res)
