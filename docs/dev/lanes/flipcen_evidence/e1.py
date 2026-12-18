#!/usr/bin/env python3
"""flipcen C-E1 / C-E2: run-length census of the forward machine's self-loop runs, per ENTRY kind, by instrumenting the
emitted C (counters only, behaviour-neutral), and the C-E2 per-state-skip hand edit (stay tables for eligible seed states).
usage: e1.py PCREC OUTDIR census.tsv BENCHDIR     BENCHDIR = pcrec-bench/bench/lookflip (read-only)
FROZEN BEFORE DATA (D149): B = 6 (run-length break-even, [OPT-3-RUNEND]); a CELL = one machine x one subject; a cell PASSES
C-E1 when >= 5% of its subject bytes lie inside SEED-ENTERED runs (entered by a seed assignment, in a non-s0 member state of
the seed column) LONGER than B; C-E1 PROCEEDS when at least one cell passes. C-E2: a member is STILL STUCK when, with the
per-state skip in (eligible = non-s0 seed state, stay >= 32 bytes, not accepting, cap 4 by stay), its table steps are >= 50%
of the subject length; 'walk-stuck' (before the skip) = the same >= 50% test on the unedited machine."""
import sys, os, re, subprocess, collections, random, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from seedtab import machine
P, OUT, CENSUS, BENCH = sys.argv[1:5]
INC = os.path.dirname(os.path.dirname(os.path.abspath(P))) + '/lib'
os.makedirs(OUT, exist_ok=True)
B = 6
N = 200000
def run(cmd, **k): return subprocess.run(cmd, capture_output=True, text=True, timeout=300, **k)

def subjects(pat_esc, name):
    p = re.sub(r'\\\\.', lambda m: '1' if m.group(0)[-1] in 'dwWD' else '', pat_esc)
    p = re.sub(r'\{[^}]*\}', '', p); p = re.sub(r'\(\?[<=!*:a-zA-Z-]*', '', p)
    alpha = sorted(set(re.findall(r'[A-Za-z0-9]', p)))[:8] or ['a']
    rnd = random.Random(name)
    fill = [c for c in 'qzjkvwxyp' if c not in alpha] or ['~']
    dense = ''.join(rnd.choice(alpha + [' ']) for _ in range(N))
    rare = ''.join(rnd.choice(alpha) if rnd.random() < 1 / 256 else rnd.choice(fill) for _ in range(N))
    q = re.sub(r'\\\\[dwsDWS]', '', pat_esc); q = re.sub(r'\(\?[<=!*]+', '', q); q = re.sub(r'\(\?[a-zA-Z-]*[:)]', '', q); q = re.sub(r'\{[^}]*\}', '', q)
    lit_alpha = sorted(set(re.findall(r'[A-Za-z0-9:]', q)) | (set('0123456789') if '\\\\d' in pat_esc else set()))
    lit = ''.join(rnd.choice(lit_alpha + [' ']) for _ in range(N))
    d = {}
    for nm, s in (('rare', rare), ('dense', dense), ('lit', lit)):
        fn = f'{OUT}/{name}.{nm}'; open(fn, 'w').write(s); d[nm] = fn
    fn = f'{OUT}/{name}.random'; open(fn, 'wb').write(bytes(rnd.randrange(256) for _ in range(N))); d['random'] = fn
    return d

STEP = re.compile(r'forward_state = rx_forward_step\(rx_forward_next_state, (forward_state|forward_view_state), rx_forward_byte_class\[subject\[scan_position\+\+\]\]\);')
SEEDL = re.compile(r'^(\s*)(rx_forward_state )?forward_state = [^\n]*rx_forward_primed_seed_state\[[^\n]*;\s*$', re.M)

def instrument(src, m, e2=None):
    """returns instrumented source or None. e2 = list of (raw_state, stay_idx_list) to add the per-state skip."""
    ncl = m['ncl']; premul = m['premul']; nst = len(m['acc'])
    s0 = m['s0'] if m['s0'] is not None else 0
    raw = (lambda i: i * ncl) if premul else (lambda i: i)
    cls = [0] * nst
    for q in m['seeds']:
        if q != s0 and raw(q) < nst: cls[raw(q)] = 2
    if raw(s0) < nst: cls[raw(s0)] = 1
    helper = r'''
#include <stdio.h>
static const unsigned char rxc[%d] = {%s};
static unsigned long rx_h_n[3][2][8], rx_h_b[3][2][8], rx_steps, rx_skipped;
static unsigned rx_cs = (unsigned)-1; static unsigned long rx_run; static int rx_ek;
static void rx_flush(void) {
    if (rx_run && rx_cs < %d) {
        int b = rx_run <= 5 ? 0 : rx_run == 6 ? 1 : rx_run <= 15 ? 2 : rx_run <= 31 ? 3 : rx_run <= 63 ? 4 : rx_run <= 127 ? 5 : rx_run <= 255 ? 6 : 7;
        rx_h_n[rxc[rx_cs]][rx_ek][b]++; rx_h_b[rxc[rx_cs]][rx_ek][b] += rx_run;
    }
    rx_run = 0;
}
__attribute__((destructor)) static void rx_dump(void) {
    fprintf(stderr, "RX_E1 steps=%%lu skipped=%%lu\n", rx_steps, rx_skipped);
    for (int c = 0; c < 3; c++) for (int e = 0; e < 2; e++) for (int b = 0; b < 8; b++)
        if (rx_h_n[c][e][b]) fprintf(stderr, "RX_H %%d %%d %%d %%lu %%lu\n", c, e, b, rx_h_n[c][e][b], rx_h_b[c][e][b]);
}
''' % (nst, ','.join(map(str, cls)), nst)
    tabs = ''
    if e2:
        for k, (q, stay) in enumerate(e2):
            tabs += 'static const unsigned char rx_e2t%d[256] = {%s};\n' % (k, ','.join('1' if b in stay else '0' for b in range(256)))
        helper += tabs
    out = src.replace('#include <string.h>\n', '#include <string.h>\n' + helper, 1)
    if not STEP.search(out): return None
    mstep = STEP.search(out)
    step_new = ('{ unsigned rx_o = %s; if (rx_cs != rx_o) { rx_flush(); rx_cs = rx_o; rx_ek = 0; } '
                'forward_state = rx_forward_step(rx_forward_next_state, %s, rx_forward_byte_class[subject[scan_position++]]); rx_steps++; '
                'if (forward_state == rx_o) rx_run++; else { rx_flush(); rx_cs = forward_state; rx_ek = 0; } }') % (mstep.group(1), mstep.group(1))
    pre = ''
    if e2:
        for k, (q, stay) in enumerate(e2):
            pre += ('if (forward_state == %d) { size_t rx_p0 = scan_position; while (scan_position < subject_length && rx_e2t%d[subject[scan_position]]) scan_position++; '
                    'rx_skipped += scan_position - rx_p0; } ' % (q, k))
        # the skip sits just before the step; the loop's own end test follows
        out = out.replace('        if (scan_position >= subject_length) break;\n        ' + STEP.search(out).group(0),
                          '        ' + pre + '\n        if (scan_position >= subject_length) break;\n        ' + STEP.search(out).group(0), 1)
        if pre not in out: return None
    out = STEP.sub(lambda mm: step_new, out, count=1)
    out, ns = SEEDL.subn(lambda mm: mm.group(0) + ' { rx_flush(); rx_cs = forward_state; rx_ek = 1; }', out)
    if ns == 0: return None
    # flush the last run when the loop ends
    k = '    if (last_accept_position == (size_t)-1) return 0;\n'
    if k not in out: return None
    out = out.replace(k, '    rx_flush();\n' + k, 1)
    return out

def build(name, tag, c, hdr):
    drv = open(HERE + '/driver.c').read().replace('PFX.h', hdr)
    dp = f'{OUT}/{name}{tag}_drv.c'; open(dp, 'w').write(drv)
    exe = f'{OUT}/{name}{tag}.exe'
    r = run(['gcc', '-O1', '-w', '-std=gnu11', '-I' + INC, '-I' + OUT, '-I' + os.path.dirname(CENSUS), '-o', exe, c, dp])
    return exe if r.returncode == 0 else None

def execute(exe, subj, chunk=None):
    r = run([exe, subj, '1'] + ([str(chunk)] if chunk else []))
    steps = skipped = None; hist = []
    for ln in r.stderr.splitlines():
        if ln.startswith('RX_E1'):
            mm = re.search(r'steps=(\d+) skipped=(\d+)', ln); steps, skipped = int(mm.group(1)), int(mm.group(2))
        elif ln.startswith('RX_H'):
            _, c, e, b, n, by = ln.split(); hist.append((int(c), int(e), int(b), int(n), int(by)))
    return r.stdout.strip(), steps, skipped, hist

def analyse(hist, nbytes):
    # bucket 0 = 1-5 (<= B-1), 1 = exactly 6 (= B, not LONGER), 2.. = longer than B
    seed_entered_gt = sum(by for c, e, b, n, by in hist if c == 2 and e == 1 and b >= 2)
    seed_member_gt = sum(by for c, e, b, n, by in hist if c == 2 and b >= 2)
    s0_gt = sum(by for c, e, b, n, by in hist if c == 1 and b >= 2)
    other_gt = sum(by for c, e, b, n, by in hist if c == 0 and b >= 2)
    return dict(seed_entered_gt=seed_entered_gt, seed_member_gt=seed_member_gt, s0_gt=s0_gt, other_gt=other_gt)

# ---- the machines ---------------------------------------------------------------------------
machines = []   # (name, pat_esc, c_path, hdr, src, m, origin)
for ln in open(CENSUS):
    c = ln.rstrip('\n').split('\t')
    if len(c) < 7 or c[2] != 'dfa' or c[3] != 'vm': continue
    h = c[0]; cp = f'{OUT}/{h}A.c'
    cmd = [P, '--features', 'all', '-p', 'rx', '-o', cp, '--pattern-esc', '--pattern', '"' + c[6] + '"'] + (['-i'] if 'i' in c[4] else []) + (['-e', c[5]] if c[5] else [])
    if run(cmd).returncode: continue
    src = open(cp, errors='replace').read()
    m = machine(src, 'forward')
    if not m or isinstance(m, tuple) or m['kind'] != 'primed': continue
    machines.append((h, c[6], cp, h + 'A.h', src, m, 'pop555'))
nb = 0
for f in sorted(glob.glob(BENCH + '/patterns/*.rx')):
    pat = open(f).read().rstrip('\n'); name = 'bench_' + os.path.basename(f)[:-3]
    if not pat or pat == '#': continue
    cp = f'{OUT}/{name}A.c'
    r = run([P, '--features', 'all', '-p', 'rx', '-o', cp, '--pattern', pat])
    if r.returncode: print(name, 'compile refused'); continue
    src = open(cp, errors='replace').read()
    m = machine(src, 'forward')
    if not m or isinstance(m, tuple) or m['kind'] != 'primed': print(name, 'not a primed forward machine'); continue
    machines.append((name, pat.replace('\\', '\\\\'), cp, name + 'A.h', src, m, 'bench'))
print('machines', len(machines), collections.Counter(x[6] for x in machines), file=sys.stderr)

def eligible(m, cap=4, floor=32):
    s0 = m['s0'] if m['s0'] is not None else 0
    cand = [(m['stay'][q], q) for q in m['seeds'] if q != s0 and m['stay'][q] >= floor and not m['acc'][q * m['ncl'] if m['premul'] else q]]
    cand.sort(key=lambda t: (-t[0], t[1]))
    return [q for _, q in cand[:cap]], len([1 for _ in cand])

res = open(f'{OUT}/e1.tsv', 'w')
cols = ['name', 'origin', 's0', 'stopfrom', 'nseeds', 'best_seed_stay', 'n_elig32', 'n_elig1', 'subject', 'regime', 'arm', 'answer', 'steps', 'skipped',
        'seed_entered_gt_B', 'seed_member_gt_B', 's0_gt_B', 'other_gt_B', 'nbytes', 'hist']
res.write('\t'.join(cols) + '\n')
bench_sub = sorted(glob.glob(BENCH + '/subjects/*.bin') + glob.glob(BENCH + '/throughput/*.bin'))
for (name, pat, cp, hdr, src, m, origin) in machines:
    s0 = m['s0'] if m['s0'] is not None else 0
    seeds_non0 = [q for q in m['seeds'] if q != s0]
    best = max([m['stay'][q] for q in seeds_non0], default=0)
    e2sel, nel = eligible(m)
    nel1 = len([q for q in seeds_non0 if m['stay'][q] >= 1])
    inst = instrument(src, m)
    if inst is None: print(name, 'cannot instrument'); continue
    cA = f'{OUT}/{name}I.c'; open(cA, 'w').write(inst)
    exeA = build(name, 'I', cA, hdr)
    exeE = None
    subs = subjects(pat, name)
    cells = [('rare', subs['rare'], None), ('dense', subs['dense'], None), ('lit', subs['lit'], None), ('random', subs['random'], None),
             ('chunk512', subs['rare'], 512), ('chunk512', subs['dense'], 512), ('chunk512', subs['lit'], 512), ('chunk512', subs['random'], 512)]
    if origin == 'bench':
        cells += [('bench', f, None) for f in bench_sub]
    # E2 arms: floor 32 (the C-T5 band) and floor 1 (any self-loop), eligible = non-s0 seed state, not accepting, cap 4
    exes = {'A': exeA}
    clsv = [int(x) for x in re.findall(r'\d+', re.search(r'rx_forward_byte_class\[256\] = \{(.*?)\};', src, re.S).group(1))]
    for arm, floor in (('E2', 32), ('E1f', 1)):
        sel, _ = eligible(m, 4, floor)
        if not sel: exes[arm] = None; continue
        e2 = []
        for q in sel:
            stay = {bb for bb in range(256) if m['T'][q][clsv[bb]] == q}
            e2.append((q * m['ncl'] if m['premul'] else q, stay))
        inst2 = instrument(src, m, e2)
        if inst2:
            cE = f'{OUT}/{name}{arm}.c'; open(cE, 'w').write(inst2); exes[arm] = build(name, arm, cE, hdr)
        else: exes[arm] = None
    for regime, sp, chunk in cells:
        nbytes = os.path.getsize(sp)
        sname = os.path.basename(sp) if regime == 'bench' else sp.rsplit('.', 1)[1]
        for arm, exe in exes.items():
            if exe is None: continue
            ans, steps, skipped, hist = execute(exe, sp, chunk)
            a = analyse(hist, nbytes)
            res.write('\t'.join(map(str, [name, origin, s0, m['stopfrom'], len(seeds_non0), best, nel, nel1, sname, regime, arm, ans, steps, skipped,
                                         a['seed_entered_gt'], a['seed_member_gt'], a['s0_gt'], a['other_gt'], nbytes, ';'.join('%d:%d:%d:%d:%d' % h for h in hist) or '-'])) + '\n')
        res.flush()
