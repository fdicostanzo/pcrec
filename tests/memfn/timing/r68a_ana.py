"""r68a: the analysis of R-68 (a)'s timing: docs/dev/lanes/r68time_rule.md rev 3.1 (FROZEN at 8243307c3), carried out; where
this file and the rule differ, the rule holds.

  python3 -I -B r68a_ana.py leg DIR LEG          one leg's status, `LEGSTATUS LEG PASS|FAIL <marks>|VOID <why>|INCOMPLETE <why>|
                                                 VETO <cause>|UNREAD <why>|CLEAR` (the job's rerun decision)
  python3 -I -B r68a_ana.py judgedsha JUDGED.tsv  the judged-row sha256 (R-8; the manifest's and the reader's one definition)
  python3 -I -B r68a_ana.py legverdict DIR LEG   the leg job's own line `VERDICT a leg LEG <status> [why]` (R-3)
  python3 -I -B r68a_ana.py verdict DIR [DIR..] [--out D]  THE READER (R-3): every leg of every DIR (the x86 box's run and the Mac's): DIR0/result.tsv,
                                                 DIR0/slower.tsv, DIR0/over110.tsv, DIR0/report.txt; the verdict lines on stdout
  python3 -I -B r68a_ana.py answers ROWS T..   the pre-timing answer pass (RED on any two answers of a pattern on a text)
  python3 -I -B r68a_ana.py --selftest           plants each mark's failure, VOID, VOID beside a measured loss (FREEZE-7),
                                                 INCOMPLETE (missing rounds, multiplexing, floors), RED, a veto, an UNREAD veto
                                                 leg and the fixed point, and checks each verdict line
  add `--smoke` (the job's --smoke only): the rounds and placements are the smoke's, the floors are not applied, and every
  verdict line is printed as `SMOKE VERDICT ...` (never read as the run's).

INPUTS of a DIR (written by r68a_job.sh): manifest.txt (the SHARED inputs only, byte-equal across every leg dir: R-12),
leg.txt (the leg's own facts: its name, compiler, not-before, the rows it times apart; read per leg, never compared), params.tsv (rounds, placements), rows.tsv (id kind stratum rank sites pattern_esc ..),
texts.tsv (id TAB texts), legs.tsv (leg role compiler unit times judged census), each leg's times file (r68a_ptime.py lines),
judged-LEG.tsv and the census line (r68a_census.py), sizes-LEG.tsv (id H_bytes W_bytes: mark F).

THE RULE, as carried out here:
- cell = (row, text, leg); per arm and placement the median over its rounds; the arm's figure the mean of the four placements,
  its spread their min..max; the cell ratio W / H. The figure: cy (cycles a byte, x86 perf) or ns (the Mac), a call for short.
- the null per (leg, text): the nearest-rank 95th percentile (the ceil(0.95 n)-th smallest) over M's judged rows of |log(H2/H)|,
  as exp(q) - 1; for short the same percentile of |H2 - H| a call over the median H a call. The second null: the same over N's
  judged rows of |log(W/H)| (short: |W - H| over the median H); printed, never in a mark.
- mean = geometric mean over M's judged rows of the cell ratios on that text; a row's natural = the geometric mean of its four
  natural cells; mean natural = the geometric mean of those; allowance p % = max(1, floor(p x cells)).
- A: mean none <= 0.85 AND mean natural <= 0.95.  B: each text's mean <= 1.03.
  C: natural cells over 1.10 at most max(1, floor(0.02 x natural cells)), none over 1.20.  D: cells of dense, near, freq, short
  over 1.25 at most max(1, floor(0.05 x those cells)), none over 1.50.  E: each stratum's mean natural over its own judged rows
  <= 1.03.  F: size, printed.
- VOID (leg, text): the null over 5 % (short: over 5 % of the median call). FREEZE-7's order: a mark that fails over cells whose
  nulls hold is a measured loss, a DROP whatever else is VOID; otherwise a band-leg with a VOID text is VOID. Here a mark is
  computed over the HELD texts' cells only (no VOID text's cell is read, none is loosened), so a mark that fails there is that
  measured loss. The fixed point: in the x86 gcc -O2 leg, `\\b(\\w\\w)\\b` groups-on W/H on `none` over 0.40 (or not timed)
  VOIDs the leg before any mark is read.
- GAP-FILL 1 (R-8, main, 2026-12-30; changes no mark): a text with under 4 judged M rows makes THE LEG VOID (`VOID text T has
  N judged rows, under 4 (R-8)`), and the leg's VOID re-run applies; a mark never drops a text silently, a HOLDS never misses one.
- INCOMPLETE (the leg VOID, no line from it): M under 40 or N under 20 judged rows, an M stratum under 8; any (row, text, arm,
  placement) of a judged cell without its rounds (read against the census's judged rows and texts.tsv); perf multiplexing
  (flags bit 1) in the leg; a line this file cannot parse.
- RED (the whole run): two programs of a pattern that disagree on any answer (match count, hash) on a text, across every arm,
  placement, compiler and level, the fixed point's two programs included; or a driver pass whose answer moved (flags bit 2).
- deciding legs x86-gcc-O2, x86-clang-O2; veto legs x86-gcc-O3, x86-clang-O3, mac-gcc-O2, mac-clang-O2. A veto: mean none over
  1.03, or any text's mean over 1.05, or more than 5 % of natural cells over 1.15 (or RED). A veto leg VOID or INCOMPLETE, or not
  run, is UNREAD: (a) cannot land until it is read.
- `VERDICT a <compiler> LAND | DROP <marks> | VOID <why>`; `VETO <leg> <cause>`; `UNREAD <leg> <why>`; `VERDICT a FACT LAND |
  STOP <why>` last, LAND only when both compilers' lines are LAND and no VETO or UNREAD line stands. `DROP A` alone is "a gain
  under 5 %, no loss measured" (R-10, FREEZE-8 ii), printed as such, never a "new rule on new rows" event."""
import math, os, statistics as st, sys

NAT = ('prose', 'log', 'source', 'records'); MADE = ('none', 'late', 'dense', 'near', 'freq', 'short')
TEXTS = MADE + NAT; DMARK = ('dense', 'near', 'freq', 'short')
STRATA = ('W/tab', 'R/tab', 'W/cmp', 'R/cmp')
DECIDE = {'gcc': 'x86-gcc-O2', 'clang': 'x86-clang-O2'}
VETO_LEGS = ('x86-gcc-O3', 'x86-clang-O3', 'mac-gcc-O2', 'mac-clang-O2')
SMOKE = '--smoke' in sys.argv
OUTDIR = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None


def tname(t):
    t = os.path.basename(t)
    return 'freq' if t == 'freq.set' else t


def gm(xs):
    xs = list(xs)
    return math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else float('nan')


def q95(xs):
    xs = sorted(xs)
    return xs[max(0, math.ceil(0.95 * len(xs)) - 1)] if xs else float('nan')


def allow(p, n):
    return max(1, math.floor(p * n))


def read_tsv(p):
    L = [l.rstrip('\n').split('\t') for l in open(p, encoding='latin-1') if l.strip() and not l.startswith('#')]
    return [dict(zip(L[0], x)) for x in L[1:]]


class Run:
    """one DIR"""

    def __init__(self, d):
        self.d = d
        self.params = {r['key']: r['value'] for r in read_tsv(d + '/params.tsv')}
        self.rounds = int(self.params['rounds']); self.lays = [int(x) for x in self.params['placements'].split(',')]
        self.rows = {r['id']: r for r in read_tsv(d + '/rows.tsv')}
        self.texts = {}
        for l in open(d + '/texts.tsv'):
            if l.strip():
                i, t = l.rstrip('\n').split('\t'); self.texts[i] = [tname(x) for x in t.split()]
        self.legs = {r['leg']: r for r in read_tsv(d + '/legs.tsv')}


class Leg:
    def __init__(self, run, leg):
        self.run = run; self.name = leg; L = run.legs[leg]
        self.unit = L['unit']; self.col = 10 if self.unit == 'cy' else 14     # after r68:ID ARM ROUND Z: text units .. cy(10) .. ns(14)
        self.judged = read_tsv(os.path.join(run.d, L['judged']))
        ap = os.path.join(run.d, L.get('apart') or 'apart-%s.tsv' % leg)
        self.apart = read_tsv(ap) if os.path.exists(ap) else []   # R-9 1: dropped only by other legs, timed here, never judged
        self.census = open(os.path.join(run.d, L['census'])).read().strip()
        self.inc, self.fig, self.ans, self.flagsmux = [], {}, {}, 0
        raw = {}
        unpars = 0
        for l in open(os.path.join(run.d, L['times']), encoding='latin-1'):
            p = l.rstrip('\n').split('\t')
            try:
                assert p[0].startswith('r68:') and len(p) == 15
                i, a, k, z, t = p[0][4:], p[1], int(p[2]), int(p[3]), tname(p[4])
                m, h, fl, v = int(p[6]), p[7], int(p[9]), float(p[self.col])
            except (AssertionError, ValueError, IndexError):
                unpars += 1; continue
            if fl & 1:
                self.flagsmux += 1
            if fl & 2:
                self.ans.setdefault(('MOVED', i, t), set()).add((a, k, z))
            raw.setdefault((i, t, a, z), []).append(v)
            self.ans.setdefault((run.rows[i]['pattern_esc'] if i in run.rows else i, t), set()).add((m, h))
        if unpars:
            self.inc.append('%d result lines not parsed' % unpars)
        if self.flagsmux:
            self.inc.append('perf multiplexing below 100 %% in %d lines' % self.flagsmux)
        self.raw = raw
        for (i, t, a, z), v in raw.items():
            self.fig.setdefault((i, t, a), {})[z] = st.median(v)
        self.M = [r for r in self.judged if r['group'] == 'M']; self.N = [r for r in self.judged if r['group'] == 'N']
        if not SMOKE:
            per = {s: sum(r['stratum'] == s for r in self.M) for s in STRATA}
            if len(self.M) < 40:
                self.inc.append('M judged %d under 40' % len(self.M))
            if len(self.N) < 20:
                self.inc.append('N judged %d under 20' % len(self.N))
            for s, n in per.items():
                if n < 8:
                    self.inc.append('stratum %s judged %d under 8 (mark E, FREEZE-3)' % (s, n))
        if 'INCOMPLETE' in self.census and not SMOKE:
            self.inc.append('census: ' + self.census.split('INCOMPLETE', 1)[1].strip())
        miss = 0
        for r in self.judged:
            for t in run.texts.get(r['id'], []):
                for a in ('H', 'W', 'H2'):
                    for z in run.lays:
                        if len(raw.get((r['id'], t, a, z), [])) < run.rounds:
                            miss += 1
            if r['id'] not in run.texts:
                miss += 1
        if miss:
            self.inc.append('%d (row, text, arm, placement) of judged cells without their %d rounds' % (miss, run.rounds))
        self.null, self.null2 = {}, {}
        for t in TEXTS:
            self.null[t] = self._null(self.M, t, 'H2'); self.null2[t] = self._null(self.N, t, 'W')

    def arm(self, i, t, a):
        f = self.fig.get((i, t, a))
        if not f or len(f) < len(self.run.lays):
            return None
        v = [f[z] for z in self.run.lays]
        return sum(v) / len(v), min(v), max(v)

    def ratio(self, i, t, num='W', den='H'):
        x, y = self.arm(i, t, num), self.arm(i, t, den)
        return x[0] / y[0] if x and y and y[0] > 0 and x[0] > 0 else None

    def _null(self, rows, t, other):
        if t == 'short':
            d, hs = [], []
            for r in rows:
                h, o = self.arm(r['id'], t, 'H'), self.arm(r['id'], t, other)
                if h and o:
                    d.append(abs(o[0] - h[0])); hs.append(h[0])
            return q95(d) / st.median(hs) if d else None
        v = [abs(math.log(x)) for x in (self.ratio(r['id'], t, other, 'H') for r in rows) if x]
        return math.exp(q95(v)) - 1 if v else None

    def thin_texts(self):
        """GAP-FILL 1 (R-8): the texts with under 4 judged M rows timed on them"""
        return [(t, self.text_mean(self.M, t)[1]) for t in TEXTS if self.text_mean(self.M, t)[1] < 4]

    def findings(self):
        """R-9 1: a row timed apart (dropped only by OTHER legs) whose W/H crosses the 1.05 veto line on a text here: a
        FINDING for main, never a mark -> [(id, text, ratio, dropped_by)]"""
        out = []
        for r in self.apart:
            for t in self.run.texts.get(r['id'], []):
                x = self.ratio(r['id'], t)
                if x is not None and x > 1.05:
                    out.append((r['id'], t, x, r.get('dropped_by', '?')))
        return out

    def finding_lines(self, P):
        return ['%s a FINDING %s row %s W/H on %s %.3f over 1.05 (timed apart: dropped by %s, not judged; for main, R-9)' % (
            P, self.name, i, t, x, by) for i, t, x, by in self.findings()]

    def void_texts(self):
        return [t for t in TEXTS if self.null[t] is not None and self.null[t] > 0.05]

    def cells(self, rows, texts):
        return [(r, t, self.ratio(r['id'], t)) for r in rows for t in texts if t in self.run.texts.get(r['id'], []) and self.ratio(r['id'], t)]

    def text_mean(self, rows, t):
        v = [x for _, _, x in self.cells(rows, (t,))]
        return (gm(v), len(v)) if v else (None, 0)

    def mean_natural(self, rows, held):
        nt = [t for t in NAT if t in held]
        rn = []
        for r in rows:
            v = [x for _, _, x in self.cells([r], nt)]
            if v:
                rn.append(gm(v))
        return gm(rn) if rn else None

    def marks(self, rows=None, held=None):
        """{mark: (holds, text)} over `rows` (M's judged by default), reading only the `held` texts"""
        rows = self.M if rows is None else rows; held = set(TEXTS) - set(self.void_texts()) if held is None else held
        out = {}
        mn, nn = self.text_mean(rows, 'none'); mnat = self.mean_natural(rows, held)
        if 'none' in held and mn is not None and mnat is not None:
            out['A'] = (mn <= 0.85 and mnat <= 0.95, 'mean none %.3f (<= 0.85), mean natural %.3f (<= 0.95)' % (mn, mnat))
        elif mnat is not None:   # none VOID: FREEZE-7, a mark failing over its held cells still counts
            out['A'] = (mnat <= 0.95, 'mean natural %.3f (<= 0.95); none not read (VOID)' % mnat)
        bt, bb = [], True
        for t in TEXTS:
            m, n = self.text_mean(rows, t)
            if m is None:
                bt.append('%s missing' % t); continue
            if t not in held:
                bt.append('%s %.3f VOID, not read' % (t, m)); continue
            bt.append('%s %.3f' % (t, m)); bb &= m <= 1.03
        cav = [t for t in TEXTS if self.null[t] is not None and 0.02 < self.null[t] <= 0.05]
        out['B'] = (bb, ' '.join(bt) + ('; caveat: null over 2 %% on %s' % ','.join(cav) if cav else ''))
        nc = self.cells(rows, [t for t in NAT if t in held])
        o110 = sum(x > 1.10 for *_, x in nc); o120 = sum(x > 1.20 for *_, x in nc)
        out['C'] = (o110 <= allow(0.02, len(nc)) and o120 == 0, '%d of %d natural cells over 1.10 (allowed %d), %d over 1.20' % (
            o110, len(nc), allow(0.02, len(nc)), o120))
        dc = self.cells(rows, [t for t in DMARK if t in held])
        o125 = sum(x > 1.25 for *_, x in dc); o150 = sum(x > 1.50 for *_, x in dc)
        out['D'] = (o125 <= allow(0.05, len(dc)) and o150 == 0, '%d of %d made cells over 1.25 (allowed %d), %d over 1.50' % (
            o125, len(dc), allow(0.05, len(dc)), o150))
        for s in STRATA:
            sr = [r for r in rows if r['stratum'] == s]
            m = self.mean_natural(sr, held)
            if m is not None:
                out['E[%s]' % s] = (m <= 1.03, 'stratum %s: %d rows, mean natural %.3f (<= 1.03)' % (s, len(sr), m))
        return out

    def fixed_point(self):
        """groups-on W/H on none, and the cycles line"""
        r = self.ratio('fp_g', 'none')
        return r

    def fmt_cell(self, i, t):
        h, w = self.arm(i, t, 'H'), self.arm(i, t, 'W')
        if not h or not w:
            return '%s: not timed' % t
        n = self.null.get(t)
        u = 'cycles' if self.unit == 'cy' else 'ns'
        s = '%s: H %s (%s..%s) W %s (%s..%s) %.2f' % (t, f2(h[0]), f2(h[1]), f2(h[2]), f2(w[0]), f2(w[1]), f2(w[2]), w[0] / h[0])
        if n is not None:
            s += '; null %.1f %%, %s %s' % (100 * n, f2(n * h[0]), u)
        return s

    def status(self, red):
        """deciding: PASS / FAIL marks / VOID why / INCOMPLETE why; veto: VETO cause / UNREAD why / CLEAR"""
        if red:
            return ('VOID', 'RED')
        veto = self.name not in DECIDE.values()
        if self.inc:
            return ('UNREAD' if veto else 'INCOMPLETE', '; '.join(self.inc))
        thin = [] if SMOKE else self.thin_texts()
        if thin:   # GAP-FILL 1 (R-8): the leg VOID, a deciding leg and a veto leg alike; its VOID re-run applies
            return ('VOID', '; '.join('text %s has %d judged rows, under 4 (R-8)' % x for x in thin))
        if self.name == DECIDE['gcc']:
            fp = self.fixed_point()
            if fp is None or fp > 0.40:
                return ('VOID', 'fixed point W/H on none %s over 0.40: the rig does not reproduce main\'s reading' % (
                    'not timed' if fp is None else '%.2f' % fp))
        vt = self.void_texts()
        held = set(TEXTS) - set(vt)
        if veto:
            c = []
            mn, nn = self.text_mean(self.M, 'none')
            if 'none' in held and mn is not None and mn > 1.03:
                c.append('mean none %.3f over 1.03' % mn)
            for t in TEXTS:
                m, n = self.text_mean(self.M, t)
                if t in held and m is not None and m > 1.05:
                    c.append('mean %s %.3f over 1.05' % (t, m))
            nc = self.cells(self.M, [t for t in NAT if t in held])
            o = sum(x > 1.15 for *_, x in nc)
            if nc and o > 0.05 * len(nc):
                c.append('%d of %d natural cells over 1.15 (more than 5 %%)' % (o, len(nc)))
            if c:
                return ('VETO', '; '.join(c))
            if vt:
                return ('UNREAD', 'null over 5 %% on %s' % ','.join(vt))
            return ('CLEAR', '')
        mk = self.marks(held=held)
        bad = [k for k, (ok, _) in mk.items() if not ok]
        if bad:
            return ('FAIL', ' '.join(bad))
        if vt:
            return ('VOID', 'null over 5 %% on %s' % ','.join(vt))
        return ('PASS', '')


def f2(x):
    return '{:,.0f}'.format(x) if x >= 100 else '{:,.2f}'.format(x)


def red_of(legs):
    """RED: per (pattern, text), every (matches, hash) seen across every leg's lines must be one"""
    seen, why = {}, []
    for lg in legs:
        for k, v in lg.ans.items():
            if k[0] == 'MOVED':
                why.append('%s: %s on %s: the answer moved between passes (%s)' % (lg.name, k[1], k[2], sorted(v)[:2]))
                continue
            seen.setdefault(k, set()).update(v)
    for k, v in seen.items():
        if len(v) > 1:
            why.append('pattern %s on %s: %d different answers %s' % (k[0], k[1], len(v), sorted(v)[:3]))
    return why


def legs_of(dirs):
    out = []
    for d in dirs:
        R = Run(d)
        for lg in R.legs:
            out.append(Leg(R, lg))
    return out


def hop_wins(lg):
    """FREEZE-10: M rows and corpus sites where W/H > 1 + null on any text"""
    def wins(i):
        return any((x := lg.ratio(i, t)) is not None and lg.null.get(t) is not None and x > 1 + lg.null[t]
                   for t in lg.run.texts.get(i, []))
    m = sum(wins(r['id']) for r in lg.M)
    cr = [r for r in lg.run.rows.values() if r['kind'] in ('CR', 'FP') and r['sites'] != '0']
    sites = sum(int(r['sites']) for r in cr); ws = sum(int(r['sites']) for r in cr if wins(r['id']))
    return 'hop wins (W/H > 1 + null on any text): %d of %d M rows, %d of %d corpus sites' % (m, len(lg.M), ws, sites)


def judged_sha(path):
    """the judged-row sha256 (R-8): the judged row ids, sorted, one a line; the ONE definition (the job's manifest calls it)"""
    import hashlib
    ids = sorted(r['id'] for r in read_tsv(path))
    return hashlib.sha256(''.join(i + '\n' for i in ids).encode()).hexdigest()


def leg_facts(d):
    """{key: value} of a leg dir's leg.txt (R-12: the leg's own facts, apart from the shared manifest), or None"""
    p = os.path.join(d, 'leg.txt')
    if not os.path.exists(p):
        return None
    return dict(l.rstrip('\n').split(' ', 1) for l in open(p) if ' ' in l and not l.startswith('#'))


def same_inputs(dirs):
    """the reader's check that every leg dir timed one commit and one set of texts (R-3; R-12: manifest.txt holds ONLY
    the shared inputs, compared byte for byte; each leg's own facts are in leg.txt, read per leg and never compared)"""
    why = []
    for d in dirs:
        lf = leg_facts(d)
        names = set(Run(d).legs)
        if lf is None:
            why.append('leg.txt missing in %s' % d)
        elif lf.get('leg') not in names:
            why.append('%s: leg.txt names leg %s, legs.tsv %s' % (d, lf.get('leg'), ' '.join(sorted(names))))
    def rd(d, f):
        p = os.path.join(d, f)
        return open(p).read() if os.path.exists(p) else None
    for f, what in (('manifest.txt', 'the commit and the timed texts (manifest.txt)'), ('texts.sha256', 'the natural texts'),
                    ('bundle/texts_sha.tsv', 'the made texts'), ('texts_manifest.txt', 'the texts manifest')):
        v = {d: rd(d, f) for d in dirs}
        if any(x is None for x in v.values()):
            why.append('%s missing in %s' % (f, ' '.join(d for d, x in v.items() if x is None)))
        elif len(set(v.values())) > 1:
            why.append('%s differ between the leg dirs' % what)
    return why


def verdict(dirs, quiet=False):
    legs = legs_of(dirs)
    js = {lg.name: judged_sha(os.path.join(lg.run.d, lg.run.legs[lg.name]['judged'])) for lg in legs}
    jl = ['# judged rows sha256 %s %s' % (n, h) for n, h in sorted(js.items())]
    if len(set(js.values())) > 1:   # R-8: the judged set is ONE set
        return jl + ['VERDICT a FACT STOP the legs judged different row sets (R-8: one judged set): ' + ' '.join(
            '%s=%s' % (n, h[:12]) for n, h in sorted(js.items()))]
    if len(dirs) > 1:   # R-12: the smoke's legs too (one box, one commit: they share every input)
        bad = same_inputs(dirs)
        if bad:
            return jl + ['VERDICT a FACT STOP the legs differ: ' + '; '.join(bad)]
    names = [lg.name for lg in legs]
    if len(set(names)) < len(names):
        return ['VERDICT a FACT STOP a leg is given twice: ' + ' '.join(sorted({n for n in names if names.count(n) > 1}))]
    byname = {lg.name: lg for lg in legs}
    red = red_of(legs)
    P = 'SMOKE VERDICT' if SMOKE else 'VERDICT'
    lines, rep = list(jl), []
    st_ = {lg.name: lg.status(red) for lg in legs}
    for c, ln in DECIDE.items():
        lg = byname.get(ln)
        if red:
            v = 'VOID RED'
        elif not lg:
            v = 'VOID %s not run' % ln
        else:
            s, w = st_[ln]
            v = 'LAND' if s == 'PASS' else 'DROP ' + w if s == 'FAIL' else 'VOID %s%s' % ('INCOMPLETE: ' if s == 'INCOMPLETE' else '', w)
        lines.append('%s a %s %s' % (P, c, v))
        if v == 'DROP A':
            lines.append('# DROP A: a gain under 5 %, no loss measured (R-10, FREEZE-8 ii); not a "new rule on new rows" event')
        if lg:
            lines.append('# %s %s' % (c, hop_wins(lg)))
    stand = []
    for ln in VETO_LEGS:
        lg = byname.get(ln)
        if red:
            stand.append('VETO %s wrong answer (RED)' % ln); continue
        if not lg:
            stand.append('UNREAD %s not run' % ln); continue
        s, w = st_[ln]
        if s == 'VETO':
            stand.append('VETO %s %s' % (ln, w))
        elif s == 'UNREAD':
            stand.append('UNREAD %s %s' % (ln, w))
        elif s == 'VOID':
            stand.append('UNREAD %s VOID %s' % (ln, w))
    lines += stand
    cl = [l for l in lines if l.startswith(P + ' a ')]
    if red:
        fact = 'STOP RED: ' + red[0]
    elif all(l.endswith(' LAND') for l in cl) and not stand:
        fact = 'LAND'
    else:
        fact = 'STOP ' + '; '.join([l.split(' a ', 1)[1] for l in cl if not l.endswith(' LAND')] + stand) if (
            [l for l in cl if not l.endswith(' LAND')] or stand) else 'STOP'
    for lg in legs:
        lines += lg.finding_lines(P)
    lines.append('%s a FACT %s' % (P, fact))
    if quiet:
        return lines
    # ------------------------------------------------------------------------------------------------ the files
    d0 = OUTDIR or dirs[0]
    os.makedirs(d0, exist_ok=True)
    with open(d0 + '/result.tsv', 'w') as f, open(d0 + '/slower.tsv', 'w') as g, open(d0 + '/over110.tsv', 'w') as o:
        f.write('leg\tunit\trow\tgroup\tstratum\ttext\tH\tH_min\tH_max\tW\tW_min\tW_max\tH2\tH2_min\tH2_max\tratio\tnull_pct\tnull_abs\tnull2_pct\n')
        g.write('leg\trow\tgroup\ttext\tratio\tnull_pct\tpattern_esc\n'); o.write('leg\trow\ttext\tratio\tcause (D233: read from the machine code, checked by one change; OWED by hand)\n')
        for lg in legs:
            ids = [(r['id'], r['group'], r['stratum']) for r in lg.judged] + [(i, r['kind'], '-') for i, r in lg.run.rows.items() if r['kind'] in ('FP', 'CR')]
            for i, grp, s in ids:
                for t in lg.run.texts.get(i, []):
                    a = [lg.arm(i, t, x) for x in ('H', 'W', 'H2')]
                    if not a[0] or not a[1]:
                        continue
                    n, n2 = lg.null.get(t), lg.null2.get(t)
                    r = a[1][0] / a[0][0]
                    vals = []
                    for x in a:
                        vals += ['%.4f' % y for y in x] if x else ['nan'] * 3
                    f.write('\t'.join([lg.name, lg.unit, i, grp, s, t] + vals + [
                        '%.4f' % r, '%.2f' % (100 * n) if n is not None else 'nan', '%.4f' % (n * a[0][0]) if n is not None else 'nan',
                        '%.2f' % (100 * n2) if n2 is not None else 'nan']) + '\n')
                    if grp in ('M', 'CR', 'FP') and n is not None and r > 1 + n:
                        g.write('%s\t%s\t%s\t%s\t%.4f\t%.2f\t%s\n' % (lg.name, i, grp, t, r, 100 * n, lg.run.rows.get(i, {}).get('pattern_esc', '')))
                    if grp == 'M' and r > 1.10:
                        o.write('%s\t%s\t%s\t%.4f\tOWED\n' % (lg.name, i, t, r))
    for lg in legs:
        s, w = st_[lg.name]
        rep.append('== leg %s (%s, unit %s): %s %s' % (lg.name, lg.run.legs[lg.name]['role'], lg.unit, s, w))
        rep.append('census: ' + lg.census)
        rep.append('nulls (H2/H over M; second null W/H over N): ' + ' '.join(
            '%s %s/%s' % (t, pct(lg.null[t]), pct(lg.null2[t])) for t in TEXTS))
        rep.append('fixed point \\b(\\w\\w)\\b groups on the DFA: ' + ' | '.join(lg.fmt_cell('fp_g', t) for t in lg.run.texts.get('fp_g', [])))
        rep.append('fixed point without groups: ' + ' | '.join(lg.fmt_cell('fp_n', t) for t in lg.run.texts.get('fp_n', [])))
        for k, (ok, txt) in lg.marks().items():
            rep.append('  mark %s %s: %s' % (k, 'holds' if ok else 'FAILS', txt))
        for s_ in STRATA:   # R-14 JOB-4: each stratum's marks A-D over its own judged rows, PRINTED, never judged
            sr = [r for r in lg.M if r['stratum'] == s_]
            if sr:
                mk = lg.marks(sr)
                rep.append('  (printed, not judged) stratum %s, %d rows: %s' % (s_, len(sr), '; '.join(
                    '%s %s (%s)' % (k, 'holds' if mk[k][0] else 'FAILS', mk[k][1]) for k in 'ABCD' if k in mk)))
        for r in lg.apart:   # R-9 1: printed apart, never judged
            rep.append('  (timed apart, not judged: dropped by %s) %s: %s' % (r.get('dropped_by', '?'), r['id'], ' '.join(
                '%s %s' % (t, '%.3f' % lg.ratio(r['id'], t) if lg.ratio(r['id'], t) else '-') for t in lg.run.texts.get(r['id'], []))))
        lo = [r for r in lg.M if float(r['Efail_default']) < 1.4]; hi = [r for r in lg.M if float(r['Efail_default']) >= 1.4]
        for nm, rows in (('E_fail < 1.4', lo), ('E_fail >= 1.4', hi),
                         ('w_walk not B3-B5', [r for r in lg.M if r['w_walk'].split('+')[0] not in ('B3', 'B4', 'B5')])):
            if rows:
                rep.append('  (printed, not judged) %s, %d rows: %s' % (nm, len(rows), ' '.join(
                    '%s=%s' % (k, 'ok' if ok else 'FAILS') for k, (ok, _) in lg.marks(rows).items())))
        sz = os.path.join(lg.run.d, 'sizes-%s.tsv' % lg.name)
        if os.path.exists(sz):
            dd = sorted(int(r['W_bytes']) - int(r['H_bytes']) for r in read_tsv(sz) if r['id'] in {x['id'] for x in lg.M})
            if dd:
                rep.append('  mark F (size, printed): the decline adds a row median %+d bytes, least %+d, most %+d' % (st.median(dd), dd[0], dd[-1]))
        for r in lg.M:
            rep.append('  M %s k=%s maxsh=%s E_fail=%s/%s/%s E_rate=%s m(STOP)=%s M=%s ctx=%s %s %s | %s' % (
                r['id'], r['k'], r['max_sh'], r['Efail_default'], r['Efail_log'], r['Efail_weblog'], r['E_rate'], r['m_stop'],
                r['M'], r['context'], r['stratum'], r['w_walk'], ' | '.join(lg.fmt_cell(r['id'], t) for t in lg.run.texts.get(r['id'], []))))
        rep.append('  corpus report (R-9; a report, not a mark):')
        for i, r in lg.run.rows.items():
            if r['kind'] in ('CR',) or (r['kind'] == 'FP' and i == 'fp_n'):
                rep.append('    %s (%s sites, w_walk %s): %s' % (r['pattern_esc'], r['sites'], r.get('w_walk', '-'),
                                                                 ' | '.join(lg.fmt_cell(i, t) for t in lg.run.texts.get(i, []))))
    if red:
        rep += ['RED ' + x for x in red[:50]]
    open(d0 + '/report.txt', 'w').write('\n'.join(rep + lines) + '\n')
    return lines


def pct(x):
    return '-' if x is None else '%.2f%%' % (100 * x)


def fake_cells(d, ln, timed, hot=''):
    """THE FAKE LEG's timing (r68a_job.sh --selftest-leg only; no driver, no timing): one cell line per (row, arm, text, round,
    placement) of TIMED.tsv, in r68a_ptime.py's form, into d/times-LN.out. W/H: none 0.5, natural 0.9, made 0.95, N 1.0, the
    fixed point fp_g on none 0.2; HOT `row:text:ratio` sets one row's W/H on one text."""
    import random
    P = {r['key']: r['value'] for r in read_tsv(d + '/params.tsv')}
    rounds = int(P['rounds']); lays = [int(x) for x in P['placements'].split(',')]
    rows = {r['id']: r for r in read_tsv(d + '/rows.tsv')}
    hr, ht, hv = (hot.split(':') + ['', '', ''])[:3] if hot else ('', '', '')
    rnd = random.Random(ln)
    with open('%s/times-%s.out' % (d, ln), 'w') as g:
        for l in open(timed):
            i, arms, tx = l.rstrip('\n').split('\t')
            for x in tx.split():
                t = tname(x)
                q = {'none': 0.5}.get(t, 0.9 if t in NAT else 0.95)
                if rows.get(i, {}).get('kind') == 'N':
                    q = 1.0
                if i == 'fp_g' and t == 'none':
                    q = 0.2
                if i == hr and t == ht:
                    q = float(hv)
                for a in arms.split():
                    for z in lays:
                        for k in range(rounds):
                            v = 10.0 * (q if a == 'W' else 1.0) * (1 + rnd.gauss(0, 0.0005))
                            g.write('r68:%s\t%s\t%d\t%d\t%s\t1000\t3\taa\t1\t0\t%.4f\t1\t1\t0\t%.4f\n' % (i, a, k, z, x, v, v))


def leg_main(line=False):
    d, ln = sys.argv[2], sys.argv[3]
    R = Run(d); lg = Leg(R, ln)
    s, w = lg.status(red_of([lg]))
    if line:   # R-3: the leg job's own verdict line (the reader combines the legs into (a)'s)
        for l in lg.finding_lines('SMOKE VERDICT' if SMOKE else 'VERDICT'):
            print(l)
        print('%s a leg %s %s%s' % ('SMOKE VERDICT' if SMOKE else 'VERDICT', ln, s, (' ' + w) if w else ''))
        if lg.name in DECIDE.values() and not lg.inc:
            print('# ' + hop_wins(lg))
    else:
        print('LEGSTATUS', ln, s, w)


# -------------------------------------------------------------------------------------------------------------- selftest
def selftest():
    import random, tempfile
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../lib')); import pcrec_tmproot  # roots tempfile + TMPDIR (scripts/tmpdir.sh), never /tmp
    base = tempfile.mkdtemp(prefix='r68a-ana-selftest.')
    ok = True

    def make(name, legs, plant=None, rounds=3, units=None, seed=None, thin=None, unjudge=(), apart=()):
        d = os.path.join(base, name); os.makedirs(d)
        open(d + '/params.tsv', 'w').write('key\tvalue\nrounds\t%d\nplacements\t0,16,32,48\n' % rounds)
        rows = []
        for k in range(48):
            rows.append(dict(id='m%02d' % k, group='M', kind='M', stratum=STRATA[k % 4], rank=str(k + 1), k='2', max_sh='2',
                             Efail_default='1.3' if k % 2 else '1.5', Efail_log='1', Efail_weblog='1', E_rate='1', m_stop='0.8', M='0.6',
                             context='n', w_walk='table' if k % 4 < 2 else 'B4', sites='0', pattern_esc='p%d' % k))
        for k in range(24):
            rows.append(dict(id='n%02d' % k, group='N', kind='N', stratum='short', rank=str(k + 1), k='4', max_sh='4', Efail_default='2',
                             Efail_log='2', Efail_weblog='2', E_rate='2', m_stop='0.5', M='0.5', context='n', w_walk='B2', sites='0', pattern_esc='q%d' % k))
        extra = [dict(id='fp_g', kind='FP', sites='0', pattern_esc='fp'), dict(id='fp_n', kind='FP', sites='1', pattern_esc='fp'),
                 dict(id='cr_1', kind='CR', sites='2', pattern_esc='..')]
        cols = list(rows[0].keys())
        with open(d + '/rows.tsv', 'w') as f:
            f.write('id\tkind\tstratum\trank\tsites\tpattern_esc\tw_walk\n')
            for r in rows + extra:
                f.write('\t'.join([r['id'], r['kind'], r.get('stratum', '-'), r.get('rank', '0'), r['sites'], r['pattern_esc'], r.get('w_walk', '-')]) + '\n')
        tn = lambda t: 't/' + t if t in NAT + ('short',) else ('freq.set' if t == 'freq' else t)
        has = lambda r, t: not (thin and t == thin[0] and r.get('group') == 'M' and int(r['id'][1:]) >= thin[1])
        with open(d + '/texts.tsv', 'w') as f:
            for r in rows + extra:
                f.write('%s\t%s\n' % (r['id'], ' '.join(tn(t) for t in TEXTS if has(r, t))))
        with open(d + '/legs.tsv', 'w') as f:
            f.write('leg\trole\tcompiler\tunit\ttimes\tjudged\tcensus\n')
            for ln in legs:
                f.write('%s\t%s\t%s\tcy\ttimes-%s.out\tjudged-%s.tsv\tcensus-%s.line\n' % (ln, 'decide' if ln in DECIDE.values() else 'veto', ln.split('-')[1], ln, ln, ln))
                with open('%s/judged-%s.tsv' % (d, ln), 'w') as g:
                    g.write('\t'.join(cols) + '\n')
                    for r in rows:
                        if r['id'] not in unjudge and r['id'] not in apart:
                            g.write('\t'.join(r[c] for c in cols) + '\n')
                with open('%s/apart-%s.tsv' % (d, ln), 'w') as g:
                    g.write('\t'.join(cols + ['dropped_by']) + '\n')
                    for r in rows:
                        if r['id'] in apart:
                            g.write('\t'.join([r[c] for c in cols] + ['mac-gcc-O2']) + '\n')
                open('%s/census-%s.line' % (d, ln), 'w').write('R68ACENSUS leg=%s M=48 N=24 floors-ok\n' % ln)
                rnd = random.Random(ln + (seed or name))
                with open('%s/times-%s.out' % (d, ln), 'w') as g:
                    for r in rows + extra:
                        arms = ('H', 'W') if r['kind'] == 'CR' else ('H', 'W', 'H2')
                        for t in TEXTS:
                            if not has(r, t):
                                continue
                            ratio = {'none': 0.5}.get(t, 0.9 if t in NAT else 0.95)
                            if r['id'] == 'fp_g' and t == 'none':
                                ratio = 0.2
                            if r['kind'] == 'N':
                                ratio = 1.0
                            for a in arms:
                                for z in (0, 16, 32, 48):
                                    for k in range(rounds):
                                        v = 10.0 * (ratio if a == 'W' else 1.0) * (1 + rnd.gauss(0, 0.002))
                                        m, hsh, fl = 3, 'aa', 0
                                        if plant:
                                            v, m, hsh, fl, skip = plant(ln, r, t, a, z, k, v, m, hsh, fl)
                                            if skip:
                                                continue
                                        g.write('r68:%s\t%s\t%d\t%d\t%s\t%d\t%d\t%s\t1\t%d\t%.4f\t1\t1\t0\t%.4f\n' % (
                                            r['id'], a, k, z, ('freq.set' if t == 'freq' else t), (units or {}).get(t, 1000), m, hsh, fl, v, v))
        return d

    def chk(name, d, want):
        nonlocal ok
        got = verdict([d], quiet=True)
        hit = all(any((l == w[:-1]) if w.endswith('$') else (w in l) for l in got) for w in want)   # `$`: the whole line
        print('selftest', 'ok ' if hit else 'BAD', name, '' if hit else '| want %s | got %s' % (want, got))
        ok &= hit

    ALL = list(DECIDE.values()) + list(VETO_LEGS)

    def P(f):
        def g(ln, r, t, a, z, k, v, m, h, fl):
            x = f(ln, r, t, a, z, k, v)
            return (x if x is not None else v), m, h, fl, False
        return g

    def W_(cond, val):
        return P(lambda ln, r, t, a, z, k, v: v / (0.9 if t in NAT else 0.5 if t == 'none' else 0.95) * val
                 if a == 'W' and r['kind'] == 'M' and cond(ln, r, t) else None)

    chk('all marks hold, no veto: LAND', make('land', ALL), ['VERDICT a gcc LAND$', 'VERDICT a clang LAND$', 'VERDICT a FACT LAND$'])
    chk('a veto leg not run: UNREAD, FACT STOP', make('unread', list(DECIDE.values())), ['UNREAD mac-gcc-O2 not run', 'VERDICT a FACT STOP'])
    chk('mark A alone: DROP A', make('a', ALL, W_(lambda ln, r, t: ln == 'x86-gcc-O2' and t in NAT, 0.97)),
        ['VERDICT a gcc DROP A$', '# DROP A: a gain under 5 %', 'VERDICT a clang LAND', 'VERDICT a FACT STOP gcc DROP A$'])
    chk('mark B: dense mean 1.06: DROP B', make('b', ALL, W_(lambda ln, r, t: ln == 'x86-clang-O2' and t == 'dense', 1.06)),
        ['VERDICT a clang DROP B$', 'VERDICT a gcc LAND$'])
    chk('mark C: five natural cells at 1.15: DROP C', make('c', ALL, W_(lambda ln, r, t: ln == 'x86-gcc-O2' and t == 'log' and r['id'] < 'm05', 1.15)),
        ['VERDICT a gcc DROP C$'])
    chk('mark C: one natural cell at 1.25: DROP C', make('c2', ALL, W_(lambda ln, r, t: ln == 'x86-gcc-O2' and t == 'prose' and r['id'] == 'm07', 1.25)),
        ['VERDICT a gcc DROP C$'])
    chk('mark D: three near cells at 1.6: DROP D', make('d', ALL, W_(lambda ln, r, t: ln == 'x86-gcc-O2' and t == 'near' and r['id'] < 'm03', 1.6)),
        ['VERDICT a gcc DROP D$'])
    chk('mark E: stratum W/tab natural 1.06: DROP E[W/tab]', make('e', ALL, W_(lambda ln, r, t: ln == 'x86-gcc-O2' and t in NAT and r['stratum'] == 'W/tab', 1.06)),
        ['VERDICT a gcc DROP E[W/tab]$'])
    noisy = P(lambda ln, r, t, a, z, k, v: v * (1.12 if int(r['id'][1:]) % 3 == 0 else 1.0) if ln == 'x86-gcc-O2' and t == 'log' and a == 'H2' and r['kind'] == 'M' and r['id'] != 'fp_g' and r['id'][1:].isdigit() else None)
    chk('VOID: null on log over 5 %: VOID', make('void', ALL, noisy), ['VERDICT a gcc VOID null over 5 % on log', 'VERDICT a FACT STOP'])

    def both(ln, r, t, a, z, k, v, m, h, fl):
        v2, m, h, fl, s = noisy(ln, r, t, a, z, k, v, m, h, fl)
        v3, m, h, fl, s = W_(lambda ln, r, t: ln == 'x86-gcc-O2' and t == 'dense', 1.06)(ln, r, t, a, z, k, v2, m, h, fl)
        return v3, m, h, fl, s
    chk('FREEZE-7: a measured loss beside a VOID text is a DROP', make('void7', ALL, both), ['VERDICT a gcc DROP B$'])
    chk('INCOMPLETE: a round missing', make('inc', ALL, lambda ln, r, t, a, z, k, v, m, h, fl: (v, m, h, fl, ln == 'x86-clang-O2' and r['id'] == 'm03' and t == 'log' and a == 'W' and z == 16 and k == 1)),
        ['VERDICT a clang VOID INCOMPLETE: 1 (row, text, arm, placement)'])
    chk('INCOMPLETE: perf multiplexing', make('mux', ALL, lambda ln, r, t, a, z, k, v, m, h, fl: (v, m, h, 1 if ln == 'x86-gcc-O2' and r['id'] == 'm01' and k == 0 else 0, False)),
        ['VERDICT a gcc VOID INCOMPLETE: perf multiplexing'])
    chk('RED: one program answers differently', make('red', ALL, lambda ln, r, t, a, z, k, v, m, h, fl: (v, 4 if ln == 'mac-clang-O2' and r['id'] == 'm05' and a == 'H' and t == 'near' else m, h, fl, False)),
        ['VERDICT a gcc VOID RED', 'VERDICT a FACT STOP RED'])
    chk('RED: the fixed point\'s two programs disagree', make('redfp', ALL, lambda ln, r, t, a, z, k, v, m, h, fl: (v, m, 'bb' if r['id'] == 'fp_g' and t == 'prose' else h, fl, False)),
        ['VERDICT a FACT STOP RED'])
    chk('a veto: mac-clang-O2 none mean 1.10: VETO, FACT STOP', make('veto', ALL, W_(lambda ln, r, t: ln == 'mac-clang-O2' and t == 'none', 2.2)),
        ['VETO mac-clang-O2 mean none', 'VERDICT a gcc LAND', 'VERDICT a FACT STOP VETO mac-clang-O2'])
    chk('a veto: x86-gcc-O3 seven natural cells of 192 at 1.2 (over 5 %? no: 7 > 9.6 is false): no veto',
        make('veto2', ALL, W_(lambda ln, r, t: ln == 'x86-gcc-O3' and t == 'log' and r['id'] < 'm07', 1.2)), ['VERDICT a FACT LAND'])
    chk('a veto: x86-gcc-O3 eleven natural cells at 1.2 (more than 5 % of 192): VETO',
        make('veto3', ALL, W_(lambda ln, r, t: ln == 'x86-gcc-O3' and t == 'log' and r['id'] < 'm11', 1.2)), ['VETO x86-gcc-O3', 'VERDICT a FACT STOP'])
    chk('the fixed point over 0.40 VOIDs the gcc leg', make('fp', ALL, P(lambda ln, r, t, a, z, k, v: v * 3 if ln == 'x86-gcc-O2' and r['id'] == 'fp_g' and t == 'none' and a == 'W' else None)),
        ['VERDICT a gcc VOID fixed point', 'VERDICT a clang LAND'])
    chk('the fixed point over 0.40 in the clang leg: printed only', make('fpc', ALL, P(lambda ln, r, t, a, z, k, v: v * 3 if ln == 'x86-clang-O2' and r['id'] == 'fp_g' and t == 'none' and a == 'W' else None)),
        ['VERDICT a clang LAND', 'VERDICT a FACT LAND'])
    chk('a veto leg with a VOID text: UNREAD', make('vunread', ALL, P(lambda ln, r, t, a, z, k, v: v * (1.12 if int(r['id'][1:]) % 3 == 0 else 1.0) if ln == 'mac-gcc-O2' and t == 'log' and a == 'H2' and r['kind'] == 'M' else None)),
        ['UNREAD mac-gcc-O2 null over 5 % on log', 'VERDICT a FACT STOP'])
    # R-5: NO BYTE WEIGHT. Unequal text sizes (log 207,323 bytes, the others 262,144, short 256 calls): each text is one ratio
    # in its mean. W/H is set per natural text (prose 0.70, log 1.30, source 0.90, records 0.90); the equal-weight row natural
    # is their geometric mean, 0.9266; a byte-weighted mean would read 0.9094 (log's weight 207323/993755). The same data with
    # every size equal must read the same numbers.
    want = {'prose': 0.70, 'log': 1.30, 'source': 0.90, 'records': 0.90}
    eqw = gm(want.values())
    byw = math.exp(sum(math.log(v) * (207323 if t == 'log' else 262144) for t, v in want.items()) / (3 * 262144 + 207323))
    setw = P(lambda ln, r, t, a, z, k, v: v / 0.9 * want[t] if a == 'W' and t in want and r['kind'] in ('M', 'N') else None)
    U1 = dict(prose=262144, source=262144, records=262144, log=207323, short=256, near=8192, dense=8192, freq=65536, none=4096, late=4100)
    got = []
    for nm, u in (('bytes', U1), ('eqbytes', None)):
        d = make(nm, ['x86-gcc-O2'], setw, units=u, seed='bytes')
        lg = Leg(Run(d), 'x86-gcc-O2')
        got.append((lg.mean_natural(lg.M, set(TEXTS)), lg.text_mean(lg.M, 'log')[0], lg.text_mean(lg.M, 'prose')[0]))
    eq = abs(got[0][0] - eqw) < 2e-3 and abs(got[0][0] - byw) > 0.01 and all(abs(x - y) < 1e-9 for x, y in zip(got[0], got[1])) \
        and abs(got[0][1] - 1.30) < 2e-3 and abs(got[0][2] - 0.70) < 2e-3
    print('selftest', 'ok ' if eq else 'BAD', 'no byte weight (R-5): unequal text sizes, mean natural %.4f = equal-weight %.4f (byte-weighted would be %.4f), '
          'log 1.30 and prose 0.70 each one ratio; equal sizes read the same' % (got[0][0], eqw, byw)); ok &= eq
    # GAP-FILL 1 (R-8): a text with under 4 judged rows makes the leg VOID (deciding and veto alike), naming the text and count
    chk('a thin text (late on 3 M rows): the deciding leg VOID, naming it', make('thin', ALL, thin=('late', 3)),
        ['VERDICT a gcc VOID text late has 3 judged rows, under 4 (R-8)$', 'VERDICT a clang VOID text late has 3 judged rows, under 4 (R-8)$'])
    chk('a thin text in a veto leg: UNREAD VOID, never CLEAR', make('thinv', ALL, thin=('near', 2)),
        ['UNREAD x86-gcc-O3 VOID text near has 2 judged rows, under 4 (R-8)$'])
    chk('four rows is not thin: the leg reads (LAND)', make('thin4', ALL, thin=('late', 4)), ['VERDICT a FACT LAND$'])
    # R-9 1: a row dropped only by other legs is timed apart; over 1.05 there it is a FINDING for main, never a mark
    ap = ('m01', 'm02')
    hot = P(lambda ln, r, t, a, z, k, v: v / 0.9 * 1.08 if r['id'] == 'm01' and t == 'prose' and a == 'W' and ln == 'x86-gcc-O2' else None)
    dA = make('apart', ALL, hot, apart=ap)
    gA = verdict([dA], quiet=True)
    fa = [l for l in gA if ' a FINDING ' in l]
    okA = gA[-1] == 'VERDICT a FACT LAND' and len(fa) == 1 and fa[0].startswith('VERDICT a FINDING x86-gcc-O2 row m01 W/H on prose 1.08') \
        and 'dropped by mac-gcc-O2' in fa[0] and all('m01' not in x and 'm02' not in x for x in [r['id'] for r in Leg(Run(dA), 'x86-gcc-O2').judged])
    print('selftest', 'ok ' if okA else 'BAD', 'a row timed apart over 1.05: a FINDING for main in the verdict, the FACT unchanged (LAND), never judged' + (
        '' if okA else ' | %s' % gA[-4:])); ok &= okA
    # R-8: the reader refuses legs whose judged sets differ
    d1 = make('js1', ['x86-gcc-O2']); d2 = make('js2', ['x86-clang-O2'], unjudge=('m47',)); d3 = make('js3', ['x86-clang-O2'])
    for d in (d1, d2, d3):
        for f in ('manifest.txt', 'texts.sha256', 'texts_manifest.txt'):
            open(os.path.join(d, f), 'w').write('same\n')
        os.makedirs(d + '/bundle', exist_ok=True); open(d + '/bundle/texts_sha.tsv', 'w').write('same\n')
        open(os.path.join(d, 'leg.txt'), 'w').write('leg %s\n' % next(iter(Run(d).legs)))
    g = verdict([d1, d2], quiet=True); h = verdict([d1, d3], quiet=True)
    jr = g[-1].startswith('VERDICT a FACT STOP the legs judged different row sets (R-8') and sum(l.startswith('# judged rows sha256 ') for l in g) == 2 \
        and not any('judged different' in l for l in h) and sum(l.startswith('# judged rows sha256 ') for l in h) == 2
    print('selftest', 'ok ' if jr else 'BAD', 'differing judged sets: the reader refuses and prints each leg\'s sha256; equal sets combine' + ('' if jr else ' | %s | %s' % (g, h[:3]))); ok &= jr
    # the hop-wins line and the files, on the LAND run
    v = verdict([os.path.join(base, 'land')])
    hw = [l for l in v if 'hop wins' in l]
    good = bool(hw) and all(os.path.exists(os.path.join(base, 'land', f)) for f in ('result.tsv', 'slower.tsv', 'report.txt'))
    print('selftest', 'ok ' if good else 'BAD', 'files written and the hop-wins line:', hw[:1]); ok &= good
    print('r68a_ana selftest', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--smoke']
    if '--out' in a:
        i = a.index('--out'); del a[i:i + 2]
    if a and a[0] == '--selftest':
        selftest()
    elif a and a[0] == 'leg':
        leg_main()
    elif a and a[0] == 'legverdict':
        leg_main(True)
    elif a and a[0] == 'fakecells':
        fake_cells(*a[1:])
    elif a and a[0] == 'judgedsha':
        print(judged_sha(a[1]))
    elif a and a[0] == 'answers':
        # the pre-timing answer pass: ROWS.tsv TIMES..: every (pattern, text) one answer across every file, else RED (exit 1)
        R = {r['id']: r for r in read_tsv(a[1])}; seen, bad = {}, []
        for fn in a[2:]:
            for l in open(fn, encoding='latin-1'):
                p = l.rstrip('\n').split('\t')
                if len(p) != 15:
                    bad.append('unparsed line in %s' % fn); continue
                if int(p[9]) & 2:
                    bad.append('%s %s: the answer moved between passes' % (p[0], p[4]))
                seen.setdefault((R.get(p[0][4:], {}).get('pattern_esc', p[0]), tname(p[4])), set()).add((p[6], p[7]))
        bad += ['pattern %s on %s: answers %s' % (k[0], k[1], sorted(v)) for k, v in seen.items() if len(v) > 1]
        for x in bad:
            print('RED', x)
        print('R68AANSWERS cells %d red %d' % (len(seen), len(bad)))
        sys.exit(1 if bad else 0)
    elif a and a[0] == 'verdict':
        for l in verdict(a[1:]):
            print(l)
    else:
        sys.exit(__doc__)
