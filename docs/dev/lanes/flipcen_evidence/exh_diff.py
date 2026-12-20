#!/usr/bin/env python3
"""flipcen: exhaustive short-subject differential, A (today) vs hand-edited B2, per cell pattern.
usage: exh_diff.py OUTDIR cells.tsv   (reads OUTDIR/<name>A.c, <name>B2.c from hand_cells.py; max length 6, alphabet = pattern bytes + '#')"""
import sys, os, re, itertools, subprocess
OUT, CELLS = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
INC = '/home/pcrec/projects/pcrec/worktrees/flipcen/lib'
for ln in open(CELLS):
    if not ln.strip() or ln.startswith('#'): continue
    name, pat, enc = (ln.rstrip('\n').split('\t') + [''])[:3]
    cb = f'{OUT}/{name}B2.c'
    if not os.path.exists(cb): print(name, 'no B2 (no LC stated)'); continue
    p = re.sub(r'\\\\[dwsDWS]', '', pat); p = re.sub(r'\(\?[<=!*]+', '', p); p = re.sub(r'\(\?[a-zA-Z-]*[:)]', '', p); p = re.sub(r'\{[^}]*\}', '', p)
    alpha = sorted(set(re.findall(r'[A-Za-z0-9:]', p)))[:5] + ['#']
    if '\\\\d' in pat: alpha = (alpha[:3] + ['5', '#'])
    L = 6 if len(alpha) <= 6 else 5
    if '\\d' in pat: alpha = ['a', 'b', '5', 'c']; L = 9   # the run needs 4 digits + c after the lookbehind
    subs = [''.join(t) for n in range(0, L + 1) for t in itertools.product(alpha, repeat=n)]
    sf = f'{OUT}/{name}.exh'; open(sf, 'w').write('\n'.join(subs) + '\n')
    outs = []
    for tag in ('A', 'B2'):
        c = f'{OUT}/{name}{tag}.c'
        drv = open(HERE + '/exh_driver.c').read().replace('PFX.h', f'{name}A.h')
        dp = f'{OUT}/{name}{tag}_exh.c'; open(dp, 'w').write(drv)
        exe = f'{OUT}/{name}{tag}_exh.exe'
        r = subprocess.run(['gcc', '-O1', '-w', '-std=gnu11', '-I' + INC, '-I' + OUT, '-o', exe, c, dp], capture_output=True, text=True)
        if r.returncode: print(name, 'CC FAIL', r.stderr[-200:]); break
        outs.append(subprocess.run([exe, sf], capture_output=True, text=True, timeout=300).stdout)
    else:
        print(name, pat, 'subjects', len(subs), 'alpha', ''.join(alpha), 'IDENTICAL' if outs[0] == outs[1] else 'DIFFERENT', 'matches-in-A', outs[0].count(','))
