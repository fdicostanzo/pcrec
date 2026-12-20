#!/usr/bin/env python3
"""unit4 timing: the (b)1 verdict of flipcand_design.md "D186 kinds, arms and the per-regime evidence plan (H6)".

usage: timing.py TREE OUTDIR [--dry-run] [--limit N] [--grep RE]

ARMS (one axis): A = `--memfn=no-pres-ctx` (byte-identical to main's default at unit 4: premise (2), the lane
report), B = the default (the pre-check states and checks each presence entry's landmark context). A pattern whose
two artifacts are byte-identical is reported `same-bytes` and not timed (its cells are NEUTRAL by construction).

POPULATION cells: the census population (flipcen_evidence/census.tsv, DFA by default / VM by deny, 555 keys),
five regimes (rare, dense, lit, random, chunk512 over each), instructions:u ONLY, one run per arm, A run twice
(the A/A spread, rule 1), 6 parallel workers each pinned to its own core. Subjects: hand_cells.py's generator.
REPRESENTATIVE cells: pcrec-bench lookflip (read only: its patterns and throughput subjects) plus jitloss
`lkb-pos` `(?<=item )done`, cycles:u ONLY, `taskset -c 7`, serial, five runs per arm, A twice; both layers (the
scalar default judges; `-fmemfn-simd` is reported beside it, never a verdict, D210).
VERDICT: THE VERDICT RULE as frozen in the design (rules 1-4, floor x1.044; regime LOSE > UNDECIDED > PASS >
NEUTRAL). Output: OUTDIR/pop.tsv, OUTDIR/rep.tsv, OUTDIR/verdict.txt (last line `TIMING DONE`)."""
import os, sys, re, subprocess, random, hashlib, statistics
from concurrent.futures import ThreadPoolExecutor

TREE, OUT = sys.argv[1], sys.argv[2]
DRY = '--dry-run' in sys.argv
LIMIT = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else 0
GREP = sys.argv[sys.argv.index('--grep') + 1] if '--grep' in sys.argv else None   # smoke tests: keep matching patterns
P = TREE + '/build/pcrec'
EV = TREE + '/docs/dev/lanes/flipcen_evidence'
BENCH = '/home/pcrec/projects/pcrec-bench/bench'
FLOOR = 1.044
ARMS = {'A': ['--memfn=no-pres-ctx'], 'B': []}
REGIMES = [('rare', 'rare', None), ('dense', 'dense', None), ('lit', 'lit', None), ('random', 'random', None),
           ('chunk512', 'rare', 512), ('chunk512', 'dense', 512), ('chunk512', 'lit', 512), ('chunk512', 'random', 512)]


def run(cmd, **k):
    return subprocess.run(cmd, capture_output=True, timeout=600, **k)


def compile_arm(tag, pat, enc, flags, d, esc):
    os.makedirs(d, exist_ok=True)
    c = f'{d}/rx.c'
    cmd = [P, '--features', 'all', '-p', 'rx', '-o', c] + flags
    cmd += (['--pattern-esc', '--pattern', '"' + pat + '"'] if esc else ['--pattern', pat])
    if enc:
        cmd += ['-e', enc]
    if run(cmd).returncode:
        return None, None
    drv = open(EV + '/driver.c').read().replace('PFX.h', 'rx.h')
    open(f'{d}/drv.c', 'w').write(drv)
    exe = f'{d}/m.exe'
    r = run(['gcc', '-O2', '-w', '-std=gnu11', '-I' + TREE + '/lib', '-I' + d, '-o', exe, c, f'{d}/drv.c'])
    return (exe if r.returncode == 0 else None), open(c, 'rb').read()


def perf(exe, subj, event, core, reps=1, chunk=None):
    cmd = ['taskset', '-c', str(core), 'perf', 'stat', '-x,', '-e', event, exe, subj, str(reps)] + ([str(chunk)] if chunk else [])
    r = run(cmd)
    m = re.search(r'^(\d+),,' + event.split(':')[0], r.stderr.decode(errors='replace'), re.M)
    return (int(m.group(1)) if m else None), r.stdout.strip()


def cell(a1, a2, b):
    """a1, a2, b: lists of runs (one run: IQR 0). Returns verdict, ratio, spread."""
    def mi(x):
        s = sorted(x)
        return (s[len(s) // 2], (s[3] - s[1]) if len(s) == 5 else 0)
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
    for v in ('LOSE', 'UNDECIDED'):
        if v in vs:
            return v
    return 'PASS' if 'RECOVERED' in vs else 'NEUTRAL'


def population():
    sys.path.insert(0, EV)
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
    for nm, s in (('rare', rare.encode()), ('dense', dense.encode()), ('lit', lit.encode()), ('random', rb)):
        fn = f'{d}/{nm}.subj'; open(fn, 'wb').write(s); out[nm] = fn
    return out


def pop_one(t, core):
    key, flags, enc, pat = t[0], t[4], t[5], t[6]
    if 'i' in flags:
        pat = '(?i)' + pat
    d = f'{OUT}/pop/{key}'
    ea, ba = compile_arm('A', pat, enc, ARMS['A'], d + '/A', True)
    eb, bb = compile_arm('B', pat, enc, ARMS['B'], d + '/B', True)
    if ea is None or eb is None:
        return [f'{key}\t-\t-\tBUILD-FAIL\n']
    if ba == bb:
        return [f'{key}\tall\t-\t-\t-\t-\t-\tNEUTRAL\tsame-bytes\n']
    subs = subjects(t[6], key, d)
    res = []
    for reg, sub, chunk in REGIMES:
        a1, oa = perf(ea, subs[sub], 'instructions:u', core, 1, chunk)
        a2, _ = perf(ea, subs[sub], 'instructions:u', core, 1, chunk)
        b, ob = perf(eb, subs[sub], 'instructions:u', core, 1, chunk)
        if None in (a1, a2, b):
            res.append(f'{key}\t{reg}\t{sub}\tPERF-FAIL\n'); continue
        v, ratio, sp = cell([a1], [a2], [b])
        ans = 'same' if oa == ob else 'ANSWER-DIFF'
        res.append(f'{key}\t{reg}\t{sub}\t{a1}\t{a2}\t{b}\t{ratio:.4f}\t{v}\t{ans}\n')
    return res


def representatives():
    cells = []
    lf = BENCH + '/lookflip'
    for f in sorted(os.listdir(lf + '/patterns')):
        if f.endswith('.rx'):
            cells.append(('lookflip/' + f[:-3], open(f'{lf}/patterns/{f}', 'rb').read().decode().rstrip('\n')))
    cells.append(('syntax/lkb-pos', '(?<=item )done'))
    subs = sorted(f'{lf}/throughput/{f}' for f in os.listdir(lf + '/throughput') if f.endswith('.bin'))
    return cells, subs


def rep_all(f):
    cells, subs = representatives()
    if GREP:
        cells = [c for c in cells if re.search(GREP, c[1])]
    if LIMIT:
        cells = cells[:LIMIT]
    for name, pat in cells:
        for layer, extra in (('scalar', []), ('simd', ['-fmemfn-simd'])):
            d = f'{OUT}/rep/{name.replace("/", "_")}/{layer}'
            ea, ba = compile_arm('A', pat, '', ARMS['A'] + extra, d + '/A', False)
            eb, bb = compile_arm('B', pat, '', ARMS['B'] + extra, d + '/B', False)
            if ea is None or eb is None:
                f.write(f'{name}\t{layer}\t-\tBUILD-FAIL\n'); f.flush(); continue
            if ba == bb:
                f.write(f'{name}\t{layer}\tall\t-\t-\t-\t-\tNEUTRAL\tsame-bytes\n'); f.flush(); continue
            for s in subs:
                a1 = [perf(ea, s, 'cycles:u', 7, 3)[0] for _ in range(5)]
                a2 = [perf(ea, s, 'cycles:u', 7, 3)[0] for _ in range(5)]
                bl = [perf(eb, s, 'cycles:u', 7, 3)[0] for _ in range(5)]
                oa = perf(ea, s, 'instructions:u', 7, 1)[1]; ob = perf(eb, s, 'instructions:u', 7, 1)[1]
                if None in a1 + a2 + bl:
                    f.write(f'{name}\t{layer}\t{os.path.basename(s)}\tPERF-FAIL\n'); continue
                v, ratio, sp = cell(a1, a2, bl)
                if v == 'UNDECIDED':    # rule 1: re-run once, the A/A pair and arm B together; read only the re-run
                    a1 = [perf(ea, s, 'cycles:u', 7, 3)[0] for _ in range(5)]
                    a2 = [perf(ea, s, 'cycles:u', 7, 3)[0] for _ in range(5)]
                    bl = [perf(eb, s, 'cycles:u', 7, 3)[0] for _ in range(5)]
                    v, ratio, sp = cell(a1, a2, bl); v += '(rerun)'
                f.write(f'{name}\t{layer}\t{os.path.basename(s)}\t{statistics.median(a1)}\t{statistics.median(a2)}\t'
                        f'{statistics.median(bl)}\t{ratio:.4f}\t{v}\t{"same" if oa == ob else "ANSWER-DIFF"}\n'); f.flush()


def main():
    pop = population()
    if DRY:
        assert os.access(P, os.X_OK), P
        cells, subs = representatives()
        print(f'would time {len(pop)} population keys x {len(REGIMES)} regime cells (instructions:u, 6 workers) and '
              f'{len(cells)} representative patterns x {len(subs)} subjects x 2 layers (cycles:u, taskset -c 7)')
        print('boxqueue: expect population=%d' % len(pop))
        return
    os.makedirs(OUT, exist_ok=True)
    with open(f'{OUT}/pop.tsv', 'w') as f:
        f.write('key\tregime\tsubject\tA1\tA2\tB\tB/A\tverdict\tanswers\n')
        with ThreadPoolExecutor(6) as ex:
            futs = [ex.submit(pop_one, t, 1 + i % 6) for i, t in enumerate(pop)]
            for fu in futs:
                for ln in fu.result():
                    f.write(ln)
                f.flush()
    with open(f'{OUT}/rep.tsv', 'w') as f:
        f.write('cell\tlayer\tsubject\tA1med\tA2med\tBmed\tB/A\tverdict\tanswers\n')
        rep_all(f)
    # verdicts
    out = open(f'{OUT}/verdict.txt', 'w')
    by = {}
    movers = set()
    above = []
    diffs = 0
    for ln in open(f'{OUT}/pop.tsv').read().splitlines()[1:]:
        t = ln.split('\t')
        if len(t) < 9:
            out.write('POP-INCOMPLETE ' + ln + '\n'); continue
        if t[8] == 'ANSWER-DIFF':
            diffs += 1
        if t[8] == 'same-bytes':
            continue
        movers.add(t[0]); by.setdefault(t[1], []).append(t[7])
        if float(t[6]) > 1.0:
            above.append(ln)
    out.write(f'population: {len(pop)} keys, {len(movers)} movers timed, answer diffs {diffs}\n')
    for reg in ('rare', 'dense', 'lit', 'random', 'chunk512'):
        vs = by.get(reg, [])
        out.write(f'population regime {reg}: {regime_verdict(vs)} ({len(vs)} cells: ' +
                  ', '.join(f'{v} {vs.count(v)}' for v in ('LOSE', 'UNDECIDED', 'RECOVERED', 'NEUTRAL')) + ')\n')
    out.write(f'instructions:u ratios above 1.000: {len(above)} (listed in pop.tsv)\n')
    rb = {}
    for ln in open(f'{OUT}/rep.tsv').read().splitlines()[1:]:
        t = ln.split('\t')
        if len(t) < 9 or t[8] == 'same-bytes':
            continue
        if t[8] == 'ANSWER-DIFF':
            diffs += 1
        rb.setdefault(t[1], []).append(t[7].replace('(rerun)', ''))
    for layer in ('scalar', 'simd'):
        vs = rb.get(layer, [])
        out.write(f'representative {layer}: {regime_verdict(vs)} ({len(vs)} cells)' +
                  (' [report only, D210]' if layer == 'simd' else '') + '\n')
    out.write(f'answer diffs (all): {diffs}\nTIMING DONE\n')
    out.close()
    print(open(f'{OUT}/verdict.txt').read())


main()
