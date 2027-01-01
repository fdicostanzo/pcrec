"""r71fix mut.py (review r451 RULE-3): each of mark 3's folds in r71t_read.py, reversed by a one-text mutant, must turn the
reader's own selftest red. The shape is review r451's rule/tools/mut.py: the mutant source is exec'd in-process with the
ORIGINAL __file__ (so it reuses SCRATCH's built base), and the in-process verdict and line checks run the mutant (each
case's rc sub-check runs the unmutated file).

  python3 -I mut.py READER SCRATCH [MUTANT..]      (default: every mutant) -> one line a mutant: `mut NAME red|GREEN k of n`

Exit 0 iff every mutant named is red."""
import contextlib, io, re, sys

M = {
    # the FRESH VOID fold (the old l.178: a FRESH VOID reaches the closing line): the FRESH lines' VOID texts dropped
    'nofreshvoid': ("vv = {n: sorted(set(voids.get(n) or ()) | (set(voidsF.get(n) or ()) if VF is not None else set())) for n in names}",
                    "vv = {n: sorted(set(voids.get(n) or ())) for n in names}"),
    # the fresh rows' OWN VOID: read over ALL the leg's cells instead (review r451's `ownvoid`)
    'ownvoid': ("for (rid, t), c in C.items(): bytext[t].append(c['null'])",
                "for (rid, t), c in {k: cell(v, L) for k, v in r['F'].items()}.items(): bytext[t].append(c['null'])"),
    # the FRESH STOP fold (the old l.177): a FRESH STOP no longer STOPs the closing line
    'nofreshstop': ("    if VF is not None and any(VF[n].startswith('STOP') for n in names):\n",
                    "    if False:\n"),
    # RULE-1's new fold: gcc's FRESH FAILS no longer FAILS the closing line
    'nofreshfail': ("elif V[g[0]].startswith('FAILS') or VF[g[0]].startswith('FAILS'):",
                    "elif V[g[0]].startswith('FAILS'):"),
    # FAILS n counts each failing cell twice when both lines carry it (a sum, not the union)
    'sumfails': ("return 'FAILS %d' % len(fails.get(g[0], set()) | failsF.get(g[0], set()))",
                 "return 'FAILS %d' % (len(fails.get(g[0], set())) + len(failsF.get(g[0], set())))"),
    # RULE-4: the pre-checks not read (the four lines of read_leg that read pre/pre.txt)
    'nopre': ("""    p = os.path.join(d, 'pre', 'pre.txt')   # r451 RULE-4: R-70's pre-job checks (answers with guard pages, jumps), pre71.sh
    if not os.path.exists(p): return None, 'STOP pre-checks: %s has no pre/pre.txt' % d
    pl = (open(p).read().strip().split('\\n') or [''])[-1]
    if not (pl.startswith('pre ') and pl.endswith(' verdict ok')): return None, 'STOP pre-checks: %s' % pl[:200]
""", ""),
}

reader, scr = sys.argv[1], sys.argv[2]; names = sys.argv[3:] or list(M); src = open(reader).read(); allred = True
for name in names:
    s = src
    a, b = M[name]; assert s.count(a) == 1, (name, s.count(a)); s = s.replace(a, b)
    g = {'__name__': 'mut_' + name, '__file__': reader}; buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(s, reader, 'exec'), g); good = g['selftest'](scr)
    out = buf.getvalue(); tot = re.findall(r'^selftest: (\d+) of (\d+)$', out, re.M)[-1]
    wrong = [l.split()[1] for l in out.splitlines() if l.startswith('selftest ') and ' WRONG ' in l]
    print('mut %-12s %s  %s of %s  WRONG: %s' % (name, 'GREEN' if good else 'red', tot[0], tot[1], ' '.join(wrong)), flush=True)
    allred = allred and not good
sys.exit(0 if allred else 1)
