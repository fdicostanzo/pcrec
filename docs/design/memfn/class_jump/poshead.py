"""poshead.py [--regimes R,..] [--min-rounds N] TIMEFILE... -- R-11's POS-HEAD reading (class_jump.md §2.6a) from a
`time.sh ... poshead` batch (two rounds). Exit 1 on a missing, blank or failed arm or a round missing (the manifest).

The rules: R-11's own text made mechanical, with decide.py's VALUE / FLOOR / LOSS-TIE-WIN rules unchanged. Fixed
before the Zen 4 (L0) data; the Mac batch (out/poshead_g16_{1,2}.txt) PRECEDED them and is directional only.
  VALUE   the mean of the two rounds' medians.  FLOOR  max(0.15, the A/A deviation |bfaa / bf - 1| over every cell and
          regime). A ratio > 1 + FLOOR is a LOSS, < 1 - FLOOR a WIN, else a tie.
  ROWS    the POS-HEAD row per spelling (range `bp`, table `bpt`) against: J-front in the same spelling (`bf`, `bft`),
          A (`a`), and today (`dflt`: A at \\d{16..32}, D-hors at \\d{64} and [0-9a-f]{32}).
  Q-2     MOOT iff, in some spelling, the POS-HEAD row reads no LOSS against A in exactk and solid at every \\d cell.
  COST    the POS-HEAD row against J-front (same spelling) in rand, eng, dlog, nearmiss: the worst ratio per cell.
  WINS    R-11's "wins every regime": in some spelling, no LOSS against today in any regime at any cell, and no LOSS
          against J-front. Otherwise the LOSING (cell, regime, reference) triples are printed.
"""
import re
import statistics
import sys

LINE = re.compile(r'^(\d+) (\S+) (\S+) (\S+) (\S+)\s+([\d.]+) ns/B \(min ([\d.]+) max ([\d.]+)\) matches (\d+)')
BAD = re.compile(r'^(\d+) \S+ (\S+) (\S+) (MISSING|\S+ FAILED)')
CELLS = ['d16', 'd20', 'd32', 'd64', 'h32']
REGIMES = ['rand', 'eng', 'dlog', 'hitdense', 'nearmiss', 'exactk', 'solid']
ARMS = 'a dflt b bt bf bft bfaa bp bpt'.split()
args = sys.argv[1:]
files, MINR = [], 2
while args:
    x = args.pop(0)
    if x == '--regimes':
        REGIMES = args.pop(0).split(',')
    elif x == '--min-rounds':
        MINR = int(args.pop(0))
    else:
        files.append(x)
raw, bad = {}, []
for f in files:
    for ln in open(f):
        m = LINE.match(ln)
        if m:
            rnd, _, cell, arm, mode, v, _, _, mt = m.groups()
            raw.setdefault((cell, mode, arm), {})[int(rnd)] = (float(v), int(mt))
        elif BAD.match(ln):
            bad.append(ln.strip())
rounds = sorted({r for v in raw.values() for r in v})
for c in CELLS:
    for m in REGIMES:
        for a in ARMS:
            v = raw.get((c, m, a), {})
            if sorted(v) != rounds or len(rounds) < MINR:
                bad.append('MANIFEST %s %s %s rounds %s of %s' % (c, m, a, sorted(v), rounds))
if bad:
    print('\n'.join(bad[:40]))
    print('poshead: %d manifest failures: NO DECISION' % len(bad))
    sys.exit(1)
if MINR < 2:
    print('poshead: REHEARSAL manifest complete (%d arm-cells, rounds %s); no decision read' % (len(raw), rounds))
    sys.exit(0)
val = {k: statistics.mean(x for x, _ in v.values()) for k, v in raw.items()}
mism = sorted({(c, m) for (c, m, _) in raw if len({mt for (c2, m2, _), v in raw.items() if (c2, m2) == (c, m)
                                                    for _, mt in v.values()}) != 1})
aa = max(abs(val[(c, m, 'bfaa')] / val[(c, m, 'bf')] - 1) for c in CELLS for m in REGIMES)
FLOOR = max(0.15, aa)
print('# poshead.py: rounds %s, cells %s; A/A max deviation %.3f; FLOOR %.3f; match-count disagreements %d'
      % (rounds, ' '.join(CELLS), aa, FLOOR, len(mism)))
if mism:
    print('MATCH COUNTS DISAGREE: %s' % mism)
    sys.exit(1)


def r(c, m, a, ref):
    return val[(c, m, a)] / val[(c, m, ref)]


def mark(x):
    return '+' if x < 1 - FLOOR else '-' if x > 1 + FLOOR else ''


losing = {}
for sp, row, jf in (('range', 'bp', 'bf'), ('table', 'bpt', 'bft')):
    losing[sp] = []
    for ref in (jf, 'a', 'dflt'):
        print('\n## %s spelling: %s / %s  (+ WIN, - LOSS)' % (sp, row, ref))
        for c in CELLS:
            xs = [(m, r(c, m, row, ref)) for m in REGIMES]
            print('  %-4s ' % c + ' '.join('%s %.2f%s' % (m[:5], x, mark(x)) for m, x in xs))
            if ref != 'a':
                losing[sp] += [(c, m, ref, round(x, 2)) for m, x in xs if x > 1 + FLOOR]
print('\n## Q-2 (POS-HEAD vs A in exactk / solid at \\d)')
moot = False
for sp, row in (('range', 'bp'), ('table', 'bpt')):
    ls = [(c, m, round(r(c, m, row, 'a'), 2)) for c in CELLS if c[0] == 'd' for m in ('exactk', 'solid')
          if m in REGIMES and r(c, m, row, 'a') > 1 + FLOOR]
    moot = moot or not ls
    print('  %-5s %s' % (sp, 'no LOSS' if not ls else 'LOSS at ' + ' '.join('%s/%s %.2f' % x for x in ls)))
print('  Q-2: %s' % ('MOOT (POS-HEAD removes the \\d pass-regime LOSS)' if moot else 'NOT MOOT (the \\d pass-regime LOSS remains)'))
print('\n## COST against J-front (worst of rand, eng, dlog, nearmiss)')
for sp, row, jf in (('range', 'bp', 'bf'), ('table', 'bpt', 'bft')):
    print('  %-5s ' % sp + '  '.join('%s %.2f' % (c, max(r(c, m, row, jf) for m in ('rand', 'eng', 'dlog', 'nearmiss')
                                                           if m in REGIMES)) for c in CELLS))
print('\n## WINS (R-11: no LOSS against today and none against J-front, every cell and regime)')
for sp in ('range', 'table'):
    print('  %-5s %s' % (sp, 'WINS EVERY REGIME' if not losing[sp] else 'loses: ' + ' '.join('%s/%s vs %s %.2f' % x for x in losing[sp])))
print('POSHEAD: %s' % ('WINS in ' + ' '.join(sp for sp in losing if not losing[sp]) if any(not v for v in losing.values())
                       else 'does NOT win every regime'))
