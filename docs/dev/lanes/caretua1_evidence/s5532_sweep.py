#!/usr/bin/env python3
"""s5532_sweep.py HARNESS OUT.c -- is the long-member line of sa_ctx_prev ever decisive? HARNESS is pcrec-harness built with
s5532_trace.diff (beside this file): it traces the line where the asker states a one-byte limit, and SA_PLANT in the
environment drops it. 1500 utf8 look-behind / \b / (?m)^ patterns, each compiled both ways."""
import subprocess, random, sys, os, collections, itertools
B, out = sys.argv[1], sys.argv[2]
atoms = ['a','b',',','\\n','\\x{7f}','\\x{80}','\\x{e9}','\\x{ff}','\\x{100}','\\x{2028}','\\x{10000}','k','s','\\w','\\W','\\s','\\S','\\d','\\D','\\h','\\v','.','\\N','\\p{L}','\\P{L}']
def body(r):
    k = r.randrange(8)
    n = r.choice([1,1,2,2,3])
    a = [r.choice(atoms) for _ in range(n)]
    cls = ''.join(x for x in a if x not in ('.','\\N')) or 'a'
    if k == 0: return '[%s]' % cls
    if k == 1: return '[^%s]' % cls
    if k == 2: return '|'.join(a)
    if k == 3: return a[0]
    if k == 4: return '(?>%s)' % '|'.join(a)
    if k == 5: return '(?i:%s)' % '|'.join(a)
    if k == 6: return '(?:%s){1}' % '|'.join(a)
    return '[a%s]' % cls
def cond(r):
    k = r.randrange(9)
    if k == 0: return '(?<!%s)' % body(r)
    if k == 1: return '\\b' 
    if k == 2: return '(?m:^)'
    if k == 3: return '\\B'
    if k == 4: return '(?=%s)' % body(r)
    if k == 5: return cond(r) + cond(r)
    return '(?<=%s)' % body(r)
r = random.Random(5532)
pats = ['(?:^|(?<=[a\\x{e9}]))x', '(?:^|(?<=a))x', '(?:^|\\b)x', '(?:^|(?m:^))x']
while len(pats) < 1500:
    pre = r.choice(['', '', '(*UCP)', '(?i)', '(*UCP)(?i)'])
    alt = r.choice(['(?:^|%s)x', '(?:^|%s)x', '(?:%s|^)x', '%sx|^y', '(?:^|%s%s)x'])
    pats.append(pre + alt.replace('%s', '{}').format(*[cond(r) for _ in range(alt.count('%s'))]))
tally = collections.Counter(); diffs = []; fnl = collections.Counter(); ok1 = 0
def run(p, plant):
    env = dict(os.environ); env.pop('SA_PLANT', None)
    if plant: env['SA_PLANT'] = '1'
    q = subprocess.run([B,'--features','all','-e','utf8','--harness=scan-choice','-p','rx','-o',out,'--pattern',p], capture_output=True, text=True, errors='replace', timeout=60, env=env)
    L = q.stderr.splitlines()
    return q.returncode, [l for l in L if l.startswith('SCANCHOICE')], [l for l in L if l.startswith('SATRACE')]
for p in pats:
    rc, sc, tr = run(p, False)
    rc2, sc2, tr2 = run(p, True)
    tally['refused' if rc else 'compiled'] += 1
    line = [l for l in tr if '\tline\t' in l]
    if line:
        tally['reaches the line, ' + ('refused' if rc else 'compiled')] += 1
        for l in line: fnl[l.split('\t')[2].rsplit(' ',1)[0]] += 1
    f1 = [l for l in tr if '\tfact\t' in l]; f2 = [l for l in tr2 if '\tfact\t' in l]
    if f1: tally['fact asked'] += 1
    if any('n=1 multi=0' in l for l in f1): ok1 += 1
    if rc2 != rc or sc != sc2 or f1 != f2: diffs.append((p, f1, f2))
print(dict(tally)); print('one-byte facts', ok1); print('line hits by fn/in/out', dict(fnl)); print('differences', len(diffs))
for d in diffs[:10]: print(d)
