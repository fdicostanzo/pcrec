#!/usr/bin/env python3
"""fliploss1 census: compile every lookaround pattern of a list-source TSV under
default and -fno-long-lookaround-dfa; record engine stamps and search shape.
usage: census.py PCREC all.tsv outdir"""
import sys, subprocess, os, re, hashlib
from concurrent.futures import ThreadPoolExecutor
P, tsv, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
rows = {}
for ln in open(tsv, encoding='utf8', errors='replace'):
    c = ln.rstrip('\n').split('\t')
    if len(c) < 11: continue
    pat, flags, feat, enc = c[5], c[6], c[7], c[9]
    if not re.search(r'\(\?(<[=!*]|[=!])', pat): continue
    rows.setdefault((pat, flags, enc), c[0].split('/tests/')[-1] + ':' + c[2])
def comp(key, deny):
    pat, flags, enc = key
    h = hashlib.md5(repr(key).encode()).hexdigest()[:10]
    o = f'{out}/{h}{"d" if deny else "a"}.c'
    cmd = [P, '--features', 'all', '-p', 'rx', '--emit-main', '-o', o, '--pattern-esc', '--pattern', '"' + pat + '"']
    if 'i' in flags: cmd.append('-i')
    if enc: cmd += ['-e', enc]
    if deny: cmd.append('-fno-long-lookaround-dfa')
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return h, None
    if r.returncode: return h, None
    return h, o
def one(item):
    key, src = item
    h, a = comp(key, False); _, d = comp(key, True)
    return key, src, h, a, d
def eng(path):
    if not path: return 'ERR'
    t = open(path, errors='replace').read(20000)
    m = re.search(r'#define RX_ENGINE "(\w+)"', t)
    return m.group(1) if m else '?'
with ThreadPoolExecutor(12) as ex, open(out + '/census.tsv', 'w') as w:
    for key, src, h, a, d in ex.map(one, rows.items()):
        w.write('\t'.join([h, src, eng(a), eng(d), key[1], key[2], key[0]]) + '\n')
