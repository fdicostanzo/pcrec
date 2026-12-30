"""capnight: how part three, the default patterns moved by captures repair 1, is read (D241, D245; ruling R-5). FROZEN by its commit, before
any time of it was taken.   python3 -I moverule.py --selftest
CELL: one pattern, one caller, user cycles a match. Arms: ta the text with the joined stores back, tb the same again, nw today's text.
D and NOISE are vmrule.py's: per layout D_j = nw_j - (ta_j + tb_j)/2, D their mean, NOISE the larger of |mean(tb - ta)| and twice D's standard error.
SLOWER: D is over NOISE and nw is over 1.044 of before. Three callers read the end and are judged: `end` (a loop over _search), `next`
(_next) and `nextn` (_next_n, 16 at a time); the repair moves the iterators most. The copying loop is shown and not judged (D245).
| row | a judged cell | verdict |
| 1 | SLOWER in the run and in its one re-run | to the owner |
| 2 | otherwise | passes |"""
import random, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import vmrule
JUDGED, SHOWN, LINE = ('end', 'next', 'nextn'), ('copy',), 1.044
SAY = {'end': 'loop over _search, reads the end', 'next': '_next, reads the end', 'nextn': '_next_n, reads the ends', 'copy': 'the copying loop (shown, not judged)'}
def slower(c): return c['d'] > c['noise'] and c['before'] + c['d'] > LINE * c['before']
def judge(RUNS):
    """RUNS: [run, re-run], each {(pattern, caller): cell}. {(pattern, caller): (row, verdict)}, and the pairs to run again."""
    V, again = {}, []
    for k, c in RUNS[0].items():
        if k[1] not in JUDGED: V[k] = (0, 'shown'); continue
        if not slower(c): V[k] = (2, 'passes')
        elif len(RUNS) == 1 or k not in RUNS[1]: V[k] = (1, 'SLOWER, not confirmed yet'); again.append(k)
        else: V[k] = (1, 'SLOWER twice: to the owner') if slower(RUNS[1][k]) else (2, 'passes (slower once, not in its re-run)')
    return V, sorted(again)
def report(loaded, name):
    RUNS = [{k: vmrule.cell(v, M[k]) for k, v in CY.items()} for _, CY, M in loaded]; V, again = judge(RUNS); M = loaded[0][2]
    for c in JUDGED + SHOWN:
        print('\n== %s: cycles a match, joined stores -> today, noise' % SAY[c])
        for (i, q), v in sorted(RUNS[0].items()):
            if q == c: print('%-4s %-46s %6d matches  %8.1f -> %8.1f  noise %5.1f  %s%s' % (i, name[i][:46], M[i, q], v['before'], v['before'] + v['d'], v['noise'], '' if V[i, q][1] in ('passes', 'shown') else V[i, q][1], ''.join('  re-run %.1f -> %.1f' % (r[i, q]['before'], r[i, q]['before'] + r[i, q]['d']) for r in RUNS[1:] if (i, q) in r)))
    print('\nmoverule.py COMPLETE again %d open %d' % (len(again), sum(v[0] == 1 for v in V.values()))); return again
def selftest():
    r = random.Random(4); bad = 0
    def made(d, sd=.2, null=0): w = [60 + r.gauss(0, .4) for _ in range(16)]; return vmrule.cell(dict(ta=w, tb=[x + null + r.gauss(0, .1) for x in w], nw=[x + d + r.gauss(0, sd) for x in w]), 1)
    for name, q, cells, row, word, more in (('row 1: 6 cycles of 60, first run', 'end', [made(6)], 1, 'not confirmed', 1), ('row 1: twice', 'end', [made(6), made(6)], 1, 'to the owner', 0), ('row 2: slower once', 'next', [made(6), made(0)], 2, 'not in its re-run', 0),
            ('row 2: equal', 'nextn', [made(0)], 2, 'passes', 0), ('row 2: faster', 'end', [made(-9)], 2, 'passes', 0), ('row 2: outside the noise, under 1.044', 'end', [made(2)], 2, 'passes', 0), ('row 2: over 1.044, inside the noise', 'end', [made(8, .2, 8)], 2, 'passes', 0),
            ('the copying loop, 17 of 60', 'copy', [made(17), made(17)], 0, 'shown', 0)):
        V, again = judge([{('p', q): c} for c in cells]); v = V['p', q]; good = v[0] == row and word in v[1] and len(again) == more; bad += not good; print('%-40s %5.1f -> %5.1f noise %4.1f | row %d %s%s' % (name, cells[0]['before'], cells[0]['before'] + cells[0]['d'], cells[0]['noise'], *v, '' if good else '   WRONG'))
    print('moverule.py selftest COMPLETE wrong %d' % bad); return bad
if __name__ == '__main__': sys.exit(bool(selftest()) if sys.argv[1:] == ['--selftest'] else __doc__)
