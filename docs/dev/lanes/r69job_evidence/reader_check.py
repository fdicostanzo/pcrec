#!/usr/bin/env python3
"""reader_check.py VERDICT69 FRESH69 TEXTS.tsv OUTDIR: the reader (verdict69.py) on the WHOLE population of the real run's cell shape,
with MADE-UP figures only (lane r69job). NO TIME IS READ OR MEASURED: TEXTS.tsv is the bundle's list of texts per row (the Mac's
compile-only --prep-only run wrote it), and every cycle figure below is a constant chosen here. It writes, per case, a TIMES file in
ptime.py's line format (`r67:ID ARM ROUND text units matches hash repeats flags cy ins jumps misses ns`; ROUND 0..15, placement
ROUND//4 % 4, the arms O N O2 as r67time_ptime.py writes them) for every (row, text of TEXTS.tsv, arm, round), runs the reader and
checks its output:
  all      N = 0.85 O everywhere, O2 = O: every row is read (`== c: 120 patterns`, `== table: 60`, `== five: 10`), the cells per
           text equal TEXTS.tsv's counts for the c rows, no cell over 1.10, no undecided cell, `VERDICT c=HOLDS`
  reach    the CONTROL: `all`, with ONE c row's N at 1.30 O on every natural text: that row's natural cells (and only they) are
           listed over 1.10 by id, and the verdict stays HOLDS (4 of 480 natural cells, under mark 3's 2 %); then TEN rows: all
           their cells listed and the stratum FAILS on mark 3 alone -- a planted loss reaches the listing and the verdict
  null     `all` with O2 = 1.05 O on every c cell: `VERDICT c=VOID` (the null over 3 %)
  match    `all` with ONE cell's N match hash changed: `VERDICT FAILS both` naming that cell
  short    `all` without one c row: `VERDICT VOID the patterns timed are not the patterns listed`
Prints one line per case and `reader_check: N of 5` ; exit 0 iff 5 of 5."""
import collections, os, re, subprocess, sys

V, FR, TX, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
pats = {}
for l in open(FR, encoding='latin-1'):
    f = l.rstrip('\n').split('\t')
    pats[f[0]] = f[5]
TX_ = {}
for l in open(TX, encoding='latin-1'):
    i, t = l.rstrip('\n').split('\t')
    TX_[i] = [os.path.basename(x) for x in t.split()]
NAT = ('prose', 'log', 'source', 'records')
C = sorted(i for i in pats if pats[i] in ('c1', 'c2', 'c3', 'c4'))
probe = C[0]


def times(path, n=lambda i, t: .85, o2=lambda i, t: 1.0, hash_of=lambda i, t, a: '00000000000000aa', drop=()):
    with open(path, 'w') as f:
        for k in range(16):
            for i in sorted(TX_):
                if i in drop:
                    continue
                for t in TX_[i]:
                    base = 2.0 if t != 'short' else 5000.0
                    for a, x in (('O', 1.0), ('N', n(i, t)), ('O2', o2(i, t))):
                        cy = base * x
                        f.write('r67:%s\t%s\t%d\t%s\t4096\t3\t%s\t10\t0\t%.4f\t5.0\t1.0\t0.01\t%.3f\n' % (i, a, k, t, hash_of(i, t, a), cy, cy / 3))


def run(name, **kw):
    p = os.path.join(OUT, name + '.times')
    times(p, **kw)
    o = subprocess.run([sys.executable, '-I', '-B', V, p, FR], capture_output=True, text=True).stdout
    open(os.path.join(OUT, name + '.verdict'), 'w').write(o)
    return o.rstrip('\n').split('\n')


ok = []
want_cells = collections.Counter(t.replace('.set', '') for i in C for t in TX_.get(i, []) if t != 'short')
o = run('all')
cp = next((x for x in o if x.startswith('  cells per text')), '')
got = dict(re.findall(r'(\w+) (\d+)', cp.replace('  cells per text', '')))
r1 = ('== c: 120 patterns' in '\n'.join(o) and '== table: 60 patterns' in '\n'.join(o) and '== five: 10 patterns' in '\n'.join(o)
      and all(int(got.get(t, 0)) == want_cells[t] for t in want_cells) and not any(re.match(r'\s+\d\.\d\d ', x) for x in o)
      and o[-1] == 'VERDICT c=HOLDS')
ok.append(r1); print('all    ', 'ok' if r1 else 'WRONG', '|', cp.strip(), '| c cells', sum(want_cells.values()), '|', o[-1])
o = run('reach', n=lambda i, t: 1.30 if (i == probe and t in NAT) else .85)
lst = [x for x in o if re.match(r'\s+1\.30 ', x)]
# one row is 4 of 480 natural cells (0.8 %, under mark 3's 2 %): listed by id, and the verdict stays HOLDS, as the rule reads it
r2 = (len(lst) == sum(t in NAT for t in TX_[probe]) and all((' %s ' % probe) in x for x in lst) and o[-1] == 'VERDICT c=HOLDS')
o2 = run('reach10', n=lambda i, t: 1.30 if (i in C[:10] and t in NAT) else .85)
l2 = [x for x in o2 if re.match(r'\s+1\.30 ', x)]
# ten rows: 40 of 480 natural cells (8.3 %): all listed, the stratum FAILS by mark 3 alone
r2 = r2 and len(l2) == sum(t in NAT for i in C[:10] for t in TX_[i]) and o2[-1] == 'VERDICT c=FAILS' and any(x.endswith('marks yes yes NO') for x in o2)
ok.append(r2); print('reach  ', 'ok' if r2 else 'WRONG', '| 1 planted row', probe, 'listed', len(lst), 'cells,', o[-1], '| 10 planted rows listed', len(l2), 'cells,', o2[-1])
o = run('null', o2=lambda i, t: 1.05 if i in C else 1.0)
r3 = o[-1] == 'VERDICT c=VOID'
ok.append(r3); print('null   ', 'ok' if r3 else 'WRONG', '|', o[-1])
o = run('match', hash_of=lambda i, t, a: '00000000000000bb' if (i == probe and t == 'prose' and a == 'N') else '00000000000000aa')
r4 = o[-1].startswith('VERDICT FAILS both') and ('%s/prose' % probe) in o[-1]
ok.append(r4); print('match  ', 'ok' if r4 else 'WRONG', '|', o[-1][:100])
o = run('short', drop=(C[-1],))
r5 = o[-1].startswith('VERDICT VOID the patterns timed are not the patterns listed')
ok.append(r5); print('short  ', 'ok' if r5 else 'WRONG', '|', o[-1])
print('reader_check: %d of %d' % (sum(ok), len(ok)))
sys.exit(0 if all(ok) else 1)
