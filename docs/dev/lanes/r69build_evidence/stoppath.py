#!/usr/bin/env python3
"""stoppath.py: the STOP-PATH BOUND LISTING of walk_bound.md rev 3 §4.3, for arm64 AND x86 listings (lane r69build; ported
from docs/dev/lanes/r69d3_evidence/stoppath3.py, whose reading and row rule it keeps). A LISTING with no red condition
(R-3 item 1): it prints a verdict per row and the counts; nothing it prints stops a run. The verdict is gcc 15.2's on the
Linux box (x86, AT&T syntax as gcc -S writes it); the Mac's gcc-16 arm64 reading is DIRECTIONAL.

    stoppath.py --selftest
    stoppath.py compile CC OPT SRCDIR OUTDIR IDS...   (writes OUTDIR/ID/{subj,cut,mark}/ID.{c,s}, then reads them)
    stoppath.py reread RUNDIR IDS...                  (reads listings a run already wrote; compiles nothing)

The instruction syntax is read from each listing (ISA below: arm64 when it holds an `ldrb`/`ldr` line, x86 when it holds
a `movz..`/`cmp.`/`j..` line); both tables say what a byte load, a compare, a conditional and an unconditional branch, a
label and a function head are, and nothing else differs between the two readings.

Texts per row: SUBJ (as emitted), CUT (SUBJ less the gcc arm's `if (!(BOUND)) break; `, nothing else), MARK (CUT with
`__asm__ volatile ("WLCOPY"); ` in its place). Each compiled `CC OPT -S`, never assembled (the marker is a listing token).
A text with no bound prints NOBOUND and is not read.

THE READING (rev 2's, §4.3): a byte loop is a byte load and, within 8 instructions, a conditional branch that jumps back
(the stop path starts at its fallthrough) or jumps forward while a branch within 11 instructions jumps back (the stop path
starts at its target). Its SIGNATURE is the compares between the load and that branch, each reduced to its immediates.
Its stop path runs, in listing order, up to the first load or unconditional jump; `sb` counts its conditional branches
(x86: `j<cc>`, not `jmp`; arm64: `b.<cc>`, `cbz`, `cbnz`, `tbz`, `tbnz`).

THE ROW RULE (rev 3, FI-2, FI-3): per function F with copies = markers in MARK's F > 0: G = the signatures of MARK's byte
loops whose stop path holds the marker; MS = MARK's loops of a signature in G, in listing order; the MARKED INDICES are the
positions in MS of the loops that hold the marker. SUBJ's and CUT's loops of a signature in G, in listing order, must
number len(MS) each, and the marked indices must number `copies`, else every copy of F is UNREAD. A copy at marked index k
KEEPS the bound iff SUBJ[k].sb > CUT[k].sb, else it is MERGED. The other indices are LISTED (`other=k:a/b`), never
counted. Row: MERGED if any copy is MERGED (MERGED dominates UNREAD); else UNREAD if any copy is UNREAD; else KEPT.
Prints `ID VERDICT F:copies:kept[:unread][ other=..]...`.

--selftest: per ISA, two small PLANTED LISTINGS written here as literals, independent of any compiler (FI-1): `kept` (SUBJ's
stop path has the bound's compare and branch, CUT's not) must read KEPT; `merged` (SUBJ's marked copy has it deleted; a
second, unmarked loop of the same signature whose sb rises, the FI-2 decoy; and a second function with no readable loop,
the FI-3 precedence case) must read MERGED. 4 of 4 is a PASS."""
import collections, concurrent.futures as cf, os, re, subprocess, sys

GA = r'#define RX_MF\d+_WL\([^)]*\) \{ const unsigned char.*?rx_mf\d+_c = \(size_t\)\(rx_mf\d+_p - rx_mf\d+_s\); '
BOUND = re.compile('(' + GA + r')(if \(!\(rx_mf\d+_c(?: \+ \d+)? < rx_mf\d+_n\)\) break; )')

ISA = {
    'arm64': dict(
        fn=re.compile(r'^(_[A-Za-z_][\w.$]*):'), lab=re.compile(r'^(L\w+):'),
        cb=re.compile(r'^\s+(b\.?(?:eq|ne|cs|hs|cc|lo|mi|pl|vs|vc|hi|ls|ge|lt|gt|le)|cbz|cbnz|tbz|tbnz)\s+(.*)$'),
        ub=re.compile(r'^\s+b\s+(L\w+)\s*$'), load=re.compile(r'^\s+(ldrb|ldrh|ldr|ldp|ldrsb)\s'),
        byte=re.compile(r'^\s*ldrb\s'), ret=re.compile(r'^\s*ret\b'),
        cmp=('cmp', 'cmn', 'ccmp', 'ccmn'), tst=('tst', 'ands'),
        reg=r'\bL\w+|\b[wx]\d+\b|\bxzr\b|\bwzr\b|\bsp\b', imm=r'-?\d+',
        target=lambda m: m.group(2).split(',')[-1].strip()),
    'x86': dict(
        fn=re.compile(r'^([A-Za-z_][\w.$]*):'), lab=re.compile(r'^(\.L\w+):'),
        cb=re.compile(r'^\s+(j(?!mp\b)[a-z]+)\s+(\.L\w+)\s*$'),
        ub=re.compile(r'^\s+jmp\s+(\.L\w+)\s*$'),
        load=re.compile(r'^\s+(mov[a-z]*|cmp[bwlq]?|test[bwlq]?|add[bwlq]?|sub[bwlq]?)\s+[^,]*\('),
        byte=re.compile(r'^\s*(movzbl|movzbw|movzbq|movsbl|movsbq|movzx|movsx|movb)\s+[^,]*\('),
        ret=re.compile(r'^\s*ret[lq]?\b'),
        cmp=('cmp', 'cmpb', 'cmpw', 'cmpl', 'cmpq'), tst=('test', 'testb', 'testw', 'testl', 'testq'),
        reg=r'%\w+|\.L\w+', imm=r'\$-?\d+',
        target=lambda m: m.group(2).strip()),
}


def isa_of(s):
    """The listing's instruction syntax: arm64 or x86, read from its own lines."""
    if re.search(r'^\t(ldrb|ldr|b\.[a-z]{2}|cbz|cbnz)\t', s, re.M):
        return 'arm64'
    return 'x86'


def funcs(s, T):
    F, cur = collections.OrderedDict(), None
    for line in s.split('\n'):
        m = T['fn'].match(line)
        if m and not T['lab'].match(line):
            cur = m.group(1); F[cur] = []; continue
        if cur is not None:
            F[cur].append(line)
    return F


def norm(line, T):
    ops = line.strip().split(None, 1)
    if T['cb'].match(line):
        return ops[0]
    if ops[0] in T['tst']:
        return 't'
    if ops[0] not in T['cmp']:
        return ''
    x = re.sub(T['reg'], '', ops[1] if len(ops) > 1 else '')
    return ' '.join(v.lstrip('$') for v in re.findall(T['imm'], x)) or 'r'


def loops(lines, T):
    ins = [(i, l) for i, l in enumerate(lines) if l.startswith('\t') and not l.startswith('\t.') and not l.startswith('\t;')
           and not l.startswith('\t#')]
    lab = {}
    for i, l in enumerate(lines):
        m = T['lab'].match(l)
        if m:
            lab[m.group(1)] = i
    res = []
    for k, (i, l) in enumerate(ins):
        if not T['byte'].match(l):
            continue
        for kk in range(k + 1, min(k + 9, len(ins))):
            j, lj = ins[kk]
            m = T['cb'].match(lj)
            if T['ub'].match(lj) or T['ret'].match(lj):
                break
            if not m:
                continue
            tgt = T['target'](m)
            if tgt not in lab:
                break
            if lab[tgt] <= i:
                start = kk + 1
            else:
                def back(x):
                    u, c = T['ub'].match(x[1]), T['cb'].match(x[1])
                    if not (u or c):
                        return None
                    tt = u.group(1) if u else T['target'](c)
                    return lab.get(tt, 10 ** 9) <= i
                closes = False
                for x in ins[kk + 1:kk + 12]:
                    if T['ret'].match(x[1]):
                        break
                    if back(x):
                        closes = True; break
                    if T['ub'].match(x[1]):
                        break
                if not closes:
                    break
                t = lab[tgt]
                start = next((q for q, x in enumerate(ins) if x[0] > t), len(ins))
            sig = tuple(v for v in (norm(x[1], T) for x in ins[k + 1:kk + 1]) if v)
            sb, mk = 0, False
            for q in range(start, min(start + 40, len(ins))):
                x = ins[q][1]
                if 'WLCOPY' in x:
                    mk = True
                if T['load'].match(x) or T['ub'].match(x):
                    break
                if T['cb'].match(x):
                    sb += 1
            res.append((sig, sb, mk))
            break
    return res


def verdict(L, T):
    """L: {'subj','cut','mark'} -> funcs(). Returns (verdict, parts): rev 3's row rule."""
    merged = unread = False; parts = []
    for f, lines in L['mark'].items():
        cp = sum('WLCOPY' in l for l in lines)
        if not cp:
            continue
        ml = loops(lines, T)
        gs = {s for s, _, mk in ml if mk}
        ms = [x for x in ml if x[0] in gs]
        mi = [k for k, x in enumerate(ms) if x[2]]
        a = [sb for s, sb, _ in loops(L['subj'].get(f, []), T) if s in gs]
        b = [sb for s, sb, _ in loops(L['cut'].get(f, []), T) if s in gs]
        if not gs or len(a) != len(ms) or len(b) != len(ms) or len(mi) != cp:
            unread = True; parts.append('%s:%d:0:%d' % (f, cp, cp)); continue
        kept = sum(a[k] > b[k] for k in mi)
        if kept < cp:
            merged = True
        oth = ','.join('%d:%d/%d' % (k, a[k], b[k]) for k in range(len(ms)) if k not in mi)
        parts.append('%s:%d:%d' % (f, cp, kept) + (' other=' + oth if oth else ''))
    return ('MERGED' if merged else 'UNREAD' if unread else 'KEPT'), parts


# ---- the planted listings (no compiler), one pair per instruction syntax ------------------------------------------------
PLANT = {
    'arm64': dict(fn=lambda n: '_' + n, lab=lambda n: 'L' + n,
                  loop=lambda lab, tail, stop: [lab + ':', '\tldrb\tw3, [x0], 1', '\tcmp\tw3, 48', '\tbne\t' + lab] +
                  ['\t' + s for s in stop] + ['\tldrb\tw4, [x0]', '\tb\t' + tail],
                  bnd=['cmp\tx1, x2', 'bls\tL90'], ret='\tret', other=['\tmov\tx0, 1']),
    'x86': dict(fn=lambda n: n, lab=lambda n: '.L' + n,
                loop=lambda lab, tail, stop: [lab + ':', '\tmovzbl\t(%rdi,%rax), %ecx', '\taddq\t$1, %rax',
                                              '\tcmpb\t$48, %cl', '\tjne\t' + lab] +
                ['\t' + s for s in stop] + ['\tmovzbl\t1(%rdi,%rax), %edx', '\tjmp\t' + tail],
                bnd=['cmpq\t%rsi, %rax', 'jnb\t.L90'], ret='\tret', other=['\tmovl\t$1, %eax']),
}


def _plant(isa, kind):
    P = PLANT[isa]
    L2, L3, L90 = P['lab']('2'), P['lab']('3'), P['lab']('90')
    fn = lambda name, body: [P['fn'](name) + ':'] + body + [L90 + ':', P['ret']]
    if kind == 'kept':     # one copy; SUBJ keeps the bound on the stop path
        S = fn('f', P['loop'](L2, L90, P['bnd'])); C = fn('f', P['loop'](L2, L90, []))
        M = fn('f', P['loop'](L2, L90, ['WLCOPY']))
    else:                  # merged: the marked copy (index 1) lost the bound; an unmarked WT-like loop (index 0) of the same
                           # signature gained a branch (FI-2's decoy); g has a marker but no readable loop (FI-3's case)
        S = fn('f', P['loop'](L2, L3, P['bnd']) + P['loop'](L3, L90, []))
        C = fn('f', P['loop'](L2, L3, []) + P['loop'](L3, L90, []))
        M = fn('f', P['loop'](L2, L3, []) + P['loop'](L3, L90, ['WLCOPY']))
        g = P['other'] + ['\tWLCOPY']
        S += fn('g', g); C += fn('g', g); M += fn('g', g)
    texts = {k: '\n'.join(v) + '\n' for k, v in (('subj', S), ('cut', C), ('mark', M))}
    return texts


def selftest():
    bad = n = 0
    for isa in ('arm64', 'x86'):
        for kind, want in (('kept', 'KEPT'), ('merged', 'MERGED')):
            texts = _plant(isa, kind)
            got_isa = isa_of(texts['subj'])
            T = ISA[got_isa]
            v, parts = verdict({k: funcs(t, T) for k, t in texts.items()}, T)
            ok = v == want and got_isa == isa
            n += 1; bad += not ok
            print('selftest %-5s %-6s want %-6s got %-6s (read as %s) %s  %s' % (isa, kind, want, v, got_isa,
                  'ok' if ok else 'FAIL', ' '.join(parts)))
    print('selftest: %d of %d %s' % (n - bad, n, 'PASS' if not bad else 'FAIL'))
    return 1 if bad else 0


# ---- the runs -------------------------------------------------------------------------------------------------------------
def texts_of(t):
    m = BOUND.search(t)
    if m:
        return dict(subj=t, cut=t[:m.start(2)] + t[m.end(2):],
                    mark=t[:m.start(2)] + '__asm__ volatile ("WLCOPY"); ' + t[m.end(2):])
    return None


def compile_one(cc, opt, src, out, i):
    T = texts_of(open(os.path.join(src, i + '.c'), encoding='latin-1').read())
    if T is None:
        return i + ' NOBOUND'
    for k, v in T.items():
        d = os.path.join(out, i, k); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, i + '.c'), 'w', encoding='latin-1').write(v)
        r = subprocess.run(cc.split(':') + [opt, '-S', '-I', src, '-o', os.path.join(d, i + '.s'), os.path.join(d, i + '.c')],
                           capture_output=True)
        if r.returncode:
            return i + ' CCFAIL ' + k
    return reread_one(out, i)


def reread_one(run, i):
    try:
        raw = {k: open(os.path.join(run, i, k, i + '.s'), encoding='latin-1').read() for k in ('subj', 'cut', 'mark')}
    except FileNotFoundError:
        return i + ' NOLISTING'
    T = ISA[isa_of(raw['subj'])]
    v, parts = verdict({k: funcs(t, T) for k, t in raw.items()}, T)
    return '%s %s %s' % (i, v, ' '.join(parts))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--selftest']:
        sys.exit(selftest())
    if a[:1] == ['compile']:
        cc, opt, src, out = a[1:5]; ids = a[5:]; fn = lambda i: compile_one(cc, opt, src, out, i)
    elif a[:1] == ['reread']:
        run = a[1]; ids = a[2:]; fn = lambda i: reread_one(run, i)
    else:
        sys.exit(__doc__)
    with cf.ThreadPoolExecutor(4) as ex:
        for line in ex.map(fn, ids):
            print(line, flush=True)
