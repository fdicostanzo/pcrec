"""r71t_read: R-71's timing READER (docs/dev/lanes/r71time_rule.md; the writer is r71t.py). DERIVED from R-70's
r70t_read.py (`diff` the two files): the same completeness, figures, noise, LOSS/GAIN/UNDECIDED, VOID and precedence,
the same VERDICT line format (tagged r71); ADDED: the FRESH rows (src fresh71, fresh71_i) judged BY THEMSELVES by the
same rules, on their own COUNT and VERDICT lines (R-71 R-0 item 2), which the closing line also reads.

  python3 -I r71t_read.py [--pop FILE] [--layouts N] LEGDIR LEGDIR   the gcc* leg decides, the clang* leg is listed
                                                (defaults: this directory's pop.tsv, 16 layouts)
  python3 -I r71t_read.py --selftest SCRATCH    builds THREE rows with the REAL writer (r71t.py build, then the real timed
                                                path `stubtime` with per-(arm, text, layout) R71T_STUB figures) into two
                                                per-leg dirs, then reads one case per rule and per precedence pair

COMPLETENESS (r444 TIMING-4) is read from the EXPECTED key set, never from the keys present: every row of the population
file x the texts that row has BY ITS pop.tsv COLUMNS (prose log source records shfox shmix always; `none` iff fill is not
`-`; `dense` and `shdense` iff words is not `-`) x the arms ta tb tn x the layouts 0..N-1. A missing key, a row dir missing,
a key or row not in that set, or a duplicate key is a STOP naming it.
Per leg: a cell is (row, text). A figure is cycles a byte (driver cycles / text bytes), the median over the layouts.
Figures are compared at the PRINTED PRECISION (r444 TIMING-8): every median is rounded to 3 decimals and compared in
integer thousandths, so a difference exactly at 0.10 or at 5 % is not "more than" it.
Noise: the largest |median(ta) - median(tb)| over the four placement groups (group = layout * 4 div N).
LOSS (R-70's DONE WHEN, LITERALLY, R-71 R-0 item 1; r444 TIMING-5): tn - ta over the noise AND over 0.10 cycles a byte AND over 5 % of ta.
No placement-group clause: the listing gives `groups k/4` (how many groups meet the 0.10 and 5 % bars), and a loss held in
under 3 names `placement` as its SUSPECTED cause; it is a LOSS all the same. GAIN the other way. UNDECIDED: over 0.10 and
5 % but within the noise. VOID (a text): the 95th percentile over its cells of |log(tb/ta)| over log 1.03.
PRECEDENCE (r444 TIMING-6, the rule's sentence): STOP > FAIL (a LOSS on a text that is not VOID) > VOID > HOLDS, on each
leg and on the closing line. A loss on a VOID text is listed and the text is VOID.
BOTH LEGS (r444 TIMING-7): exactly one gcc* and one clang* leg are read; a leg that STOPs, or legs whose shared fields
differ (which STOPs EVERY leg, whatever the argv order), make the closing line STOP; HOLDS needs both legs read with every
clang LOSS listed. The closing line: `VERDICT r71 FINAL HOLDS | FAILS <n> | VOID <leg>:<texts>.. | STOP <why>`, from gcc's
verdict (clang decides nothing) except that any STOP wins and a VOID on either leg (re-run that leg once) outranks HOLDS.
THE FRESH ROWS (R-71 R-0 item 2): each leg is judged again on the rows whose src is `fresh71` or `fresh71_i` alone, by the
same rules (their own noise, bars and VOID, no listing lines: the fresh rows' cells are listed in the whole leg's), printing
`COUNT <leg> FRESH ...` and `VERDICT r71 <leg> FRESH HOLDS | FAILS <n> | VOID <texts> | STOP <why>`; a population with no
fresh row is a STOP. Then `VERDICT r71 FRESH FINAL ...` by the closing line's own rule over the FRESH verdicts. VOID is
computed PER POPULATION, so a text VOID over the whole leg may not be VOID over the fresh rows: the FRESH line can ADD a
FAIL the whole leg lacks (a fresh-row loss on that text), never lift one (review r451 RULE-1). The closing `VERDICT r71
FINAL` reads both lines of every leg (RULE-1/RULE-2): STOP if any leg or any FRESH line STOPs; else FAILS <n> if gcc's
whole line or gcc's FRESH line FAILS, n the distinct gcc cells that fail on either; else VOID naming, per leg, every text
VOID on its whole line OR its FRESH line (`VOID <leg>:<texts>..`: each such leg is re-run once); else HOLDS.
PRE-CHECKS (review r451 RULE-4): the job runs pre71.sh into <leg>/pre/ BEFORE `build`; a leg dir whose pre/pre.txt is
missing or does not end `verdict ok` is a STOP naming it, read before everything else.
Lines: every LOSS, UNDECIDED and GAIN-free listing per leg (`LOSS <leg> <row> <text> ...`), `COUNT <leg> ...`,
`VERDICT r71 <leg> HOLDS | FAILS <n> | VOID <texts> | STOP <why>`, the FRESH lines, then the closing line. Exit 0 only
on FINAL HOLDS."""
import collections, csv, json, math, os, shutil, statistics, subprocess, sys

H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../../../..'))
legname = lambda cc: __import__('re').sub(r'[^A-Za-z0-9.-]+', '_', cc)   # r71t.py's legname (the leg dir's name)
NAT = ('prose', 'log', 'source', 'records')
ARMS = ('ta', 'tb', 'tn')
FRESH = ('fresh71', 'fresh71_i')   # R-71's fresh rows by src (gen_pop71.py, drawn after the form's commit)
K = lambda x: int(round(x * 1000))   # a figure in thousandths of a cycle a byte: the printed precision


def pop_rows(f):
    return list(csv.DictReader(open(f, encoding='latin-1'), delimiter='\t', quoting=3))


def expected_texts(u):
    """the texts a row has, from its pop.tsv columns ONLY (never from the leg's files)"""
    t = list(NAT) + ['shfox', 'shmix']
    if u['fill'] != '-': t.append('none')
    if u['words'] != '-': t += ['dense', 'shdense']
    return t


def read_leg(d, pop, L):
    """-> (data, None) or (None, 'STOP ...'). The build's own failures (census, answers) are read FIRST, so a leg the
    job stopped after a BAD build names that cause, not 'no times' (r444 TIMING-9)."""
    if not os.path.isdir(d): return None, 'STOP %s is not a directory' % d
    p = os.path.join(d, 'pre', 'pre.txt')   # r451 RULE-4: R-70's pre-job checks (answers with guard pages, jumps), pre71.sh
    if not os.path.exists(p): return None, 'STOP pre-checks: %s has no pre/pre.txt' % d
    pl = (open(p).read().strip().split('\n') or [''])[-1]
    if not (pl.startswith('pre ') and pl.endswith(' verdict ok')): return None, 'STOP pre-checks: %s' % pl[:200]
    want = {u['id']: u for u in pop}; why, nb = [], {}
    have = sorted(i for i in os.listdir(d) if os.path.exists(os.path.join(d, i, 'args.json')))
    for i in have:
        j = json.load(open(os.path.join(d, i, 'args.json'))); nb[i] = j['bytes']
        if j['census'] != 'ok': why.append('census %s %s' % (i, j['census']))
        c = os.path.join(d, i, 'check.txt')
        if not os.path.exists(c) or 'BAD' in open(c).read(): why.append('answers %s' % i)
    if why: return None, 'STOP ' + '; '.join(why[:5]) + (' (+%d)' % (len(why) - 5) if len(why) > 5 else '')
    for f in ('times.tsv', 'shared.txt', 'leg.txt'):
        if not os.path.exists(os.path.join(d, f)): return None, 'STOP %s has no %s (no times)' % (d, f)
    leg = dict(l.split(' ', 1) for l in open(d + '/leg.txt').read().split('\n') if ' ' in l)
    if int(leg.get('bad', '1')) or int(leg.get('void_layouts', '1')):
        return None, 'STOP bad %s, void layouts %s (a crashed program or a VOID layout)' % (leg.get('bad'), leg.get('void_layouts'))
    if leg.get('layouts') != str(L): return None, 'STOP the leg ran %s layouts, the reader expects %d' % (leg.get('layouts'), L)
    miss_rows = [i for i in want if i not in nb]; extra_rows = [i for i in nb if i not in want]
    if miss_rows or extra_rows:
        return None, 'STOP rows: %d of the population missing (%s), %d not in it (%s)' % (
            len(miss_rows), ' '.join(miss_rows[:5]), len(extra_rows), ' '.join(extra_rows[:5]))
    exp = {(i, t, a, j) for i, u in want.items() for t in expected_texts(u) for a in ARMS for j in range(L)}
    got, dup, extra = {}, [], []
    for l in open(d + '/times.tsv'):
        f = l.rstrip('\n').split('\t')
        if len(f) < 7: extra.append('short line %r' % l[:60]); continue
        rid, j, text, _m, arm, _ns, cy = f[:7]
        try: k = (rid, text, arm, int(j))
        except ValueError: extra.append('layout %r' % j); continue
        if k not in exp: extra.append('%s %s %s %s' % k); continue
        if k in got: dup.append('%s %s %s %s' % k); continue
        if not nb[rid].get(text): extra.append('%s %s: no bytes' % (rid, text)); continue
        got[k] = float(cy) / nb[rid][text]
    miss = sorted(exp - set(got))
    if miss or dup or extra:
        return None, 'STOP keys: %d missing (%s), %d duplicate (%s), %d not expected (%s)' % (
            len(miss), ', '.join('%s %s %s %s' % k for k in miss[:4]), len(dup), ', '.join(dup[:2]), len(extra), ', '.join(extra[:2]))
    F = collections.defaultdict(lambda: collections.defaultdict(dict))
    for (rid, text, arm, j), v in got.items(): F[(rid, text)][arm][j] = v
    return dict(leg=leg, F=F, shared=open(d + '/shared.txt').read(), rows=len(nb)), None


def cell(c, L):
    """c: arm -> layout -> figure, COMPLETE (read_leg proved every key). Groups by layout index, never by position."""
    med = lambda a, js: statistics.median(c[a][j] for j in js)
    G = [[j for j in range(L) if j * 4 // L == k] for k in range(4)]
    ta, tb, tn = (K(med(a, range(L))) for a in ARMS)
    g = [tuple(K(med(a, js)) for a in ARMS) for js in G]
    noise = max(abs(x[0] - x[1]) for x in g)
    bars = lambda x, y: x - y > 100 and 20 * (x - y) > y          # over 0.10 c/B and over 5 %, in thousandths
    if bars(tn, ta) and tn - ta > noise: cls = 'LOSS'; held = sum(bars(x[2], x[0]) for x in g)
    elif bars(ta, tn) and ta - tn > noise: cls = 'GAIN'; held = sum(bars(x[0], x[2]) for x in g)
    elif bars(tn, ta) or bars(ta, tn): cls = 'UNDECIDED'; held = None
    else: cls = '-'; held = None
    rta, rtb = med('ta', range(L)), med('tb', range(L))
    return dict(ta=ta, tb=tb, tn=tn, noise=noise, cls=cls, held=held, groups=g,
                null=abs(math.log(rtb / rta)) if rta > 0 and rtb > 0 else 0.0)


def judge(name, r, L, lines, only=None, tag=''):
    """only: the row ids judged (None: every row); tag: ' FRESH' for the fresh rows' own COUNT, with no listing lines"""
    C = {k: cell(v, L) for k, v in r['F'].items() if only is None or k[0] in only}
    bytext = collections.defaultdict(list)
    for (rid, t), c in C.items(): bytext[t].append(c['null'])
    void = [t for t, v in sorted(bytext.items()) if sorted(v)[max(0, math.ceil(0.95 * len(v)) - 1)] > math.log(1.03)]
    cnt = collections.Counter(c['cls'] for c in C.values()); fails = set()   # the failing cells (row, text)
    ms = lambda x: '%.3f' % (x / 1000)
    for (rid, t), c in sorted(C.items()):
        if c['cls'] in ('LOSS', 'UNDECIDED') and only is None:
            note = ''
            if c['cls'] == 'LOSS':
                note = ' groups %d/4' % c['held'] + (' suspected placement' if c['held'] < 3 else '') + (' on a VOID text' if t in void else '')
                if t not in void: fails.add((rid, t))
            lines.append('%s %s %s %s ta %s tb %s tn %s noise %s%s groups %s' % (c['cls'], name, rid, t, ms(c['ta']), ms(c['tb']), ms(c['tn']),
                         ms(c['noise']), note, ' '.join('/'.join(ms(v) for v in x) for x in c['groups'])))
        elif c['cls'] == 'LOSS' and t not in void:
            fails.add((rid, t))
    lines.append('COUNT %s%s cells %d %s rows %d' % (name, tag, len(C), ' '.join('%s=%d' % kv for kv in sorted(cnt.items())),
                                                     r['rows'] if only is None else len(only)))
    if fails: return 'FAILS %d' % len(fails), void, fails
    if void: return 'VOID ' + ','.join(void), void, fails
    return 'HOLDS', void, fails


def final(names, V, voids, VF=None, voidsF=None, failsF=None, fails=None):
    """the closing line's rule (R-70's) over one set of per-leg verdicts; with VF (the FRESH lines, review r451 RULE-1/2)
    it reads every leg's whole AND FRESH line: a FRESH STOP STOPs, gcc's FRESH FAILS FAILS (n = the distinct gcc cells
    failing on either line), and the VOID names every leg's whole and FRESH VOID texts"""
    g = [n for n in names if n.startswith('gcc')]; c = [n for n in names if n.startswith('clang')]
    if len(g) != 1 or len(c) != 1 or len(names) != 2: return 'STOP the reader needs one gcc* and one clang* leg, got %s' % ' '.join(names)
    if any(V[n].startswith('STOP') for n in names): return 'STOP ' + '; '.join('%s: %s' % (n, V[n][5:]) for n in names if V[n].startswith('STOP'))
    if VF is not None and any(VF[n].startswith('STOP') for n in names):
        return 'STOP the fresh rows: ' + '; '.join('%s: %s' % (n, VF[n][5:]) for n in names if VF[n].startswith('STOP'))
    if VF is None:
        if V[g[0]].startswith('FAILS'): return V[g[0]]
    elif V[g[0]].startswith('FAILS') or VF[g[0]].startswith('FAILS'):
        return 'FAILS %d' % len(fails.get(g[0], set()) | failsF.get(g[0], set()))
    vv = {n: sorted(set(voids.get(n) or ()) | (set(voidsF.get(n) or ()) if VF is not None else set())) for n in names}
    if any(vv.values()): return 'VOID ' + ' '.join('%s:%s' % (n, ','.join(vv[n])) for n in names if vv[n])
    return 'HOLDS'


def verdict(legdirs, out=print, pop=None, L=16):
    pop = pop_rows(pop or os.path.join(H, 'pop.tsv')); names = [os.path.basename(d.rstrip('/')) for d in legdirs]
    fresh = {u['id'] for u in pop if u['src'] in FRESH}
    R, V = {}, {}
    for n, d in zip(names, legdirs):
        R[n], why = read_leg(d, pop, L)
        if why: V[n] = why
    sh = {R[n]['shared'] for n in names if R[n]}
    if len(sh) > 1:   # r444 TIMING-7: a shared-field difference STOPs EVERY leg, whatever the argv order
        for n in names: V.setdefault(n, 'STOP the legs differ in their shared fields (rule, population, texts or arm texts)')
    lines, voids, VF, voidsF, fails, failsF = [], {}, {}, {}, {}, {}
    for n in names:
        if n not in V: V[n], voids[n], fails[n] = judge(n, R[n], L, lines)
        lines.append('VERDICT r71 %s %s' % (n, V[n]))
    for n in names:   # R-71 R-0 item 2: the fresh rows by themselves, the same rules
        if V[n].startswith('STOP'): VF[n] = V[n]
        elif not fresh: VF[n] = 'STOP the population has no fresh row (src %s)' % ' or '.join(FRESH)
        else: VF[n], voidsF[n], failsF[n] = judge(n, R[n], L, lines, fresh, ' FRESH')
        lines.append('VERDICT r71 %s FRESH %s' % (n, VF[n]))
    fin_f = final(names, VF, voidsF)
    lines.append('VERDICT r71 FRESH FINAL %s' % fin_f)
    fin = final(names, V, voids, VF, voidsF, failsF, fails)   # r451 RULE-1/2: both lines of every leg
    lines.append('VERDICT r71 FINAL %s' % fin)
    for l in lines: out(l)
    return lines[-1]


# ---- the selftest: the REAL writer, per-(arm, text, layout) stub figures, one case per rule and precedence pair --------
def selftest(scr):
    W = os.path.join(H, 'r71t.py'); env = dict(os.environ, J='2'); L = 4
    cc = ('gcc', 'clang') if os.uname().sysname == 'Linux' else ('gcc-16', 'clang')
    # `[0-9]*aa[bc]` (one of the 14, every text), a groups-off -i row with no words (R-70's), and R-71's first fresh row
    ids = ('J5825bc97d', 'F24abbbb980', [u['id'] for u in pop_rows(os.path.join(H, 'pop.tsv')) if u['src'] in FRESH][0])
    allpop = pop_rows(os.path.join(H, 'pop.tsv')); hdr = open(os.path.join(H, 'pop.tsv'), encoding='latin-1').readline()
    P = os.path.join(scr, 'pop2.tsv'); sel = [l for l in open(os.path.join(H, 'pop.tsv'), encoding='latin-1') if l.split('\t')[0] in ids]
    assert len(sel) == 3 and {u['id'] for u in allpop} >= set(ids), 'selftest rows missing from pop.tsv'
    open(P, 'w', encoding='latin-1').write(hdr + ''.join(sel))
    PNF = os.path.join(scr, 'pop2_nofresh.tsv')   # the same rows, the fresh one's src renamed: a population with no fresh row
    open(PNF, 'w', encoding='latin-1').write(hdr + ''.join(l.replace('\tfresh71', '\tfresh', 1) for l in sel))
    base = os.path.join(scr, 'base')
    if not os.path.exists(scr + '/t/prose'): subprocess.run([sys.executable, '-I', W, 'texts', scr], check=True, capture_output=True)
    if not os.path.exists(base + '/built'):
        os.makedirs(base, exist_ok=True); shutil.rmtree(base + '/t', ignore_errors=True); shutil.copytree(scr + '/t', base + '/t')
        for c in cc:
            q = subprocess.run([sys.executable, '-I', W, 'build', base, c, str(L), ','.join(ids)], env=env, capture_output=True, text=True)
            if q.returncode: print(q.stdout[-2000:], q.stderr[-2000:]); return False
            # r451 RULE-4: the REAL pre-checks (pre71.sh: answers with guard pages, jumps) over the three rows, as the job
            q = subprocess.run(['bash', os.path.join(H, 'pre71.sh'), os.path.join(ROOT, 'build/pcrec'), P,
                                os.path.join(base, legname(c), 'pre'), c], env=env, capture_output=True, text=True)
            if q.returncode: print('pre71', c, q.stdout[-2000:], q.stderr[-2000:]); return False
        open(base + '/built', 'w').write('ok\n')
    EQ = 'ta=1.0,tb=1.0,tn=1.0'
    def leg(tag, stub):
        o = os.path.join(scr, 'case', tag)
        if os.path.exists(o): shutil.rmtree(o)
        shutil.copytree(base, o, symlinks=True)
        for c in cc:
            e = dict(env, R71T_STUB=stub.get(c, stub.get('*', EQ)))
            q = subprocess.run([sys.executable, '-I', W, 'stubtime', o, c, str(L)], env=e, capture_output=True, text=True)
            if q.returncode: raise RuntimeError('stubtime %s %s: %s' % (tag, c, q.stdout[-500:] + q.stderr[-500:]))
        return o, [os.path.join(o, c) for c in cc]
    G, C = cc[0], cc[1]
    def drop_row(o): shutil.rmtree(os.path.join(o, G, ids[1]))
    def drop_line(o, rid=ids[0], text='prose', arm='tn', j=2):
        f = os.path.join(o, G, 'times.tsv'); ls = open(f).read().split('\n')
        k = [l for l in ls if l.split('\t')[:3] == [rid, str(j), text] and l.split('\t')[4:5] == [arm]]; assert len(k) == 1, k
        open(f, 'w').write('\n'.join(l for l in ls if l != k[0]))
    def bad_build(o):   # the state a real BAD leaves: build not-ok, the job stops before `time` (no times, shared, leg)
        open(os.path.join(o, G, ids[0], 'check.txt'), 'a').write('BAD planted\n')
        for f in ('times.tsv', 'shared.txt', 'leg.txt'): os.remove(os.path.join(o, G, f))
    def census(o):
        a = os.path.join(o, G, ids[0], 'args.json'); j = json.load(open(a)); j['census'] = 'FAIL rot=0 equal=False'; json.dump(j, open(a, 'w'))
    def nolegs(o): os.remove(os.path.join(o, C, 'times.tsv'))
    def differ(o): open(os.path.join(o, C, 'shared.txt'), 'a').write('row planted\n')
    def extra_row(o): shutil.copytree(os.path.join(o, G, ids[0]), os.path.join(o, G, 'Xnotinpop'))
    def scale(o, rid, text='prose', arm='tn', f=1.5):   # one ROW's figures scaled on the gcc leg (the stub has no row key)
        t = os.path.join(o, G, 'times.tsv'); ls = open(t).read().split('\n'); k = 0
        for x, l in enumerate(ls):
            v = l.split('\t')
            if len(v) >= 7 and v[0] == rid and v[2] == text and v[4] == arm: v[6] = str(int(round(float(v[6]) * f))); ls[x] = '\t'.join(v); k += 1
        assert k == L, (rid, text, k); open(t, 'w').write('\n'.join(ls))
    fresh_loss = lambda o: scale(o, ids[2]); old_loss = lambda o: scale(o, ids[0])
    def pre_fail(o):   # the state a failed pre71.sh leaves: its FAIL line, and the job stops before `build`
        open(os.path.join(o, G, 'pre', 'pre.txt'), 'w').write('pre %s COMPLETE rows 3 answers-fail 1 jumps-off 0 gated yes verdict FAIL\n' % G)
    def no_pre(o): os.remove(os.path.join(o, G, 'pre', 'pre.txt'))
    LOSSP = 'ta=1.0,tb=1.0,tn=1.0,tn@prose=1.5'             # E loses 50 % on prose (the stub is per leg: all 3 rows, 3 cells)
    VOIDN = 'ta=1.0,tb=1.0,tn=1.0,tb@source=1.1'            # a 10 % null on `source`, every row: that text VOID
    # (tag, stub by leg, plant, the closing line wanted, extra checks over the lines)
    cases = [
        ('holds', {}, None, 'HOLDS', [('VERDICT r71 %s HOLDS' % G, 1), ('VERDICT r71 %s HOLDS' % C, 1),
                                      ('VERDICT r71 %s FRESH HOLDS' % G, 1), ('VERDICT r71 FRESH FINAL HOLDS', 1)]),
        ('fails', {G: LOSSP}, None, 'FAILS 3', [('LOSS %s %s prose' % (G, ids[0]), 1), ('VERDICT r71 %s FRESH FAILS 1' % G, 1)]),
        # R-71 R-0 item 2: the fresh rows by themselves (a row's figures scaled in the gcc leg's times.tsv)
        ('freshloss', {}, fresh_loss, 'FAILS 1', [('VERDICT r71 %s FRESH FAILS 1' % G, 1), ('VERDICT r71 FRESH FINAL FAILS 1', 1),
                                                   ('LOSS %s %s prose' % (G, ids[2]), 1)]),
        ('oldloss', {}, old_loss, 'FAILS 1', [('VERDICT r71 %s FRESH HOLDS' % G, 1), ('VERDICT r71 FRESH FINAL HOLDS', 1)]),
        ('nofresh', {}, None, 'STOP the fresh rows', [('VERDICT r71 %s FRESH STOP the population has no fresh row' % G, 1),
                                                       ('VERDICT r71 %s HOLDS' % G, 1)]),
        ('clangloss', {C: LOSSP}, None, 'HOLDS', [('LOSS %s %s prose' % (C, ids[0]), 1), ('VERDICT r71 %s HOLDS' % G, 1)]),
        ('void', {G: VOIDN}, None, 'VOID %s:source' % G, []),
        ('voidclang', {C: VOIDN}, None, 'VOID %s:source' % C, []),
        # TIMING-5: DONE WHEN literally: a loss held in 2 of 4 groups (layouts 0,1 at 1.5, 2,3 at 1.05: median 1.275) FAILS
        ('twoofour', {G: EQ + ',tn@prose@0=1.5,tn@prose@1=1.5,tn@prose@2=1.05,tn@prose@3=1.05'}, None, 'FAILS 3',
         [('LOSS %s %s prose' % (G, ids[0]), 1), ('suspected placement', 1)]),
        # TIMING-8: exactly at the bars is not "more than": 0.10 (1.0 -> 1.1) and 5 % (4.0 -> 4.2); just over them loses
        ('atbar', {G: 'ta=1.0,tb=1.0,tn=1.0,tn@prose=1.1,ta@log=4.0,tb@log=4.0,tn@log=4.2'}, None, 'HOLDS', [('LOSS ', 0)]),
        ('overbar', {G: 'ta=1.0,tb=1.0,tn=1.0,tn@prose=1.101,ta@log=4.0,tb@log=4.0,tn@log=4.201'}, None, 'FAILS 6', []),
        # within the noise: B2 differs from B by 0.3 in one group, N - B = 0.2: UNDECIDED, not a loss
        ('undecided', {G: EQ + ',tn@prose=1.2,tb@prose@0=1.3'}, None, 'HOLDS', [('UNDECIDED %s %s prose' % (G, ids[0]), 1)]),
        # TIMING-4: completeness from the EXPECTED key set
        ('droprow', {}, drop_row, 'STOP', [('VERDICT r71 %s STOP rows: 1 of the population missing (%s)' % (G, ids[1]), 1)]),
        ('extrarow', {}, extra_row, 'STOP', [('VERDICT r71 %s STOP rows: 0 of the population missing (), 1 not in it (Xnotinpop)' % (G,), 1)]),
        ('dropline', {G: LOSSP}, drop_line, 'STOP', [('VERDICT r71 %s STOP keys: 1 missing (%s prose tn 2)' % (G, ids[0]), 1)]),
        # TIMING-9: the BAD state a real leg reaches names its cause
        ('bad', {}, bad_build, 'STOP', [('VERDICT r71 %s STOP answers %s' % (G, ids[0]), 1)]),
        ('census', {}, census, 'STOP', [('VERDICT r71 %s STOP census %s' % (G, ids[0]), 1)]),
        # r451 RULE-4: the pre-checks (pre71.sh) are read first; a failed or missing pre.txt is a STOP naming it
        ('prefail', {G: LOSSP}, pre_fail, 'STOP', [('VERDICT r71 %s STOP pre-checks: pre %s COMPLETE rows 3 answers-fail 1' % (G, G), 1), ('LOSS ', 0)]),
        ('nopre', {}, no_pre, 'STOP', [('VERDICT r71 %s STOP pre-checks: ' % G, 1)]),
        # TIMING-7: both legs read; a shared-field difference STOPs every leg, in either argv order
        ('nolegs', {}, nolegs, 'STOP', [('VERDICT r71 %s STOP' % C, 1), ('VERDICT r71 %s HOLDS' % G, 1)]),
        ('differ', {}, differ, 'STOP', [('VERDICT r71 %s STOP the legs differ' % G, 1), ('VERDICT r71 %s STOP the legs differ' % C, 1)]),
        ('differrev', {}, differ, 'STOP', [('VERDICT r71 %s STOP the legs differ' % G, 1), ('VERDICT r71 %s STOP the legs differ' % C, 1)]),
        ('oneleg', {}, None, 'STOP the reader needs one gcc* and one clang* leg', []),
        # TIMING-6: STOP > FAIL > VOID > HOLDS, one case a pair (FAIL>HOLDS is `fails`, VOID>HOLDS `void`, STOP>HOLDS `bad`)
        ('stop>fail', {G: LOSSP}, census, 'STOP', [('LOSS ', 0)]),
        ('stop>void', {G: VOIDN}, census, 'STOP', []),
        ('stopclang>fail', {G: LOSSP}, nolegs, 'STOP', [('LOSS %s %s prose' % (G, ids[0]), 1)]),
        ('fail>void', {G: LOSSP + ',tb@source=1.1'}, None, 'FAILS 3', [('VERDICT r71 %s FAILS 3' % G, 1)]),
        ('fail>voidclang', {G: LOSSP, C: VOIDN}, None, 'FAILS 3', [('VERDICT r71 %s VOID source' % C, 1)]),
        # a loss on a VOID text is not a FAIL: listed, and the text is VOID
        ('lossonvoid', {G: 'ta=1.0,tb=1.0,tn=1.0,tn@source=1.5,tb@source=1.1'}, None, 'VOID %s:source' % G, [('on a VOID text', 1)]),
    ]
    ok = n = 0
    for tag, stub, plant, want, extra in cases:
        n += 1
        o, dirs = leg(tag, stub)
        if plant: plant(o)
        if tag == 'differrev': dirs = dirs[::-1]
        if tag == 'oneleg': dirs = dirs[:1]
        PP = PNF if tag == 'nofresh' else P
        got = []; last = verdict(dirs, got.append, PP, L)
        good = last.startswith('VERDICT r71 FINAL ' + want)
        for pre, k in extra:   # a line STARTING with pre (a listing or verdict line), else a line CONTAINING it; k = wanted or not
            hit = any(l.startswith(pre) if pre.split()[0] in ('LOSS', 'VERDICT', 'UNDECIDED') else pre in l for l in got)
            good = good and hit == bool(k)
        rc = subprocess.run([sys.executable, '-I', os.path.abspath(__file__), '--pop', PP, '--layouts', str(L), *dirs], capture_output=True).returncode
        good = good and (rc == 0) == (want == 'HOLDS')
        ok += good; print('selftest %-15s %s  (%s)' % (tag, 'ok' if good else 'WRONG', last))
        if not good: print('\n'.join('    ' + l for l in got))
    # ---- r451 RULE-3: CRAFTED populations (>= 20 fresh rows), where the whole leg's and the fresh rows' VOID DIFFER --------
    # (the 3 real rows cannot build them: their 95th percentile is the max over 3 cells). Leg dirs in the writer's format
    # (review r451's rule/tools/craft.py shape): 40 old rows (src fresh) + 20 fresh (src fresh71), six texts, no fill/words.
    TX = ('prose', 'log', 'source', 'records', 'shfox', 'shmix')
    def craft(tag, nold, nfresh, mult):
        o = os.path.join(scr, 'craft', tag); shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
        rids = ['O%03d' % i for i in range(nold)] + ['N%03d' % i for i in range(nfresh)]; pp = os.path.join(o, 'pop.tsv')
        open(pp, 'w').write('id\tsrc\tset\tenc\ticase\tfill\twords\talso\tpattern_esc\n' + ''.join(
            '%s\t%s\tdef\tbyte\t0\t-\t-\t-\tx%s\n' % (i, 'fresh' if i[0] == 'O' else 'fresh71', i) for i in rids))
        ds = []
        for lg in (G, C):
            d = os.path.join(o, lg); os.makedirs(d + '/pre'); ds.append(d); m = mult.get(lg, lambda *a: 1.0)
            open(d + '/pre/pre.txt', 'w').write('pre %s COMPLETE rows %d answers-fail 0 jumps-off 0 gated yes verdict ok\n' % (lg, len(rids)))
            for i in rids:
                os.makedirs(os.path.join(d, i)); json.dump({'bytes': {t: 1000 for t in TX}, 'census': 'ok'}, open(os.path.join(d, i, 'args.json'), 'w'))
                open(os.path.join(d, i, 'check.txt'), 'w').write('ok\n')
            open(d + '/shared.txt', 'w').write('same\n'); open(d + '/leg.txt', 'w').write('leg %s\nlayouts %d\nbad 0\nvoid_layouts 0\n' % (lg, L))
            open(d + '/times.tsv', 'w').write(''.join('%s\t%d\t%s\t0\t%s\t0\t%.3f\n' % (i, j, t, a, 1000.0 * m(i, t, a, j))
                                                     for i in rids for t in TX for a in ARMS for j in range(L)))
        return pp, ds
    old10 = lambda i, t, a: t == 'prose' and a == 'tb' and i[0] == 'O' and int(i[1:]) < 10   # VOID prose over the whole leg only
    crafted = [
        # RULE-1: prose VOID over the whole leg (10 noisy old rows), not over the 20 fresh; a fresh row loses 50 % on prose
        ('c1voidfreshfail', 40, 20, {G: lambda i, t, a, j: 1.05 if old10(i, t, a) else 1.5 if (i, t, a) == ('N000', 'prose', 'tn') else 1.0},
         'FAILS 1', [('VERDICT r71 %s VOID prose' % G, 1), ('VERDICT r71 %s FRESH FAILS 1' % G, 1)]),
        # RULE-2: gcc whole HOLDS, gcc FRESH VOID on shfox (2 of 20 fresh rows noisy); clang whole VOID source: both named
        ('c2freshvoidnamed', 40, 20, {G: lambda i, t, a, j: 1.05 if (t, a) == ('shfox', 'tb') and i in ('N000', 'N001') else 1.0,
                                      C: lambda i, t, a, j: 1.1 if (t, a) == ('source', 'tb') else 1.0},
         'VOID %s:shfox %s:source' % (G, C), [('VERDICT r71 %s HOLDS' % G, 1), ('VERDICT r71 %s FRESH VOID shfox' % G, 1)]),
        # the FRESH STOP over a leg that FAILS: no fresh row, a gcc loss
        ('c3nofreshfail', 10, 0, {G: lambda i, t, a, j: 1.5 if (i, t, a) == ('O000', 'prose', 'tn') else 1.0},
         'STOP the fresh rows', [('VERDICT r71 %s FAILS 1' % G, 1)]),
        # control (the fresh rows' OWN VOID): whole prose VOID from old rows, the loss on an old row: FRESH HOLDS, FINAL VOID
        ('c4ownvoid', 40, 20, {G: lambda i, t, a, j: 1.05 if old10(i, t, a) else 1.5 if (i, t, a) == ('O020', 'prose', 'tn') else 1.0},
         'VOID %s:prose' % G, [('VERDICT r71 %s FRESH HOLDS' % G, 1), ('VERDICT r71 FRESH FINAL HOLDS', 1)]),
        # a fresh-only VOID over a whole HOLDS on both legs: the closing line is VOID, never HOLDS
        ('c5freshonlyvoid', 40, 20, {G: lambda i, t, a, j: 1.05 if (t, a) == ('shfox', 'tb') and i in ('N000', 'N001') else 1.0},
         'VOID %s:shfox' % G, [('VERDICT r71 %s HOLDS' % G, 1), ('VERDICT r71 %s HOLDS' % C, 1)]),
        # FAILS counts the DISTINCT gcc cells failing on either line: an old-row loss on log (whole) + the c1 fresh loss (FRESH)
        ('c6failunion', 40, 20, {G: lambda i, t, a, j: 1.05 if old10(i, t, a) else 1.5 if (i, t, a) in (('N000', 'prose', 'tn'), ('O030', 'log', 'tn')) else 1.0},
         'FAILS 2', [('VERDICT r71 %s FAILS 1' % G, 1), ('VERDICT r71 %s FRESH FAILS 1' % G, 1)]),
    ]
    for tag, nold, nfresh, mult, want, extra in crafted:
        n += 1
        pp, dirs = craft(tag, nold, nfresh, mult)
        got = []; last = verdict(dirs, got.append, pp, L)
        good = last == 'VERDICT r71 FINAL ' + want if not want.startswith('STOP') else last.startswith('VERDICT r71 FINAL ' + want)
        for pre, k in extra: good = good and any(l.startswith(pre) for l in got) == bool(k)
        rc = subprocess.run([sys.executable, '-I', os.path.abspath(__file__), '--pop', pp, '--layouts', str(L), *dirs], capture_output=True).returncode
        good = good and (rc == 0) == (want == 'HOLDS')
        ok += good; print('selftest %-15s %s  (%s)' % (tag, 'ok' if good else 'WRONG', last))
        if not good: print('\n'.join('    ' + l for l in got))
    print('selftest: %d of %d' % (ok, n)); return ok == n


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--selftest': sys.exit(0 if selftest(a[1]) else 1)
    pop, L = None, 16
    while a and a[0] in ('--pop', '--layouts'):
        if a[0] == '--pop': pop = a[1]
        else: L = int(a[1])
        a = a[2:]
    last = verdict(a, pop=pop, L=L); sys.exit(0 if last == 'VERDICT r71 FINAL HOLDS' else 1)
