#!/usr/bin/env python3
"""unit4 timing: the (b)1 verdict of flipcand_design.md "D186 kinds, arms and the per-regime evidence plan (H6)".
Revised by lane unit4fix for review r258 F13-F21 (each tagged inline).

usage: timing.py TREE OUTDIR [--dry-run] [--limit N] [--grep RE]

ARMS (one axis): A = `--memfn=no-pres-ctx` (byte-identical to main's default at unit 4), B = the default (the
pre-check states and checks each presence entry's landmark context). Per mover, before any timing (F13, F20):
  - ARM-A IDENTITY: arm A's rx.c/rx.h equal a `build/pcrec-harness --harness=no-landmark-ctx` compile (the statement
    withheld): else the comparison is INVALID (an arm that is not "main at unit 4").
  - V1 (one axis): rx.h identical, and every changed line of B against A reads a context byte (`[<cursor> - <n>]`):
    else INVALID (B's diff moves bytes outside the rendered check).
A pattern whose two artifacts are byte-identical is `same-bytes` and not timed (NEUTRAL by construction).

POPULATION cells: the census population (flipcen_evidence/census.tsv, DFA by default / VM by deny, 555 keys), five
regimes (rare, dense, lit, random, chunk512 over each), instructions:u ONLY, one run per arm, A run twice (rule 1's
A/A spread; re-run once above the floor, F18), 6 worker threads, each pinned to its OWN core 1-6 for its life (F21).
REPRESENTATIVE cells (F15): the spike's six K3 representatives (flipspike_report.md "Representatives"), the jitloss
`lkb-pos` `(?<=item )done`, and pcrec-bench lookflip's patterns; cycles:u ONLY (instructions:u recorded, never
judged, F18), `taskset -c 7`, serial, five rounds per cell, each round A, A', B INTERLEAVED (F19). Every
representative pattern runs the five generated regimes; the bench cells ALSO run their own bench subjects (lookflip
throughput; lkb-pos on pcrec-bench syntax's t-256k / t-lka-dense-256k / t-lka-sparse-256k, which hold its matches),
judged as regime `bench`. Both layers: the scalar default judges; `-fmemfn-simd` is reported, never a verdict (D210).
EMPTY-SUBJECT BASELINE (F19): per arm, the driver on a ONE-BYTE subject (`\n`; the census driver loops forever on a
zero-byte file, so the shortest subject it can read stands in for empty) (population: instructions:u, once; rep: cycles:u,
five runs), recorded beside each cell so the process constant inside every B/A is visible; it is not subtracted.

VERDICT (recomputed from the recorded run lists, never read back from a verdict column, F20): THE VERDICT RULE as
frozen in the design (rules 1-4, floor x1.044; regime LOSE > UNDECIDED > PASS > NEUTRAL), then THE COMPARISON
VERDICT, first match: INCOMPLETE (any BUILD-FAIL/PERF-FAIL/ERROR row, or a judged regime with no cell: F14; exit 3,
last line `TIMING INCOMPLETE`) > V1 INVALID (an arm-A identity or V1 failure, or any ANSWER-DIFF: F16) > V2 OWNER
(any judged regime LOSE or UNDECIDED) > V3 PASS (one regime PASS) > V4 STOP (all NEUTRAL). Judged regimes: rare,
dense, lit, random, chunk512 (population + scalar representative cells together) and bench (scalar representative
cells on bench subjects). Output: OUTDIR/pop.tsv, OUTDIR/rep.tsv, OUTDIR/verdict.txt (last line `TIMING DONE`)."""
import os, sys, re, subprocess, random, hashlib, statistics, difflib, threading, queue, traceback
from concurrent.futures import ThreadPoolExecutor

TREE, OUT = sys.argv[1], sys.argv[2]
DRY = '--dry-run' in sys.argv
LIMIT = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else 0
GREP = sys.argv[sys.argv.index('--grep') + 1] if '--grep' in sys.argv else None   # smoke tests: keep matching patterns
P = TREE + '/build/pcrec'
PH = TREE + '/build/pcrec-harness'
EV = TREE + '/docs/dev/lanes/flipcen_evidence'
BENCH = '/home/pcrec/projects/pcrec-bench/bench'
FLOOR = 1.044
ARMS = {'A': ['--memfn=no-pres-ctx'], 'B': []}
ARM_A_TWIN = ['--harness=no-landmark-ctx']          # F20: arm A must equal this harness compile
POP_RUNS, REP_RUNS, REP_REPS = 1, 5, 3
REGIMES = [('rare', 'rare', None), ('dense', 'dense', None), ('lit', 'lit', None), ('random', 'random', None),
           ('chunk512', 'rare', 512), ('chunk512', 'dense', 512), ('chunk512', 'lit', 512), ('chunk512', 'random', 512)]
JUDGED = ('rare', 'dense', 'lit', 'random', 'chunk512', 'bench')
K3 = ['(?<=abc)z', '(?<=aaaa)x', '(?<=ab)c+', '(?<=a[bc])x', 'x(?<=ax)', '(?<=ab)(?<=b)c']   # flipspike_report.md
LKB_SUBJ = [BENCH + '/syntax/throughput/' + f for f in ('t-256k.bin', 't-lka-dense-256k.bin', 't-lka-sparse-256k.bin')]
CTX_READ = re.compile(r'\[\s*[A-Za-z_][A-Za-z_0-9]*\s*-\s*\d+\s*\]')   # a context byte read: `[cursor - k]`
FAIL = ('BUILD-FAIL', 'PERF-FAIL', 'ERROR')


def run(cmd, **k):
    return subprocess.run(cmd, capture_output=True, timeout=600, **k)


def sha(b):
    return hashlib.sha256(b).hexdigest()[:16]


def compile_arm(binp, pat, enc, flags, d, esc, link=True):
    """-> (exe or None, rx.c bytes, rx.h bytes); exe None on a failed compile or link."""
    os.makedirs(d, exist_ok=True)
    c = f'{d}/rx.c'
    cmd = [binp, '--features', 'all', '-p', 'rx', '-o', c] + flags
    cmd += (['--pattern-esc', '--pattern', '"' + pat + '"'] if esc else ['--pattern', pat])
    if enc:
        cmd += ['-e', enc]
    if run(cmd).returncode:
        return None, None, None
    src, hdr = open(c, 'rb').read(), open(f'{d}/rx.h', 'rb').read()
    if not link:
        return None, src, hdr
    drv = open(EV + '/driver.c').read().replace('PFX.h', 'rx.h')
    open(f'{d}/drv.c', 'w').write(drv)
    exe = f'{d}/m.exe'
    r = run(['gcc', '-O2', '-w', '-std=gnu11', '-I' + TREE + '/lib', '-I' + d, '-o', exe, c, f'{d}/drv.c'])
    return (exe if r.returncode == 0 else None), src, hdr


def arms(pat, enc, extra, d, esc):
    """Both arms built and checked (F13 V1, F20 arm-A identity). -> dict."""
    ea, ca, ha = compile_arm(P, pat, enc, ARMS['A'] + extra, d + '/A', esc)
    eb, cb, hb = compile_arm(P, pat, enc, ARMS['B'] + extra, d + '/B', esc)
    r = {'ea': ea, 'eb': eb, 'shaA': sha(ca or b''), 'shaB': sha(cb or b''), 'status': 'OK', 'why': ''}
    if ea is None or eb is None:
        r['status'] = 'BUILD-FAIL'
        return r
    if ca == cb and ha == hb:
        r['status'] = 'SAME-BYTES'
        return r
    _, ct, ht = compile_arm(PH, pat, enc, ARM_A_TWIN + extra, d + '/T', esc, link=False)
    if ct != ca or ht != ha:
        r['status'], r['why'] = 'INVALID-ARMA', 'arm A differs from the --harness=no-landmark-ctx compile'
        return r
    if ha != hb:
        r['status'], r['why'] = 'INVALID-V1', 'rx.h moved'
        return r
    al, bl = ca.decode('latin-1').split('\n'), cb.decode('latin-1').split('\n')
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, al, bl, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        bad = [x for x in bl[j1:j2] if not CTX_READ.search(x)] + ([] if j2 > j1 else al[i1:i2])
        if bad:
            r['status'], r['why'] = 'INVALID-V1', 'a changed line reads no context: ' + bad[0].strip()[:120]
            return r
    return r


def perf(exe, subj, event, core, reps=1, chunk=None):
    """-> (count or None, driver stdout `matches checksum`)."""
    cmd = ['taskset', '-c', str(core), 'perf', 'stat', '-x,', '-e', event, exe, subj, str(reps)] + ([str(chunk)] if chunk else [])
    r = run(cmd)
    m = re.search(r'^(\d+),,' + event.split(':')[0], r.stderr.decode(errors='replace'), re.M)
    return (int(m.group(1)) if m else None), r.stdout.decode(errors='replace').strip()


def mi(x):
    s = sorted(x)
    return s[len(s) // 2], ((s[3] - s[1]) if len(s) == 5 else 0)


def cell(a1, a2, b):
    """Rules 2-4 after rule 1's spread test, on one round. -> verdict, B/A, spread."""
    m1, i1 = mi(a1); m2, _ = mi(a2); mb, ib = mi(b)
    spread = max(m1, m2) / min(m1, m2)
    if spread > FLOOR:
        return 'UNDECIDED', mb / m1, spread
    if mb > m1 + i1 and mb / m1 > FLOOR:
        return 'LOSE', mb / m1, spread
    if m1 > mb + ib and m1 / mb > FLOOR:
        return 'RECOVERED', mb / m1, spread
    return 'NEUTRAL', mb / m1, spread


def regime_verdict(vs):
    if not vs:
        return 'INCOMPLETE'           # F14: a judged regime with no cell decides nothing
    for v in ('LOSE', 'UNDECIDED'):
        if v in vs:
            return v
    return 'PASS' if 'RECOVERED' in vs else 'NEUTRAL'


def rounds(ea, eb, subj, event, core, n, reps, chunk):
    """n rounds, each A, A', B in turn (F19's interleave). -> (a1, a2, b, oa, ob) or None on a perf failure."""
    a1, a2, b = [], [], []
    oa = ob = None
    for _ in range(n):
        x, oa = perf(ea, subj, event, core, reps, chunk)
        y, _ = perf(ea, subj, event, core, reps, chunk)
        z, ob = perf(eb, subj, event, core, reps, chunk)
        if None in (x, y, z):
            return None
        a1.append(x); a2.append(y); b.append(z)
    return a1, a2, b, oa, ob


def judged(ea, eb, subj, event, core, n, reps, chunk):
    """Rule 1 applied: one round, re-run once where the A/A spread is above the floor; rules 2-4 read ONLY the
    re-run, the first round is reported (F18). -> (judged lists, first-round text) or None."""
    r = rounds(ea, eb, subj, event, core, n, reps, chunk)
    if r is None:
        return None
    v, _, sp = cell(r[0], r[1], r[2])
    if v != 'UNDECIDED':
        return r, '-'
    first = f'{",".join(map(str, r[0]))}/{",".join(map(str, r[1]))}/{",".join(map(str, r[2]))} spread {sp:.4f}'
    r2 = rounds(ea, eb, subj, event, core, n, reps, chunk)    # F17: the re-run's perf failure is guarded too
    return (None if r2 is None else (r2, first))


def lst(x):
    return ','.join(map(str, x))


def answers(oa, ob):
    return ('same' if oa == ob else 'ANSWER-DIFF'), (oa.split()[0] if oa else '-')


# ---- population ----------------------------------------------------------------------------------------------

def population():
    rows = []
    for ln in open(EV + '/census.tsv', encoding='utf-8'):
        t = ln.rstrip('\n').split('\t')
        if len(t) >= 7 and t[2] == 'dfa' and t[3] == 'vm':
            rows.append(t)
    if GREP:
        rows = [t for t in rows if re.search(GREP, t[6])]
    if LIMIT:
        rows = rows[:LIMIT]
    return rows


def subjects(pat, name, d):
    # hand_cells.py's generator, verbatim in effect (seeded by the key)
    p = re.sub(r'\\\\.', lambda m: '1' if m.group(0)[-1] in 'dwWD' else '', pat)
    p = re.sub(r'\{[^}]*\}', '', p); p = re.sub(r'\(\?[<=!*:a-zA-Z-]*', '', p)
    alpha = sorted(set(re.findall(r'[A-Za-z0-9]', p)))[:8] or ['a']
    rnd = random.Random(name); N = 200000
    fill = [c for c in 'qzjkvwxyp' if c not in alpha] or ['~']
    dense = ''.join(rnd.choice(alpha + [' ']) for _ in range(N))
    rare = ''.join(rnd.choice(alpha) if rnd.random() < 1 / 256 else rnd.choice(fill) for _ in range(N))
    q = re.sub(r'\\\\[dwsDWS]', '', pat); q = re.sub(r'\(\?[<=!*]+', '', q); q = re.sub(r'\(\?[a-zA-Z-]*[:)]', '', q); q = re.sub(r'\{[^}]*\}', '', q)
    lit_alpha = sorted(set(re.findall(r'[A-Za-z0-9:]', q)) | (set('0123456789') if '\\\\d' in pat else set()))
    lit = ''.join(rnd.choice(lit_alpha + [' ']) for _ in range(N))
    rb = bytes(rnd.randrange(256) for _ in range(N))
    out = {}
    os.makedirs(d, exist_ok=True)
    for nm, s in (('rare', rare.encode()), ('dense', dense.encode()), ('lit', lit.encode()), ('random', rb)):
        fn = f'{d}/{nm}.subj'; open(fn, 'wb').write(s); out[nm] = fn
    return out


EMPTY = None
CORES = queue.Queue()
for _c in range(1, 7):
    CORES.put(_c)
_tl = threading.local()


def pin_worker():
    _tl.core = CORES.get()            # F21: one core per worker THREAD, held for the thread's life


POP_HEAD = ('key\tregime\tsubject\tstatus\tshaA\tshaB\tA1\tA2\tB\tA0\tB0\tfirst_round\tmatches\tanswers\twhy\n')


def pop_one(t):
    key = t[0]
    try:
        return pop_cells(t, _tl.core)
    except Exception as e:            # F17: one key's failure is its own row, at once
        return [f'{key}\t-\t-\tERROR\t-\t-\t-\t-\t-\t-\t-\t-\t-\t-\t{type(e).__name__}: {str(e)[:200]}\n']


def pop_cells(t, core):
    key, flags, enc, pat = t[0], t[4], t[5], t[6]
    if 'i' in flags:
        pat = '(?i)' + pat
    d = f'{OUT}/pop/{key}'
    a = arms(pat, enc, [], d, True)
    if a['status'] != 'OK':
        return [f'{key}\tall\t-\t{a["status"]}\t{a["shaA"]}\t{a["shaB"]}\t-\t-\t-\t-\t-\t-\t-\t-\t{a["why"]}\n']
    a0, _ = perf(a['ea'], EMPTY, 'instructions:u', core)
    b0, _ = perf(a['eb'], EMPTY, 'instructions:u', core)
    subs = subjects(t[6], key, d)
    res = []
    for reg, sub, chunk in REGIMES:
        j = judged(a['ea'], a['eb'], subs[sub], 'instructions:u', core, POP_RUNS, 1, chunk)
        if j is None or None in (a0, b0):
            res.append(f'{key}\t{reg}\t{sub}\tPERF-FAIL\t{a["shaA"]}\t{a["shaB"]}\t-\t-\t-\t-\t-\t-\t-\t-\t\n'); continue
        (a1, a2, b, oa, ob), first = j
        ans, nm = answers(oa, ob)
        res.append(f'{key}\t{reg}\t{sub}\tOK\t{a["shaA"]}\t{a["shaB"]}\t{lst(a1)}\t{lst(a2)}\t{lst(b)}\t{a0}\t{b0}\t'
                   f'{first}\t{nm}\t{ans}\t\n')
    return res


# ---- representatives -------------------------------------------------------------------------------------------

def representatives():
    """-> [(name, pattern, bench subjects)]"""
    cells = [(f'k3/{i + 1}', p, []) for i, p in enumerate(K3)]
    cells.append(('syntax/lkb-pos', '(?<=item )done', LKB_SUBJ))
    lf = BENCH + '/lookflip'
    subs = sorted(f'{lf}/throughput/{f}' for f in os.listdir(lf + '/throughput') if f.endswith('.bin'))
    for f in sorted(os.listdir(lf + '/patterns')):
        if f.endswith('.rx'):
            cells.append(('lookflip/' + f[:-3], open(f'{lf}/patterns/{f}', 'rb').read().decode().rstrip('\n'), subs))
    return cells


REP_HEAD = ('cell\tlayer\tregime\tsubject\tstatus\tshaA\tshaB\tA1\tA2\tB\tA0\tB0\tfirst_round\tinstrA\tinstrB\tmatches\t'
            'answers\twhy\n')


def rep_all(f):
    cells = representatives()
    if GREP:
        cells = [c for c in cells if re.search(GREP, c[1])]
    if LIMIT:
        cells = cells[:LIMIT]
    for name, pat, bsubs in cells:
        for layer, extra in (('scalar', []), ('simd', ['-fmemfn-simd'])):
            try:
                rep_cell(f, name, pat, bsubs, layer, extra)
            except Exception as e:    # F17
                f.write(f'{name}\t{layer}\t-\t-\tERROR\t-\t-\t-\t-\t-\t-\t-\t-\t-\t-\t-\t-\t'
                        f'{type(e).__name__}: {str(e)[:200]}\n'); f.flush()


def rep_cell(f, name, pat, bsubs, layer, extra):
    d = f'{OUT}/rep/{name.replace("/", "_")}/{layer}'
    a = arms(pat, '', extra, d, False)
    if a['status'] != 'OK':
        f.write(f'{name}\t{layer}\tall\t-\t{a["status"]}\t{a["shaA"]}\t{a["shaB"]}\t-\t-\t-\t-\t-\t-\t-\t-\t-\t-\t'
                f'{a["why"]}\n'); f.flush(); return
    a0 = [perf(a['ea'], EMPTY, 'cycles:u', 7)[0] for _ in range(REP_RUNS)]
    b0 = [perf(a['eb'], EMPTY, 'cycles:u', 7)[0] for _ in range(REP_RUNS)]
    gen = subjects(pat, name, d)
    todo = [(reg, gen[sub], chunk) for reg, sub, chunk in REGIMES] + [('bench', s, None) for s in bsubs]
    for reg, s, chunk in todo:
        j = judged(a['ea'], a['eb'], s, 'cycles:u', 7, REP_RUNS, REP_REPS, chunk)
        ia, _ = perf(a['ea'], s, 'instructions:u', 7, 1, chunk)     # F18: recorded, never judged
        ib, _ = perf(a['eb'], s, 'instructions:u', 7, 1, chunk)
        if j is None or None in a0 + b0:
            f.write(f'{name}\t{layer}\t{reg}\t{os.path.basename(s)}\tPERF-FAIL\t{a["shaA"]}\t{a["shaB"]}\t-\t-\t-\t-\t-\t'
                    f'-\t-\t-\t-\t-\t\n'); f.flush(); continue
        (a1, a2, b, oa, ob), first = j
        ans, nm = answers(oa, ob)
        f.write(f'{name}\t{layer}\t{reg}\t{os.path.basename(s)}\tOK\t{a["shaA"]}\t{a["shaB"]}\t{lst(a1)}\t{lst(a2)}\t'
                f'{lst(b)}\t{lst(a0)}\t{lst(b0)}\t{first}\t{ia}\t{ib}\t{nm}\t{ans}\t\n'); f.flush()


# ---- the verdict, recomputed from the recorded numbers (F20) ---------------------------------------------------

def ints(x):
    return [int(v) for v in x.split(',')]


def verdict(pop_n):
    out = open(f'{OUT}/verdict.txt', 'w')
    def w(s):
        out.write(s + '\n')
    fails, invalid, diffs, above = [], [], [], []
    by = {r: [] for r in JUDGED}
    simd = {r: [] for r in JUDGED}
    base = {'pop': [], 'rep': []}
    movers = set()
    for kind, fn, hcol in (('pop', 'pop.tsv', POP_HEAD), ('rep', 'rep.tsv', REP_HEAD)):
        cols = hcol.rstrip('\n').split('\t')
        for ln in open(f'{OUT}/{fn}').read().splitlines()[1:]:
            t = dict(zip(cols, ln.split('\t')))
            st = t['status']
            who = t['key'] if kind == 'pop' else f'{t["cell"]} {t["layer"]}'
            if st in FAIL:
                fails.append(f'{kind} {who} {t.get("regime", "")} {st} {t.get("why", "")}'); continue
            if st.startswith('INVALID'):
                invalid.append(f'{kind} {who} {st}: {t.get("why", "")}'); continue
            if st == 'SAME-BYTES':
                continue
            movers.add(who)
            a1, a2, b = ints(t['A1']), ints(t['A2']), ints(t['B'])
            v, ratio, sp = cell(a1, a2, b)          # recomputed: the re-run's lists are the judged ones
            if t['answers'] == 'ANSWER-DIFF':
                diffs.append(f'{kind} {who} {t["regime"]}')
            reg = t['regime']
            if kind == 'pop' or t['layer'] == 'scalar':
                by[reg].append(v)
            else:
                simd[reg].append(v)
            if kind == 'pop' and ratio > 1.0:
                above.append(f'{who}\t{reg}\t{t["subject"]}\tB/A {ratio:.4f}')
            if kind == 'rep' and t['instrA'] not in ('-', 'None') and t['instrB'] not in ('-', 'None') and \
                    int(t['instrB']) > int(t['instrA']):
                above.append(f'{who}\t{reg}\t{t["subject"]}\tinstructions:u B/A {int(t["instrB"]) / int(t["instrA"]):.4f}'
                             ' (representative, reported)')
            a0 = statistics.median(ints(t['A0'])); b0 = statistics.median(ints(t['B0']))
            base[kind].append((a0 / mi(a1)[0], b0 / mi(b)[0]))
            if t['first_round'] != '-':
                w(f'rule 1 re-run: {kind} {who} {reg} {t["subject"]}: first round {t["first_round"]}')
    w(f'population: {pop_n} keys; movers timed (pop + rep): {len(movers)}')
    for k, v in base.items():
        if v:
            w(f'empty-subject baseline ({k}): median share of arm A {statistics.median(x[0] for x in v):.4f}, '
              f'of arm B {statistics.median(x[1] for x in v):.4f} (the process constant inside every B/A, F19)')
    regs = {}
    for reg in JUDGED:
        regs[reg] = regime_verdict(by[reg])
        vs = by[reg]
        w(f'regime {reg}: {regs[reg]} ({len(vs)} cells: ' +
          ', '.join(f'{v} {vs.count(v)}' for v in ('LOSE', 'UNDECIDED', 'RECOVERED', 'NEUTRAL')) + ')')
    for reg in JUDGED:
        if simd[reg]:
            w(f'simd layer {reg}: {regime_verdict(simd[reg])} ({len(simd[reg])} cells) [report only, D210]')
    w(f'instructions:u ratios above 1.000: {len(above)}')
    for a in above:
        w('  above ' + a)
    for x in fails:
        w('FAIL ' + x)
    for x in invalid:
        w('INVALID ' + x)
    for x in diffs:
        w('ANSWER-DIFF ' + x)
    vals = list(regs.values())
    if fails or 'INCOMPLETE' in vals:
        cmp_v = 'INCOMPLETE (a failed cell or a judged regime with no cell: no verdict)'
    elif invalid or diffs:
        cmp_v = 'V1 INVALID (no verdict; re-split the arm and re-measure)'
    elif 'LOSE' in vals or 'UNDECIDED' in vals:
        cmp_v = 'V2 OWNER (written up and taken to the owner before anything lands, D212)'
    elif 'PASS' in vals:
        cmp_v = 'V3 PASS (the unit lands)'
    else:
        cmp_v = 'V4 STOP (every regime NEUTRAL: measure (b)1 and (b)2 together before either lands)'
    w('COMPARISON VERDICT: ' + cmp_v)
    done = not cmp_v.startswith('INCOMPLETE')
    w('TIMING DONE' if done else 'TIMING INCOMPLETE')
    out.close()
    print(open(f'{OUT}/verdict.txt').read())
    return done


def main():
    global EMPTY
    pop = population()
    os.makedirs(OUT, exist_ok=True)
    EMPTY = f'{OUT}/empty.subj'
    open(EMPTY, 'wb').write(b'\n')   # one byte: flipcen_evidence/driver.c never ends on a zero-byte subject
    if DRY:                           # F14: the dry run probes one compile pair, the checks, and one perf per event
        for x in (P, PH):
            assert os.access(x, os.X_OK), x
        a = arms('(?<=abc)z', '', [], f'{OUT}/dry', False)
        assert a['status'] == 'OK', ('dry-run arms', a['status'], a['why'])
        for ev in ('instructions:u', 'cycles:u'):
            n, o = perf(a['ea'], EMPTY, ev, 7)
            assert n is not None, ('perf unavailable', ev, o)
        cells = representatives()
        print(f'would time {len(pop)} population keys x {len(REGIMES)} regime cells (instructions:u, 6 pinned workers) '
              f'and {len(cells)} representative patterns x {len(REGIMES)} generated regime cells (+ bench subjects) x 2 '
              f'layers (cycles:u, taskset -c 7, {REP_RUNS} interleaved rounds)')
        return 0
    with open(f'{OUT}/pop.tsv', 'w') as f:
        f.write(POP_HEAD)
        with ThreadPoolExecutor(6, initializer=pin_worker) as ex:
            for rows in ex.map(pop_one, pop):
                for ln in rows:
                    f.write(ln)
                f.flush()
    with open(f'{OUT}/rep.tsv', 'w') as f:
        f.write(REP_HEAD)
        rep_all(f)
    return 0 if verdict(len(pop)) else 3


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception:
        traceback.print_exc()
        sys.exit(3)
