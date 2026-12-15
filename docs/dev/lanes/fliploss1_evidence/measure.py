#!/usr/bin/env python3
"""fliploss1 (b): per-pattern instructions:u, default vs -fno-long-lookaround-dfa,
on a dense and a rare subject.  usage: measure.py PCREC census.tsv|patterns.tsv outdir [select-file]
census rows: h src eng_a eng_d flags enc pattern  (only dfa->vm rows measured)"""
import sys, os, re, subprocess, random
from concurrent.futures import ThreadPoolExecutor
P, tsv, out = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(out, exist_ok=True)
def mk_subjects(pat, h):
    p = re.sub(r'\\\\.', lambda m: ('1' if m.group(0)[-1] in 'dwWD' else ''), pat)
    p = re.sub(r'\{[^}]*\}', '', p); p = re.sub(r'\(\?[<=!*:a-zA-Z-]*', '', p)
    alpha = sorted(set(re.findall(r'[A-Za-z0-9]', p)))[:8] or ['a']
    rnd = random.Random(h); N = 200000
    fill = [c for c in 'qzjkvwxyp' if c not in alpha] or ['~']
    dense = ''.join(rnd.choice(alpha + [' ']) for _ in range(N))
    rare = ''.join(rnd.choice(alpha) if rnd.random() < 1/256 else rnd.choice(fill) for _ in range(N))
    for nm, s in (('dense', dense), ('rare', rare)):
        open(f'{out}/{h}.{nm}', 'w').write(s)
def build(h, pat, flags, enc, deny):
    tag = 'd' if deny else 'a'
    c = f'{out}/{h}{tag}.c'; exe = f'{out}/{h}{tag}.exe'
    cmd = [P, '--features', 'all', '-p', 'rx', '-o', c, '--pattern-esc', '--pattern', '"' + pat + '"']
    if 'i' in flags: cmd.append('-i')
    if enc: cmd += ['-e', enc]
    if deny: cmd.append('-fno-long-lookaround-dfa')
    if subprocess.run(cmd, capture_output=True, timeout=60).returncode: return None
    drv = open(HERE + '/driver.c').read().replace('PFX.h', f'{h}{tag}.h')
    open(f'{out}/{h}{tag}_drv.c', 'w').write(drv)
    r = subprocess.run(['gcc', '-O2', '-w', '-std=gnu11', '-I' + os.path.dirname(P) + '/../lib', '-o', exe, c, f'{out}/{h}{tag}_drv.c'], capture_output=True, timeout=120)
    return exe if r.returncode == 0 else None
def instr(exe, subj):
    r = subprocess.run(['taskset', '-c', '7', 'perf', 'stat', '-x,', '-e', 'instructions:u', exe, subj, '3'] + ([os.environ['CHUNK']] if os.environ.get('CHUNK') else []), capture_output=True, text=True, timeout=120)
    m = re.search(r'^(\d+),,instructions', r.stderr, re.M)
    return (int(m.group(1)), r.stdout.strip()) if m else (None, r.stdout.strip())
def one(row):
    h, src, ea, ed, flags, enc, pat = row
    mk_subjects(pat, h)
    a = build(h, pat, flags, enc, False); d = build(h, pat, flags, enc, True)
    if not (a and d): return [h, src, 'BUILDFAIL', '', '', '', '', pat]
    res = []
    for nm in ('dense', 'rare'):
        ia, oa = instr(a, f'{out}/{h}.{nm}'); idd, od = instr(d, f'{out}/{h}.{nm}')
        res += [ia, idd, 'same' if oa == od else f'DIFF({oa}|{od})', oa]
    return [h, src, res[0], res[1], res[2], res[4], res[5], res[6], res[3], res[7], pat]
rows = [l.rstrip('\n').split('\t') for l in open(tsv)]
rows = [r for r in rows if len(r) >= 7 and r[2] == 'dfa' and r[3] == 'vm']
sel = set(open(sys.argv[4]).read().split()) if len(sys.argv) > 4 else None
if sel: rows = [r for r in rows if r[0] in sel]
with ThreadPoolExecutor(6) as ex, open(out + '/measure.tsv', 'w') as w:
    for r in ex.map(one, rows):
        w.write('\t'.join(map(str, r)) + '\n'); w.flush()
