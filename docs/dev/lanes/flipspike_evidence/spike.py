#!/usr/bin/env python3
"""flipspike: build default/deny/hand-edited variants, check answers, perf stat.
usage: spike.py OUTTSV h:variants,... [subjects]"""
import sys, os, re, subprocess, random
D = '/var/tmp/pcrec-pcrec/scratch/flipspike'; import os as _o; M = _o.environ.get('SPIKE_M', '/var/tmp/pcrec-pcrec/scratch/fliploss1/m_all')
INC = '/home/pcrec/projects/pcrec/lib'
def build(h, v):
    exe = f'{D}/b/{h}{v}.exe'
    if os.path.exists(exe): return exe
    os.makedirs(f'{D}/b', exist_ok=True)
    if v in ('a', 'd'): c = f'{M}/{h}{v}.c'; hh = f'{M}/{h}{v}.h'
    else:
        c = f'{D}/b/{h}{v}.c'; hh = f'{M}/{h}a.h'
        tool = {'C': 'cform.py', 'R': 'rmemchr.py'}.get(v)
        r = subprocess.run(['python3', '-I', f'{D}/{tool}', f'{M}/{h}a.c', c] if tool else ['python3', '-I', f'{D}/xform.py', f'{M}/{h}a.c', c, v], capture_output=True, text=True)
        if r.returncode: print('XFORM FAIL', h, v, r.stderr[-300:]); return None
        open(f'{D}/b/{h}{v}.log', 'w').write(r.stderr)
    drv = open(f'{D}/driver.c').read().replace('PFX.h', hh)
    open(f'{D}/b/{h}{v}_drv.c', 'w').write(drv)
    r = subprocess.run(['gcc', '-O2', '-w', '-std=gnu11', '-I' + INC, '-I' + M, '-o', exe, c, f'{D}/b/{h}{v}_drv.c'], capture_output=True, text=True)
    if r.returncode: print('CC FAIL', h, v, r.stderr[-500:]); return None
    return exe
def subj(h, nm):
    p = f'{M}/{h}.{nm}'
    if nm != 'lit' or os.path.exists(f'{D}/subj/{h}.lit'): return p if nm != 'lit' else f'{D}/subj/{h}.lit'
    os.makedirs(f'{D}/subj', exist_ok=True)
    pat = open(f'{M}/{h}a.c').readline()
    pat = re.search(r'Pattern: (.*) \*/', pat).group(1)
    alpha = sorted(set(re.findall(r'[a-z0-9]', re.sub(r'\\[a-zA-Z]|\(\?[a-zA-Z]*|\{[^}]*\}', '', pat)))) or ['a']
    rnd = random.Random(h); s = ''.join(rnd.choice(alpha + [' ']) for _ in range(200000))
    open(f'{D}/subj/{h}.lit', 'w').write(s); return f'{D}/subj/{h}.lit'
def run(exe, sub):
    a = subprocess.run(['timeout', '60', exe, sub, '1'], capture_output=True, text=True).stdout.strip()
    r = subprocess.run(['timeout', '300', 'taskset', '-c', '7', 'perf', 'stat', '-r', '5', '-x,', '-e', 'instructions:u,cycles:u', exe, sub, '3'], capture_output=True, text=True)
    d = {}
    for m in re.finditer(r'^([\d.]+),,(instructions|cycles):u,([\d.]+)%', r.stderr, re.M): d[m.group(2)] = (float(m.group(1)), float(m.group(3)))
    return a, d
out = open(sys.argv[1], 'a')
subs = sys.argv[3].split(',') if len(sys.argv) > 3 else ['rare', 'dense', 'lit']
for item in sys.argv[2].split(';'):
    h, vs = item.split(':'); vs = ['a', 'd'] + [v for v in vs.split(',') if v]
    for nm in subs:
        sp = subj(h, nm); base = None
        for v in vs:
            exe = build(h, v)
            if not exe: continue
            ans, d = run(exe, sp)
            if v == 'a': base = ans
            ok = 'same' if ans == base else f'DIFF({ans}|{base})'
            row = [h, nm, v, int(d.get('instructions', (0, 0))[0]), int(d.get('cycles', (0, 0))[0]), d.get('cycles', (0, 0))[1], ok, ans]
            out.write('\t'.join(map(str, row)) + '\n'); out.flush(); print(*row, flush=True)
