#!/usr/bin/env python3
"""stoppath3.py: the STOP-PATH BOUND LISTING of walk_bound.md rev 3 §4.3 (prototype, arm64 listings; DIRECTIONAL on the
Mac, gcc-16). A LISTING with no red condition (R-3 item 1): it prints a verdict per row and the counts; nothing it prints
stops a run.

    stoppath3.py --selftest
    stoppath3.py compile CC OPT SRCDIR OUTDIR IDS...   (writes OUTDIR/ID/{subj,cut,mark}/ID.{c,s}, then reads them)
    stoppath3.py reread RUNDIR IDS...                  (reads listings a run already wrote; compiles nothing)

Texts per row (rev 2's): SUBJ (as emitted), CUT (SUBJ less the gcc arm's `if (!(BOUND)) break; `, nothing else), MARK (CUT
with `__asm__ volatile ("WLCOPY"); ` in its place). The BYTE LOOP, its SIGNATURE, its STOP PATH and `sb` are rev 2's reading
(functions funcs/norm/loops below are rev 2's `stoppath.py` unchanged).

Rev 3's row rule (FI-2, FI-3):
- Per function F with copies = markers in MARK's F > 0: G = the signatures of MARK's byte loops whose stop path holds the
  marker; MS = MARK's loops of a signature in G, in listing order; the MARKED INDICES are the positions in MS of the loops
  that hold the marker (as the critic's dup4.py). SUBJ's and CUT's loops of a signature in G, in listing order, must number
  len(MS) each, and the marked indices must number `copies`, else every copy of F is UNREAD.
- A copy at marked index k KEEPS the bound iff SUBJ[k].sb > CUT[k].sb, else it is MERGED. The other indices are LISTED
  (`other=k:a/b`), never counted.
- Row: MERGED if any copy is MERGED (MERGED dominates UNREAD); else UNREAD if any copy is UNREAD; else KEPT.
Prints `ID VERDICT F:copies:kept[:unread][ other=..]...`.

--selftest: two small PLANTED LISTINGS, independent of any compiler (FI-1): `kept` (SUBJ's stop path has the bound's compare
and branch, CUT's not) must read KEPT; `merged` (SUBJ's marked copy has it deleted; a second, unmarked loop of the same
signature whose sb rises, the FI-2 decoy; and a second function with no readable loop, the FI-3 precedence case) must read
MERGED. The old rev 2 rule is read on the same two listings and printed beside them (it reads `merged` as UNREAD)."""
import sys, os, re, subprocess, collections, concurrent.futures as cf

GA = r'#define RX_MF\d+_WL\([^)]*\) \{ const unsigned char.*?rx_mf\d+_c = \(size_t\)\(rx_mf\d+_p - rx_mf\d+_s\); '
BOUND = re.compile('(' + GA + r')(if \(!\(rx_mf\d+_c(?: \+ \d+)? < rx_mf\d+_n\)\) break; )')
FN = re.compile(r'^(_[A-Za-z_][\w.$]*):')
LAB = re.compile(r'^(L\w+):')
CB = re.compile(r'^\s+(b\.?(?:eq|ne|cs|hs|cc|lo|mi|pl|vs|vc|hi|ls|ge|lt|gt|le)|cbz|cbnz|tbz|tbnz)\s+(.*)$')
UB = re.compile(r'^\s+b\s+(L\w+)\s*$')
LOAD = re.compile(r'^\s+(ldrb|ldrh|ldr|ldp|ldrsb)\s')

# ---- rev 2's reading, unchanged -------------------------------------------------------------------------------------
def funcs(s):
    F, cur = collections.OrderedDict(), None
    for line in s.split('\n'):
        m = FN.match(line)
        if m: cur = m.group(1); F[cur] = []; continue
        if cur is not None: F[cur].append(line)
    return F
def norm(line):
    ops = line.strip().split(None, 1)
    if CB.match(line): return ops[0]
    if ops[0] in ('tst', 'ands'): return 't'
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
            if lab[tgt] <= i: start = kk + 1
            else:
                def back(x):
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

# ---- rev 3's row rule ------------------------------------------------------------------------------------------------
def verdict3(L):
    """L: {'subj','cut','mark'} -> funcs(). Returns (verdict, parts)."""
    merged = unread = False; parts = []
    for f, lines in L['mark'].items():
        cp = sum('WLCOPY' in l for l in lines)
        if not cp: continue
        ml = loops(lines)
        gs = {s for s, _, mk in ml if mk}
        ms = [x for x in ml if x[0] in gs]
        mi = [k for k, x in enumerate(ms) if x[2]]
        a = [sb for s, sb, _ in loops(L['subj'].get(f, [])) if s in gs]
        b = [sb for s, sb, _ in loops(L['cut'].get(f, [])) if s in gs]
        if not gs or len(a) != len(ms) or len(b) != len(ms) or len(mi) != cp:
            unread = True; parts.append('%s:%d:0:%d' % (f, cp, cp)); continue
        kept = sum(a[k] > b[k] for k in mi)
        if kept < cp: merged = True
        oth = ','.join('%d:%d/%d' % (k, a[k], b[k]) for k in range(len(ms)) if k not in mi)
        parts.append('%s:%d:%d' % (f, cp, kept) + (' other=' + oth if oth else ''))
    return ('MERGED' if merged else 'UNREAD' if unread else 'KEPT'), parts

def verdict2(L):
    """rev 2's rule (stoppath.py), kept only to show what the selftest's plants separate."""
    verdict = 'KEPT'
    for f, lines in L['mark'].items():
        cp = sum('WLCOPY' in l for l in lines)
        if not cp: continue
        gs = {s for s, _, mk in loops(lines) if mk}
        if not gs: verdict = 'UNREAD'; continue
        a = [sb for s, sb, _ in loops(L['subj'].get(f, [])) if s in gs]
        b = [sb for s, sb, _ in loops(L['cut'].get(f, [])) if s in gs]
        if len(a) != len(b) or len(a) < cp: verdict = 'UNREAD'; continue
        kept = min(cp, sum(x > y for x, y in zip(a, b)))
        if kept < cp and verdict == 'KEPT': verdict = 'MERGED'
    return verdict

# ---- the two planted listings (no compiler) --------------------------------------------------------------------------
def _loop(lab, tail, stop):
    # one byte loop: ldrb, a compare, a back-edge; the stop path is the fallthrough, closed by the next load
    return [lab + ':', '\tldrb\tw3, [x0], 1', '\tcmp\tw3, 48', '\tbne\t' + lab] + ['\t' + s for s in stop] + \
           ['\tldrb\tw4, [x0]', '\tb\t' + tail]
BND = ['cmp\tx1, x2', 'bls\tL90']           # the bound's compare and branch
MRK = ['WLCOPY']                            # the marker (an inline-asm line in a real listing)
def _fn(name, body): return [name + ':'] + body + ['L90:', '\tret']
def _plant(kind):
    if kind == 'kept':     # one copy; SUBJ keeps the bound on the stop path
        S = _fn('_f', _loop('L2', 'L90', BND)); C = _fn('_f', _loop('L2', 'L90', [])); M = _fn('_f', _loop('L2', 'L90', MRK))
    else:                  # merged: the marked copy (index 1) lost the bound; an unmarked WT-like loop (index 0) of the same
                           # signature gained a branch (FI-2's decoy); _g has a marker but no readable loop (FI-3's case)
        S = _fn('_f', _loop('L2', 'L3', BND) + _loop('L3', 'L90', []))
        C = _fn('_f', _loop('L2', 'L3', []) + _loop('L3', 'L90', []))
        M = _fn('_f', _loop('L2', 'L3', []) + _loop('L3', 'L90', MRK))
        g = ['\tmov\tx0, 1', '\tWLCOPY']
        S += _fn('_g', g); C += _fn('_g', g); M += _fn('_g', g)
    return {k: funcs('\n'.join(v) + '\n') for k, v in (('subj', S), ('cut', C), ('mark', M))}
def selftest():
    bad = 0
    for kind, want in (('kept', 'KEPT'), ('merged', 'MERGED')):
        L = _plant(kind); v, parts = verdict3(L); v2 = verdict2(L)
        ok = v == want; bad += not ok
        print('selftest %-6s want %-6s got %-6s %s  (rev 2 rule: %s)  %s' % (kind, want, v, 'ok' if ok else 'FAIL', v2,
              ' '.join(parts)))
    print('selftest: %d of 2 %s' % (2 - bad, 'PASS' if not bad else 'FAIL'))
    return 1 if bad else 0

# ---- the runs -----------------------------------------------------------------------------------------------------
def texts(t):
    m = BOUND.search(t)
    if m: return dict(subj=t, cut=t[:m.start(2)] + t[m.end(2):], mark=t[:m.start(2)] + '__asm__ volatile ("WLCOPY"); ' + t[m.end(2):])
    return None   # no bound in the text: not this listing's subject (rev 2's S6075 run, a reach count only, FI-1)
def compile_one(cc, opt, src, out, i):
    T = texts(open(os.path.join(src, i + '.c'), encoding='latin-1').read())
    if T is None: return i + ' NOBOUND'
    for k, v in T.items():
        d = os.path.join(out, i, k); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, i + '.c'), 'w', encoding='latin-1').write(v)
        r = subprocess.run([cc, opt, '-S', '-I', src, '-o', os.path.join(d, i + '.s'), os.path.join(d, i + '.c')], capture_output=True)
        if r.returncode: return i + ' CCFAIL ' + k
    return reread_one(out, i)
def reread_one(run, i):
    try: L = {k: funcs(open(os.path.join(run, i, k, i + '.s'), encoding='latin-1').read()) for k in ('subj', 'cut', 'mark')}
    except FileNotFoundError: return i + ' NOLISTING'
    v, parts = verdict3(L)
    return '%s %s %s' % (i, v, ' '.join(parts))
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--selftest']: sys.exit(selftest())
    if a[:1] == ['compile']:
        cc, opt, src, out = a[1:5]; ids = a[5:]; fn = lambda i: compile_one(cc, opt, src, out, i)
    elif a[:1] == ['reread']:
        run = a[1]; ids = a[2:]; fn = lambda i: reread_one(run, i)
    else: sys.exit(__doc__)
    with cf.ThreadPoolExecutor(4) as ex:
        for line in ex.map(fn, ids): print(line, flush=True)
