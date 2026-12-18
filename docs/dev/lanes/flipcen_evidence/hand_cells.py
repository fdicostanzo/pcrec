#!/usr/bin/env python3
"""flipcen C-b1 CENSUS cells: hand-edited LC arms vs TODAY, instructions:u only, five regimes.
usage: hand_cells.py PCREC OUTDIR cells.tsv   (cells.tsv: name<TAB>pattern in the rxt pattern-esc form<TAB>encoding)
Arms: A = default compile (today); B1 = LC stated only where the derivation has NO gap alignment (else A's bytes);
B2 = LC stated, gap entries included. One run per cell (instructions:u is deterministic; A is also run twice, the
A/A spread is reported). Verdict per cell by THE VERDICT RULE rules 1-4 with IQR 0."""
import sys, os, re, subprocess, random, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lcderive as L
P, OUT, CELLS = sys.argv[1:4]
INC = os.path.dirname(os.path.dirname(os.path.abspath(P))) + '/lib'
os.makedirs(OUT, exist_ok=True)
FLOOR = 1.044
def decode(p): return p.replace('\\\\', '\\')
def run(cmd, **k): return subprocess.run(cmd, capture_output=True, text=True, timeout=300, **k)

def facts(pat, enc):
    c = [P, '--features', 'all', '--emit-facts', '--pattern-esc', '--pattern', '"' + pat + '"'] + (['-e', enc] if enc else [])
    d = {}
    for ln in run(c).stdout.splitlines():
        t = ln.split('\t')
        if len(t) == 3 and t[0] in ('byte', 'utf8'): d[t[1]] = t[2].strip('"')
    return d

def subjects(pat, name, enc):
    p = re.sub(r'\\\\.', lambda m: '1' if m.group(0)[-1] in 'dwWD' else '', pat)   # fliploss1 measure.py's own generator, verbatim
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
    d = {}
    for nm, s in (('rare', rare), ('dense', dense), ('lit', lit)):
        fn = f'{OUT}/{name}.{nm}'; open(fn, 'w').write(s); d[nm] = fn
    fn = f'{OUT}/{name}.random'; open(fn, 'wb').write(rb); d['random'] = fn
    return d

def derive_lc(pat, f, flags=''):
    ex = L.expand_top(L.parse(decode(pat), flags))
    run_tok = f.get('RX_REQ_RUN', 'none')
    if run_tok != 'none':
        sets, k = L.parse_run(run_tok); m = L.run_matcher(sets); ent = 'run ' + run_tok
    else:
        b = int(f['RX_REQ_BYTE']); m = L.byte_matcher(b); ent = 'byte %d' % b
    r = L.derive(ex, m)
    return ent, r

def build(name, tag, c_path, h_path):
    drv = open(HERE + '/driver.c').read().replace('PFX.h', os.path.basename(h_path))
    dp = f'{OUT}/{name}{tag}_drv.c'; open(dp, 'w').write(drv)
    exe = f'{OUT}/{name}{tag}.exe'
    r = run(['gcc', '-O2', '-w', '-std=gnu11', '-I' + INC, '-I' + OUT, '-o', exe, c_path, dp])
    return exe if r.returncode == 0 else (sys.stderr.write('CC FAIL %s %s\n%s\n' % (name, tag, r.stderr[-400:])) or None)

def instr(exe, subj, chunk=None):
    c = ['taskset', '-c', '7', 'perf', 'stat', '-x,', '-e', 'instructions:u', exe, subj, '1'] + ([str(chunk)] if chunk else [])
    r = run(c)
    m = re.search(r'^(\d+),,instructions', r.stderr, re.M)
    return (int(m.group(1)) if m else None), r.stdout.strip()

def cell_verdict(a1, a2, b):
    # rule 1 (A/A spread) first; instructions are deterministic so MED = the one run, IQR 0
    spread = max(a1, a2) / min(a1, a2)
    if spread > FLOOR: return 'UNDECIDED', b / a1
    if b > a1 and b / a1 > FLOOR: return 'LOSE', b / a1
    if a1 > b and a1 / b > FLOOR: return 'RECOVERED', b / a1
    return 'NEUTRAL', b / a1

res = open(f'{OUT}/cells.out.tsv', 'w'); lcl = open(f'{OUT}/lc.out.txt', 'w')
res.write('pattern\tarm\tregime\tsubject\tA1\tA2\tB\tB/A\tverdict\tanswers\n')
for ln in open(CELLS):
    if not ln.strip() or ln.startswith('#'): continue
    name, pat, enc = (ln.rstrip('\n').split('\t') + [''])[:3]
    f = facts(pat, enc)
    ca = f'{OUT}/{name}A.c'; ha = f'{OUT}/{name}A.h'
    cmd = [P, '--features', 'all', '-p', 'rx', '-o', ca, '--pattern-esc', '--pattern', '"' + pat + '"'] + (['-e', enc] if enc else [])
    if run(cmd).returncode: lcl.write(f'{name}\t{pat}\tCOMPILE-FAIL\n'); continue
    # the file stem the artifact uses for its header is derived from -o; rename for the driver
    hdr = os.path.basename(ca)[:-2] + '.h'
    exeA = build(name, 'A', ca, f'{OUT}/{hdr}')
    try: ent, r = derive_lc(pat, f)
    except Exception as e:
        lcl.write(f'{name}\t{pat}\tNO-DERIVE {type(e).__name__} {e}\t{f.get("RX_ENGINE")}\n'); ent, r = None, None
    subs = subjects(pat, name, enc)
    arms = []
    if r and r['lc']:
        W = min(len(r['lc']), 8)
        lcj = [sorted(s) for s, e in r['lc'][:W]]
        lcl.write(f'{name}\t{pat}\t{ent}\tHANDOFF {f.get("RX_REQ_HANDOFF")}\tn={r["n"]} live={r["n_live"]} gap={r["gap"]} W={W} ' + ' '.join(('E' if e else 'H') + str(len(s)) for s, e in r['lc'][:W]) + '\n')
        for arm in ('B1', 'B2'):
            if arm == 'B1' and r['gap']:
                arms.append((arm, None)); continue   # (b)1 does not state a gap entry: arm B1's bytes = A's
            jp = f'{OUT}/{name}{arm}.json'; json.dump(lcj, open(jp, 'w'))
            cb = f'{OUT}/{name}{arm}.c'
            rr = run(['python3', '-I', HERE + '/lcxform.py', ca, cb, jp])
            if rr.returncode: lcl.write(f'  XFORM FAIL {arm} {rr.stderr[-200:]}\n'); continue
            # V1 check: the edit moves bytes only at the PRE site (diff hunks reported)
            dd = run(['diff', ca, cb]).stdout.count('\n')
            lcl.write(f'  {arm}: diff lines {dd}\n')
            arms.append((arm, build(name, arm, cb, f'{OUT}/{hdr}')))
    else:
        lcl.write(f'{name}\t{pat}\t{ent}\tNO LC STATED ({r["cause"] if r else "?"}; n={r["n"] if r else "?"}) -> B = A bytes\n' if r else '')
    lcl.flush()
    for arm, exeB in arms:
        for reg, sub, chunk in [('rare', 'rare', None), ('dense', 'dense', None), ('lit', 'lit', None), ('random', 'random', None),
                                ('chunk512', 'rare', 512), ('chunk512', 'dense', 512), ('chunk512', 'lit', 512), ('chunk512', 'random', 512)]:
            sp = subs[sub]
            a1, oa = instr(exeA, sp, chunk); a2, _ = instr(exeA, sp, chunk)
            if exeB is None: b, ob = a1, oa    # arm B bytes = A bytes (no stated LC at this unit)
            else: b, ob = instr(exeB, sp, chunk)
            if None in (a1, a2, b): res.write(f'{name}\t{arm}\t{reg}\t{sub}\tFAIL\n'); continue
            v, ratio = cell_verdict(a1, a2, b)
            ans = 'same' if oa == ob else f'DIFF({oa}|{ob})'
            res.write(f'{name}\t{arm}\t{reg}\t{sub}\t{a1}\t{a2}\t{b}\t{ratio:.3f}\t{v}\t{ans}\n'); res.flush()
