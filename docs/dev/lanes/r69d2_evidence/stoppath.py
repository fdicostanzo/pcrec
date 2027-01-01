#!/usr/bin/env python3
"""stoppath.py CC OPT SRCDIR OUTDIR IDS...: the STOP-PATH BOUND COUNTER of walk_bound.md rev 2 §4.3 (prototype, arm64
listings; DIRECTIONAL on the Mac, gcc-16). It reads WHERE the bound is, not a whole-function count.

Texts per row (as stopbound.py): SUBJ (as emitted), CUT (SUBJ less the gcc arm's `if (!(BOUND)) break; `, nothing else),
MARK (CUT with `__asm__ volatile ("WLCOPY"); ` in its place: copies per function). Compiled `CC OPT -S`.
A BYTE LOOP of a listing: an `ldrb` and, within 8 instructions, a conditional branch that either jumps back (target label
at or before the ldrb: the loop continues, so the STOP PATH starts at the fallthrough) or jumps forward while a later branch
(within 11 instructions, before any `ret` or other unconditional `b`) jumps back (the STOP PATH starts at the branch's target). Its SIGNATURE: the compares after the ldrb up to that
branch, each reduced to its immediates, and the branch's condition (the stop test's own constants; pointer steps scheduled
into it, register choice and the ands/tst spelling move with register pressure alone). Its STOP PATH: from that start, in listing order,
up to the first load; `sb` = the conditional branches on it.
Per function F and signature g: the stop paths of SUBJ and of CUT are paired in listing order; a pair KEEPS the bound iff
SUBJ's sb exceeds CUT's. G is the set of signatures of MARK's loops whose stop path holds the marker (none: UNREAD); SUBJ's and
CUT's loops of a signature in G are paired in listing order (equal counts, at least the copies, else UNREAD: never a pass),
and F keeps the bound iff at least `copies` pairs have SUBJ's sb above CUT's.
Row verdict: KEPT iff every copy of every F with markers keeps it; MERGED iff one keeps it not; UNREAD on any unread copy.
Prints `ID VERDICT F:copies:kept[,...]`."""
import sys, os, re, subprocess, collections, concurrent.futures as cf
cc, opt, src, out = sys.argv[1:5]; ids = sys.argv[5:]
GA = r'#define RX_MF\d+_WL\([^)]*\) \{ const unsigned char.*?rx_mf\d+_c = \(size_t\)\(rx_mf\d+_p - rx_mf\d+_s\); '
BOUND = re.compile('(' + GA + r')(if \(!\(rx_mf\d+_c(?: \+ \d+)? < rx_mf\d+_n\)\) break; )')
FN = re.compile(r'^(_[A-Za-z_][\w.$]*):')
LAB = re.compile(r'^(L\w+):')
CB = re.compile(r'^\s+(b\.?(?:eq|ne|cs|hs|cc|lo|mi|pl|vs|vc|hi|ls|ge|lt|gt|le)|cbz|cbnz|tbz|tbnz)\s+(.*)$')
UB = re.compile(r'^\s+b\s+(L\w+)\s*$')
LOAD = re.compile(r'^\s+(ldrb|ldrh|ldr|ldp|ldrsb)\s')
def funcs(s):
    F, cur = collections.OrderedDict(), None
    for line in s.split('\n'):
        m = FN.match(line)
        if m: cur = m.group(1); F[cur] = []; continue
        if cur is not None: F[cur].append(line)
    return F
def norm(line):   # a compare's immediates, or a branch's condition; anything else (pointer steps, register choice) is ''
    ops = line.strip().split(None, 1)
    if CB.match(line): return ops[0]
    if ops[0] in ('tst', 'ands'): return 't'          # one test, spelled either way by register pressure
    if ops[0] not in ('cmp', 'cmn', 'ccmp', 'ccmn'): return ''
    x = re.sub(r'\bL\w+|\b[wx]\d+\b|\bxzr\b|\bwzr\b|\bsp\b', '', ops[1] if len(ops) > 1 else '')
    return ' '.join(re.findall(r'-?\d+', x)) or 'r'
def loops(lines):
    ins = [(i, l) for i, l in enumerate(lines) if l.startswith('\t') and not l.startswith('\t.') and not l.startswith('\t;')]
    lab = {}
    for i, l in enumerate(lines):
        m = LAB.match(l)
        if m: lab[m.group(1)] = i
    res = []
    for k, (i, l) in enumerate(ins):
        if not l.strip().startswith('ldrb'): continue
        for kk in range(k + 1, min(k + 9, len(ins))):
            j, lj = ins[kk]
            m = CB.match(lj)
            if UB.match(lj) or lj.strip().startswith('ret'): break
            if not m: continue
            tgt = m.group(2).split(',')[-1].strip()
            if tgt not in lab: break
            if lab[tgt] <= i: start = kk + 1                      # back-edge: the stop path is the fallthrough
            else:                                                   # forward: the stop path is the target if the loop closes below
                def back(x):   # a branch, conditional or not, to a label at or before the ldrb
                    mm = UB.match(x[1]) or CB.match(x[1])
                    if not mm: return None
                    tt = (mm.group(1) if UB.match(x[1]) else mm.group(2).split(',')[-1].strip())
                    return lab.get(tt, 10**9) <= i
                closes = False
                for x in ins[kk + 1:kk + 12]:
                    if x[1].strip().startswith('ret'): break
                    bk = back(x)
                    if bk: closes = True; break
                    if UB.match(x[1]): break
                if not closes: break
                t = lab[tgt]; start = next((q for q, x in enumerate(ins) if x[0] > t), len(ins))
            sig = tuple(v for v in (norm(x[1]) for x in ins[k + 1:kk + 1]) if v)
            sb, mk = 0, False
            for q in range(start, min(start + 40, len(ins))):
                x = ins[q][1]
                if 'WLCOPY' in x: mk = True
                if LOAD.match(x): break
                u = UB.match(x)
                if u: break
                if CB.match(x): sb += 1
            res.append((sig, sb, mk))
            break
    return res
def one(i):
    t = open(os.path.join(src, i + '.c'), encoding='latin-1').read()
    m = BOUND.search(t)
    if m:
        T = dict(subj=t, cut=t[:m.start(2)] + t[m.end(2):], mark=t[:m.start(2)] + '__asm__ volatile ("WLCOPY"); ' + t[m.end(2):])
    else:
        m2 = re.search('(' + GA + ')', t)
        T = dict(subj=t, cut=t, mark=t[:m2.end(1)] + '__asm__ volatile ("WLCOPY"); ' + t[m2.end(1):])
    L = {}
    for k, v in T.items():
        d = os.path.join(out, i, k); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, i + '.c'), 'w', encoding='latin-1').write(v)
        r = subprocess.run([cc, opt, '-S', '-I', src, '-o', os.path.join(d, i + '.s'), os.path.join(d, i + '.c')], capture_output=True)
        if r.returncode: return i + ' CCFAIL ' + k
        L[k] = funcs(open(os.path.join(d, i + '.s'), encoding='latin-1').read())
    verdict, parts = 'KEPT', []
    for f, lines in L['mark'].items():
        cp = sum('WLCOPY' in l for l in lines)
        if not cp: continue
        gs = {s for s, _, mk in loops(lines) if mk}
        if not gs:
            verdict = 'UNREAD'; parts.append('%s:%d:?' % (f, cp)); continue
        a = [sb for s, sb, _ in loops(L['subj'].get(f, [])) if s in gs]
        b = [sb for s, sb, _ in loops(L['cut'].get(f, [])) if s in gs]
        if len(a) != len(b) or len(a) < cp:
            verdict = 'UNREAD'; parts.append('%s:%d:%d/%d?' % (f, cp, len(a), len(b))); continue
        kept = min(cp, sum(x > y for x, y in zip(a, b)))
        parts.append('%s:%d:%d' % (f, cp, kept))
        if kept < cp and verdict == 'KEPT': verdict = 'MERGED'
    return '%s %s %s' % (i, verdict, ' '.join(parts))
with cf.ThreadPoolExecutor(4) as ex:
    for line in ex.map(one, ids): print(line, flush=True)
