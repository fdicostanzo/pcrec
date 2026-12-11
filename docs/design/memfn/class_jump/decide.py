"""decide.py --counts COUNTS --w W [--regimes R,..] [--min-rounds N] TIMEFILE... -- class_jump.md rev 2's DECISIONS from a `time.sh ... rev2` batch
(two rounds), by rules written BEFORE the data ([r216 F27]; §4.2 states the same rules in prose). Exit 1 on a missing,
blank or failed arm (the manifest, [r216 F28]), on a round missing, or (with --counts) on counts that do not parse
(the 4 probe-hit keys rand/eng x d32/d64 and the 4 dlog histogram keys d32/d64/h32/w40); exit 0 otherwise, the decisions printed.

The rules (each a fixed reading of the raw lines; nothing here is tuned to a result):
  VALUE      a (cell, regime, arm)'s ns/B is the MEAN of its two rounds' medians; its spread |r2/r1 - 1| is printed.
  FLOOR      max(0.15 (c6_rule.md FLOOR_MIN), the largest A/A deviation |J-front_aa / J-front - 1| over every cell
             and regime, the largest round spread of any value the decision reads). A ratio > 1 + FLOOR is a LOSS,
             < 1 - FLOOR a WIN, else a TIE.
  Q-1        (the scalar spelling default) per spelling column (range: b bf bu; table: bt bft but), at the ADMITTED cells
             (h32, w40: today = dflt), the row whose WORST ratio to today over every regime is least (minimax). The
             same minimax at the \\d cells (today = a) is printed for U4.
  Q-2        at the \\d cells, Q-1's range row against a (today) in exactk and solid: LOSS / TIE / WIN.
  ARM 4      every arm-4 row (b4h2 b4h4 c4ah2 c4ah4 c4ch2 c4ch4 c4avh4 c4cvh4; `t` forms at h32/w40) against Q-1's
             winner IN THE SAME SPELLING (bf at \\d, bft at h32/w40 when J-front wins: [r216 F6]), per regime.
  K_MIN      (JUMP_V_K_MIN, MEASURED) per row: the smallest \\d cell K at which the row reads no LOSS in any regime and at
             least one WIN (D147), with every larger K the same; `none` if no K qualifies.
  DERIVED    (R-5 / [r216 F7]) c_s = T(J*, solid, d1000) / ((K - 1) bytes per match); c_b = T(b4, solid, d1000) /
             (ceil((K - 1) / W) blocks per match); F = (T(b4b) - T(b)) per probe hit (count.c's hits) in rand and eng at
             d32, d64 (the BACK step's own arm); d* = the least d with c_s d > c_b ceil(d / W) + F (the inequality
             SOLVED, not F / c_s); K_derived = 2 d*. It AGREES with K_MIN if K_MIN's cell is the first measured K >=
             K_derived; else the regime split is printed.
  HEAD       (JUMP_HEAD, [r216 F17]) derived: h* = the least h in {1, 2, 4, 8} with P(d <= h) >= 0.99 in dlog at the
             class (count.c's histogram), else d*; measured: per K >= K_MIN, head 2 vs 4 by minimax of 4a's and 4c's rows.
  COMPOSE    ([r216 F8]) per cell and regime, 4a vs 4c at head 4: a row that reads no LOSS against the other in every
             regime at every K >= K_MIN is the default; otherwise `REGIME TRADE` with the cells listed (no K rule).
  F-V        c4avh4 vs c4ah4 (F-v vs F-lane), c4cvh4 vs c4ch4: LOSS / TIE / WIN per regime.
Directional on the Mac; on Zen 4 (L0) the same script reads the job's lines with --w 32.
"""
import math
import re
import statistics
import sys

LINE = re.compile(r'^(\d+) (\S+) (\S+) (\S+) (\S+)\s+([\d.]+) ns/B \(min ([\d.]+) max ([\d.]+)\) matches (\d+)')
BAD = re.compile(r'^(\d+) \S+ (\S+) (\S+) (MISSING|\S+ FAILED)')
CELLS = {'d32': 32, 'd64': 64, 'd128': 128, 'd256': 256, 'd1000': 1000, 'h32': 32, 'h64': 64, 'w40': 40}
REGIMES = ['rand', 'eng', 'dlog', 'hitdense', 'nearmiss', 'exactk', 'solid']
ARMS_D = 'a dflt b bf bfaa bu b4 b4b b4h2 b4h4 c4ah2 c4ah4 c4ch2 c4ch4 c4avh4 c4cvh4'.split()
ARMS_T = 'dflt b bf bu bt bft bftaa but b4t b4bt b4h2t b4h4t c4ah2t c4ah4t c4ch2t c4ch4t c4avh4t c4cvh4t'.split()
ROWS4 = 'b4h2 b4h4 c4ah2 c4ah4 c4ch2 c4ch4 c4avh4 c4cvh4'.split()

args = sys.argv[1:]
counts, W, files, MINR = None, 16, [], 2
while args:
    a = args.pop(0)
    if a == '--counts':
        counts = args.pop(0)
    elif a == '--w':
        W = int(args.pop(0))
    elif a == '--regimes':     # a REHEARSAL's subset (plumbing only; no decision is read from it)
        REGIMES = args.pop(0).split(',')
    elif a == '--min-rounds':  # a REHEARSAL runs one round
        MINR = int(args.pop(0))
    else:
        files.append(a)
raw, bad = {}, []
for f in files:
    for ln in open(f):
        m = LINE.match(ln)
        if m:
            rnd, _, cell, arm, mode, x, _, _, mt = m.groups()
            raw.setdefault((cell, mode, arm), {})[int(rnd)] = (float(x), int(mt))
        elif BAD.match(ln):
            bad.append(ln.strip())
rounds = sorted({r for v in raw.values() for r in v})
for cell in CELLS:
    for mode in REGIMES:
        for arm in (ARMS_T if cell[0] in 'hw' else ARMS_D):
            v = raw.get((cell, mode, arm), {})
            if sorted(v) != rounds or len(rounds) < MINR:
                bad.append('MANIFEST %s %s %s rounds %s of %s' % (cell, mode, arm, sorted(v), rounds))
if bad:
    print('\n'.join(bad[:40]))
    print('decide: %d manifest failures: NO DECISION' % len(bad))
    sys.exit(1)
if MINR < 2:
    print('decide: REHEARSAL manifest complete (%d arm-cells, rounds %s, regimes %s); no decision read' % (len(raw), rounds, REGIMES))
    sys.exit(0)

val = {k: statistics.mean(x for x, _ in v.values()) for k, v in raw.items()}
spr = {k: abs(v[rounds[-1]][0] / v[rounds[0]][0] - 1) for k, v in raw.items()}
mism = [k for k in {(c, m) for c, m, _ in raw} if len({mt for (c2, m2, _), v in raw.items() if (c2, m2) == k
                                                       for _, mt in v.values()}) != 1]
rs = max(spr.values())    # the largest round spread over every value the decisions read (every manifest arm-cell)
aa = max(abs(val[(c, m, ('bftaa' if c[0] in 'hw' else 'bfaa'))] / val[(c, m, ('bft' if c[0] in 'hw' else 'bf'))] - 1)
         for c in CELLS for m in REGIMES)
FLOOR = max(0.15, aa, rs)   # the REGISTERED rule (class_jump.md §4.2): all three terms
print('# decide.py: rounds %s, cells %d, regimes %d; A/A max deviation %.3f; max round spread %.3f; FLOOR %.3f; match-count disagreements %d'
      % (rounds, len(CELLS), len(REGIMES), aa, rs, FLOOR, len(mism)))
if mism:
    print('MATCH COUNTS DISAGREE: %s' % sorted(mism))
    sys.exit(1)


def r(c, m, a, ref):
    return val[(c, m, a)] / val[(c, m, ref)]


def verdict(x):
    return 'LOSS' if x > 1 + FLOOR else 'WIN' if x < 1 - FLOOR else 'tie'


def spread_note(c, a, ref):
    s = max(max(spr[(c, m, a)], spr[(c, m, ref)]) for m in REGIMES)
    return ' (max round spread %.3f%s)' % (s, ', ABOVE FLOOR' if s > FLOOR else '')


# ---- Q-1 ----
print('\n## Q-1 the scalar spelling (minimax of the worst ratio to today over every regime)')
best = {}
for col, rows in (('range', ['b', 'bf', 'bu']), ('table', ['bt', 'bft', 'but'])):
    sc = {a: max(r(c, m, a, 'dflt') for c in ('h32', 'w40') for m in REGIMES) for a in rows}
    best[col] = min(sc, key=sc.get)
    print('admitted cells h32, w40, %-5s column: ' % col + '  '.join('%s %.2f' % (a, sc[a]) for a in rows)
          + '  -> %s' % best[col])
scd = {a: max(r(c, m, a, 'a') for c in CELLS if c[0] == 'd' for m in REGIMES) for a in ('b', 'bf', 'bu')}
best['d'] = min(scd, key=scd.get)
print('\\d cells (U4, today = A), range: ' + '  '.join('%s %.2f' % (a, scd[a]) for a in scd) + '  -> %s' % best['d'])
for c in ('h32', 'w40'):
    print('  %s worst regime per row: ' % c + '  '.join('%s %s %.2f' % (a, max(REGIMES, key=lambda m: r(c, m, a, 'dflt')),
          max(r(c, m, a, 'dflt') for m in REGIMES)) for a in ('b', 'bf', 'bu', 'bt', 'bft', 'but')))

# ---- Q-2 ----
J = best['range']
print('\n## Q-2 rare classes: %s (Q-1 range row) vs A, pass regimes' % J)
for c in CELLS:
    if c[0] == 'd':
        print('  %-6s ' % c + '  '.join('%s %.2f %s' % (m, r(c, m, J, 'a'), verdict(r(c, m, J, 'a'))) for m in ('exactk', 'solid')))

# ---- arm 4 against J* ----
print('\n## arm 4 against Q-1\'s winner in the same spelling (%s at \\d, %s at h32/w40) [r216 F6]' % (J, best['table']))
kmin = {}
for row in ROWS4:
    ok = []
    for c in CELLS:
        t = c[0] in 'hw'
        a, ref = (row + 't', best['table']) if t else (row, J)
        xs = [r(c, m, a, ref) for m in REGIMES]
        vs = [verdict(x) for x in xs]
        if c[0] == 'd':
            ok.append((CELLS[c], 'LOSS' not in vs and 'WIN' in vs))
        print('  %-7s %-6s ' % (row, c) + ' '.join('%s %.2f%s' % (m[:5], x, '*' if v == 'LOSS' else '+' if v == 'WIN' else '')
                                                for m, x, v in zip(REGIMES, xs, vs)) + spread_note(c, a, ref))
    ks = sorted(ok)
    k = next((K for i, (K, good) in enumerate(ks) if all(g for _, g in ks[i:])), None)
    kmin[row] = k
print('  (* LOSS, + WIN at FLOOR %.3f)' % FLOOR)
print('K_MIN (MEASURED, smallest \\d K from which the row reads no LOSS and a WIN at every larger K): '
      + '  '.join('%s %s' % (k, v if v else 'none') for k, v in kmin.items()))
kmin_h = {}
for row in ROWS4:   # the dense class ([0-9a-f]: h32, h64), table spelling: the regime split's other side ([r216 F7])
    ks = [(CELLS[c], all(verdict(r(c, m, row + 't', best['table'])) != 'LOSS' for m in REGIMES)
           and any(verdict(r(c, m, row + 't', best['table'])) == 'WIN' for m in REGIMES)) for c in ('h32', 'h64')]
    kmin_h[row] = next((K for i, (K, g) in enumerate(ks) if all(x for _, x in ks[i:])), None)
print('K_MIN at [0-9a-f] (h32, h64; vs %s): ' % best['table'] + '  '.join('%s %s' % (k, v if v else 'none') for k, v in kmin_h.items()))

# ---- derived ----
print('\n## DERIVED (R-5 solved, [r216 F7]); W %d' % W)
hits, pd = {}, {}
if counts:
    cur = None
    for ln in open(counts):
        m = re.match(r'^(\w+) (\w) K=(\d+) matches', ln)
        if m:
            cur = (m.group(1), m.group(2), int(m.group(3)))
        m = re.search(r'B back walk: hits/KiB ([\d.]+).*P\(d<=1\) ([\d.]+) P\(d<=2\) ([\d.]+) P\(d<=4\) ([\d.]+) P\(d<=8\) ([\d.]+)', ln)
        if m and cur:
            hits[cur] = float(m.group(1)) * 1024
            pd[cur] = dict(zip((1, 2, 4, 8), (float(m.group(i)) for i in (2, 3, 4, 5))))
if counts:
    need = [('%s' % m, 'd', K) for m in ('rand', 'eng') for K in (32, 64)]
    needp = [('dlog', c, K) for c, K in (('d', 32), ('d', 64), ('h', 32), ('w', 40))]
    miss = [k for k in need if k not in hits] + [k for k in needp if k not in pd]
    if miss:
        print('decide: counts file %s lacks %s: NO DERIVED READING' % (counts, miss))
        sys.exit(1)
Kd = 1000
mt = raw[('d1000', 'solid', J)][rounds[0]][1]
N = 1 << 20
if mt == 0:
    print('decide: solid d1000 found no matches (mt 0): c_s, c_b undefined; NO DERIVED READING')
    sys.exit(1)
cs = {a: val[('d1000', 'solid', a)] * N / (mt * (Kd - 1)) for a in ('b', 'bf', 'bu')}
cb = val[('d1000', 'solid', 'b4')] * N / (mt * math.ceil((Kd - 1) / W))
print('c_s (ns/byte, solid d1000): ' + '  '.join('%s %.4f' % kv for kv in cs.items()) + ';  c_b (ns/block) %.4f' % cb)


def dstar_of(c_s, F):
    """the least d with c_s d > c_b ceil(d / W) + F, or None when none exists (c_s W <= c_b: the SIMD back step never pays at W)"""
    if c_s * W <= cb:
        return None
    return next((d for d in range(1, 100000) if c_s * d > cb * math.ceil(d / W) + F), None)

Fs = []
for c in ('d32', 'd64'):
    for m in ('rand', 'eng'):
        h = hits.get((m, 'd', CELLS[c]))
        if h:
            F = (val[(c, m, 'b4b')] - val[(c, m, 'b')]) * N / h
            Fs.append(F)
            print('F (b4b - b per hit) %s %s: %.2f ns (hits %d)' % (c, m, F, h))
if Fs:
    for lab, c_s in (('J*', cs[J]), ('J-loop', cs['b'])):
        for F in (min(Fs), max(Fs)):
            d = dstar_of(c_s, F)
            if d is None:
                print('  d* (c_s %s %.4f, F %.2f): no cut-over: the SIMD back step never pays at W %d (c_s W <= c_b)' % (lab, c_s, F, W))
            else:
                print('  d* (c_s %s %.4f, F %.2f) = %d  -> K_derived 2d* = %d' % (lab, c_s, F, d, 2 * d))
else:
    print('  no counts: F not derived (pass --counts)')
dstar = None
if Fs:
    dstar = dstar_of(cs[J], max(Fs))
    kd = 2 * dstar if dstar is not None else None
    measured = sorted(K for c, K in CELLS.items() if c[0] == 'd')
    first = next((K for K in measured if K >= kd), None) if kd is not None else None
    for row in ('c4ah4', 'c4ch4', 'b4h4'):
        if kd is None:
            print('  %s: K_MIN measured %s, K_derived none (no cut-over: the SIMD back step never pays at W %d): %s' % (
                row, kmin[row], W, 'AGREE' if kmin[row] is None else 'DISAGREE: the regime split governs (see ARM 4)'))
            continue
        agree = kmin[row] is not None and kmin[row] == first
        print('  %s: K_MIN measured %s, K_derived %d (first measured K >= it: %s): %s' % (
            row, kmin[row], kd, first, 'AGREE' if agree else 'DISAGREE: the regime split governs (see ARM 4)'))

# ---- head ----
print('\n## HEAD ([r216 F17])')
for cls, K in (('d', 32), ('d', 64), ('h', 32), ('w', 40)):
    p = pd.get(('dlog', cls, K))
    if p:
        h = next((h for h in (1, 2, 4, 8) if p[h] >= 0.99), None)
        print('  derived h* (dlog %s K %d, P(d<=h) >= 0.99): %s' % (cls, K, h if h else 'none <= 8: d* %s' % dstar))
for comp in ('c4a', 'c4c'):
    for c in CELLS:
        if c[0] != 'd' or (kmin.get(comp + 'h4') or 10**9) > CELLS[c]:
            continue
        w2 = max(r(c, m, comp + 'h2', J) for m in REGIMES)
        w4 = max(r(c, m, comp + 'h4', J) for m in REGIMES)
        print('  measured %s %s: worst vs %s head 2 %.2f, head 4 %.2f -> head %d' % (comp, c, J, w2, w4, 2 if w2 < w4 else 4))

# ---- composition ----
print('\n## COMPOSE 4a vs 4c at head 4 ([r216 F8]): ratio 4c/4a per regime')
trade = []
for c in CELLS:
    t = 't' if c[0] in 'hw' else ''
    xs = [r(c, m, 'c4ch4' + t, 'c4ah4' + t) for m in REGIMES]
    print('  %-6s ' % c + ' '.join('%s %.2f%s' % (m[:5], x, '*' if verdict(x) == 'LOSS' else '+' if verdict(x) == 'WIN' else '')
                               for m, x in zip(REGIMES, xs)))
    trade += [(c, m, verdict(x)) for m, x in zip(REGIMES, xs) if verdict(x) != 'tie']
w4c = [t for t in trade if t[2] == 'WIN']
l4c = [t for t in trade if t[2] == 'LOSS']
print('  4c wins %d cells, loses %d: %s' % (len(w4c), len(l4c), 'REGIME TRADE' if w4c and l4c else
      ('4c (no LOSS)' if not l4c else '4a (no LOSS)')))
print('\n## F-V vs F-LANE (c4avh4/c4ah4, c4cvh4/c4ch4)')
for c in CELLS:
    t = 't' if c[0] in 'hw' else ''
    print('  %-6s ' % c + '  '.join('%s %s' % (v, ' '.join('%.2f' % r(c, m, v + 'h4' + t, v[:-1] + 'h4' + t) for m in REGIMES))
                               for v in ('c4av', 'c4cv')))
print('\ndecide: DONE')
