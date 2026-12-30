#!/usr/bin/env python3
"""The rule, tested on patterns it was not found on: the collapse FORCED on small patterns.
heldout.py WORKTREE OUT.tsv.  Arms: collapsed, exact (the exact filter), nopf.  All --engine=vm."""
import sys, os, re, subprocess, concurrent.futures as cf
W, OUT = sys.argv[1:3]
E = os.path.dirname(os.path.abspath(__file__))
S = '/var/tmp/pcrec-pcrec/scratch/k279/h'
ARMS = {'collapsed': ['-fprefilter', '-fprefilter-collapse'], 'exact': ['-fprefilter', '-fno-prefilter-collapse'], 'nopf': ['-fno-prefilter']}
# pattern, predicted cliff on many matches (M), on the hurting text (H), match unit, hurt (unit, tail)
P = [
 (r'x\d{1,8};',               0, 0, 'x12; ',        ('7', ';', 'x')),
 (r'"[^"]{0,40}"',            0, 0, '"ab" ',        ('a', '"', '"')),
 (r'@[a-z]{1,8};',            0, 0, '@ab; ',        ('a', ';', '@')),
 (r'<[^<>]{1,30}>',           0, 0, '<ab> ',        ('a', '>', '<')),
 (r'#[0-9a-f]{6}\b',          0, 0, '#00ff00 ',     ('0', '', '#')),
 (r'<.{0,40}>',               1, 1, '<ab> ',        ('<a', '>', '')),
 (r'k[a-z ]{1,20}end',        1, 1, 'kab end ',     ('k ', 'end', '')),
 (r'(?:\d{1,3};){2}',         1, 1, '12;34; ',      ('1', ';', '')),
 (r'[a-z]{2,8}@',             0, 1, 'abc@ ',        ('a', '@', '')),
 (r'(?:ab,){1,5}c',           0, 0, 'ab,c ',        ('ab,', 'c', '')),
 (r'=[^;]{0,16};',            0, 0, '=v; ',         ('v', ';', '=')),
 (r'id=\d{4,10}&',            0, 0, 'id=12345& ',   ('1', '&', 'id=')),
 (r'[A-Z][a-z ]{0,20}\.',     0, 0, 'Ab cd. ',      ('a ', '.', 'A')),
 (r'[A-Z][A-Za-z ]{0,20}\.',  0, 1, 'Ab cd. ',      ('A ', '.', '')),
 (r'\d{1,3}(?:\.\d{1,3}){3}', 1, 1, '10.0.0.1 ',    ('1.', '', '')),
 (r'(?:[a-z]{1,8}-){2}[0-9]', 0, 1, 'ab-cd-1 ',     ('a', '-1', '')),
]
def fill(unit, n, head='', tail=''):
    return head.encode() + unit.encode() * max(1, n // len(unit)) + tail.encode()
def instr(b, p):
    r = subprocess.run(['timeout', '20', 'perf', 'stat', '-x,', '-e', 'instructions:u', '--', b, p], capture_output=True)
    v = [l.split(b',')[0] for l in r.stderr.split(b'\n') if b'instructions' in l]
    return (None, 'rc%d' % r.returncode) if r.returncode else (int(v[0]), r.stdout.decode().strip())
def one(job):
    i, arm = job
    pat, pm, ph, m, (hu, ht, hh) = P[i]
    d = '%s/%d_%s' % (S, i, arm); os.makedirs(d, exist_ok=True)
    r = subprocess.run(['nice', 'timeout', '60', W+'/build/pcrec', '-p', 'rx', '--features', 'all', '--engine=vm', '-o', d+'/m.c']
                       + ARMS[arm] + ['--pattern', pat], capture_output=True)
    if r.returncode: return ['%s\t%s\tNOBUILD\t%s' % (pat, arm, r.stderr.decode().strip()[:150])]
    lang = re.findall(r'#define RX_VM_PREFILTER_LANG\s+"(.*)"', open(d+'/m.c').read())
    subprocess.run(['nice', 'gcc', '-O2', '-w', '-I'+d, '-o', d+'/p', E+'/driver.c', d+'/m.c'], check=True, timeout=200)
    open(d+'/empty', 'wb').close(); base = instr(d+'/p', d+'/empty')[0]
    out = []
    for n in (8000, 32000):
        for name, data in (('match', fill(m, n)), ('nomatch', fill('the quick brown fox. ', n)), ('hurt', fill(hu, n, hh, ht))):
            open(d+'/t', 'wb').write(data); v, res = instr(d+'/p', d+'/t')
            out.append('%s\t%s\t%s\t%d\t%d%d\t%s\t%s\t%s' % (pat, arm, name, n, pm, ph, (lang or ['-'])[0],
                       '-' if v is None else '%.1f' % ((v-base)/len(data)), res))
    return out
with cf.ThreadPoolExecutor(4) as ex, open(OUT, 'w') as o:
    for lines in ex.map(one, [(i, a) for i in range(len(P)) for a in ARMS]):
        o.write(''.join(l+'\n' for l in lines))
import collections
d = collections.defaultdict(dict); pred = {}
for l in open(OUT):
    f = l.rstrip('\n').split('\t')
    if f[2] == 'NOBUILD': print(l.strip()); continue
    d[(f[0], f[2])][(f[1], f[3])] = f[6]; pred[f[0]] = f[4]
print('pattern\ttext\tcollapsed_8k\tcollapsed_32k\texact_8k\texact_32k\tnopf_8k\tnopf_32k\tpredicted\tseen')
for (p, t), v in d.items():
    c = [v.get((a, n), '?') for a in ('collapsed', 'exact', 'nopf') for n in ('8000', '32000')]
    seen = 'cliff' if float(c[1]) > 2.5 * float(c[0]) and float(c[1]) > 50 else 'flat'
    want = {'match': pred[p][0], 'hurt': pred[p][1], 'nomatch': '0'}[t]
    print('\t'.join([p, t] + c + ['cliff' if want == '1' else 'flat', seen]))
