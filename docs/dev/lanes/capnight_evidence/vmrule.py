"""capnight: how the [VM-CAP-STORES] part of the night is read. FROZEN by its commit, before any time that counts was taken.
Changed once, after a rehearsal of two patterns (the control and b01) on a busy box: the control's first text, its own words end to
end, hides the wait behind wrong guesses of the branches (no gain in any loop), so the control now runs on r66why's text and the
other short patterns have gaps between their words; the caller `read` (every group) was added, it is r66why's; the control is counted apart.
  python3 -I vmrule.py --selftest
QUESTION: ordinary VM patterns with captures: does writing each end by its own 8-byte store help a caller, and which caller pays?
CELL: one pattern, one caller (end, read, copy, late, next: drv.c's e r c l n), user cycles a match. Per layout j: D_j = nw_j - (ta_j + tb_j)/2.
D = the mean of D_j. NOISE = the larger of |mean(tb - ta)| and twice the standard error of D.
OFF: |tb/ta - 1| of the cell is over 3 %: it is not read, and counts as neither.
GAIN / LOSS: D is under / over 0 by more than NOISE, by more than 1 cycle a match, and by more than 1 % of the match. Else equal.
| row | first that applies | reading |
| 0 | the control `(a)(b)?(c)?` with caller `read` is no GAIN (r66why saw 64.7 -> 54.4 cycles), or over a quarter of the cells are OFF | nothing is read |
| 1 | in every caller fewer than 10 % of the patterns GAIN | NO NEED: the plan row rests |
| 2 | in every caller at least as many GAINs as LOSSes, and no LOSS over 10 % of the match | WORTH PROPOSING to the owner |
| 3 | otherwise | A TRADE: to the owner with the callers and patterns that lose, as `copy-loop-price` was |
Each caller is reported by itself. No row builds anything: he sees the table first (his words, 2026-12-28)."""
import statistics as st, sys
CALL = ('end', 'read', 'copy', 'late', 'next'); CONTROL = ('h00', 'read')
SAY = {'end': 'loop over _search, reads the end', 'read': 'the same, reads every group', 'copy': 'the same, copies start and end', 'late': 'copies one match behind', 'next': 'find-all by _next'}
def cell(v, m):
    ta, tb, nw = ([x / m for x in v[a]] for a in ('ta', 'tb', 'nw')); dj = [c - (a + b) / 2 for a, b, c in zip(ta, tb, nw)]; d, base = st.mean(dj), st.mean(ta + tb)
    noise = max(abs(st.mean(tb) - st.mean(ta)), 2 * st.stdev(dj) / len(dj) ** .5); big = abs(d) > max(noise, 1, .01 * base)
    null = st.mean(tb) / st.mean(ta) - 1
    return dict(before=base, d=d, noise=noise, kind='OFF' if abs(null) > .03 else 'equal' if not big else 'GAIN' if d < 0 else 'LOSS')
def read(C):
    """C: {(pattern, caller): cell} -> (row, text)"""
    P = {k: v for k, v in C.items() if k[0] != CONTROL[0]}; n = len({i for i, _ in P})
    share = lambda c, k: [i for (i, q), v in P.items() if q == c and v['kind'] == k]
    off = sum(v['kind'] == 'OFF' for v in C.values())
    if CONTROL not in C or C[CONTROL]['kind'] != 'GAIN': return 0, 'nothing is read: the control shows no gain'
    if off > .25 * len(C): return 0, 'nothing is read: %d of %d cells differ from their own twin by over 3 %%' % (off, len(C))
    if all(len(share(c, 'GAIN')) < .1 * n for c in CALL): return 1, 'NO NEED: under a tenth of the patterns gain, in every caller'
    if all(len(share(c, 'GAIN')) >= len(share(c, 'LOSS')) for c in CALL) and not any(v['kind'] == 'LOSS' and v['d'] > .1 * v['before'] for v in P.values()): return 2, 'WORTH PROPOSING'
    return 3, 'A TRADE: ' + ', '.join('%s gains %d loses %d' % (c, len(share(c, 'GAIN')), len(share(c, 'LOSS'))) for c in CALL)
def report(loaded, name):
    _, CY, M = loaded; C = {k: cell(v, M[k]) for k, v in CY.items()}
    for c in CALL:
        print('\n== %s: %s; cycles a match, today -> two 8-byte stores, noise' % (c, SAY[c]))
        for (i, q), v in sorted(C.items()):
            if q == c: print('%-4s %-52s %6d matches  %9.1f -> %9.1f  noise %6.1f  %s' % (i, name[i][:52], M[i, q], v['before'], v['before'] + v['d'], v['noise'], v['kind'] if v['kind'] != 'equal' else ''))
        print('   %s' % ', '.join('%s %d' % (k, sum(v['kind'] == k for (_, q), v in C.items() if q == c)) for k in ('GAIN', 'LOSS', 'equal', 'OFF')))
    print('\n[VM-CAP-STORES] row %d: %s\nvmrule.py COMPLETE cells %d' % (*read(C), len(C))); return 0
def selftest():
    import random
    r = random.Random(4); bad = 0
    def made(shift, null=0, n=20):   # shift(pattern, caller) in cycles, on 60
        C = {}
        for i in range(n):
            for c in CALL:
                w = [60 + r.gauss(0, .4) for _ in range(16)]; C['h%02d' % i, c] = cell(dict(ta=w, tb=[x + null * (i % 2) + r.gauss(0, .2) for x in w], nw=[x + shift(i, c) + r.gauss(0, .2) for x in w]), 1)
        return C
    for name, C, row in (('row 0: no effect on the control', made(lambda i, c: 0), 0), ('row 0: the twin is off', made(lambda i, c: -10, 4), 0), ('row 1: the control alone gains', made(lambda i, c: -10 * (i == 0)), 1),
                         ('row 2: half gain, none loses', made(lambda i, c: -10 * (i % 2 == 0)), 2), ('row 3: the copying loop loses', made(lambda i, c: 5 if c == 'copy' else -10), 3), ('row 3: one loses 20 %', made(lambda i, c: 12 if i == 3 else -10), 3)):
        k, t = read(C); bad += k != row; print('%-36s -> row %d %s%s' % (name, k, t, '' if k == row else '   WRONG'))
    print('vmrule.py selftest COMPLETE wrong %d' % bad); return bad
if __name__ == '__main__': sys.exit(bool(selftest()) if sys.argv[1:] == ['--selftest'] else __doc__)
