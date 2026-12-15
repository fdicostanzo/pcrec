#!/usr/bin/env python3
"""flipspike population check: every census pattern whose default has the handoff shape xform.py edits;
variants a (default), d (deny), plus VARIANTS; instructions:u (deterministic) on rare/dense/lit; answers compared.
usage: pop.py OUT.tsv VARIANTS"""
import sys, os, re, json, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/var/tmp/pcrec-pcrec/scratch/flipspike')
D = '/var/tmp/pcrec-pcrec/scratch/flipspike'; M = '/var/tmp/pcrec-pcrec/scratch/fliploss1/m_all'
U = json.load(open(M + '/../U.json'))
VS = sys.argv[2].split(',')
import importlib.util
spec = importlib.util.spec_from_file_location('spike_mod', D + '/spike_lib.py'); sp = importlib.util.module_from_spec(spec); spec.loader.exec_module(sp)
def one(h):
    src = open(f'{M}/{h}a.c').read()
    if 'landmark_position = ({ const void *rx_mf1_q = subject_length > scan_position ? memchr(' not in src or 'size_t handoff_position = ({' not in src or 'forward_prime_row *' not in src: return []
    rows = []
    exes = {v: sp.build(h, v) for v in ['a', 'd'] + VS}
    if not all(exes.values()): return [[h, 'BUILD', '', '', '']]
    for nm in ('rare', 'dense', 'lit'):
        s = sp.subj(h, nm); base = None
        for v, exe in exes.items():
            ans = subprocess.run(['timeout', '60', exe, s, '1'], capture_output=True, text=True).stdout.strip()
            r = subprocess.run(['perf', 'stat', '-x,', '-e', 'instructions:u', exe, s, '3'], capture_output=True, text=True)
            m = re.search(r'^(\d+),,instructions', r.stderr, re.M)
            if v == 'a': base = ans
            rows.append([h, nm, v, m.group(1) if m else '0', 'same' if ans == base else 'DIFF(%s|%s)' % (ans, base)])
    return rows
hs = list(U.keys())
with ThreadPoolExecutor(6) as ex, open(sys.argv[1], 'w') as w:
    for rows in ex.map(one, hs):
        for r in rows: w.write('\t'.join(map(str, r)) + '\n')
        w.flush()
