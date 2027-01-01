#!/usr/bin/env python3
"""jumps69.py: THE x86 JUMP LISTING of walk_bound.md rev 3 §4.4 (lane r69job). A LISTING, not a gate (F3): it has no red
condition, prints per row and per function, and its exit code says only whether it could read its input (0), never what it read.
COMPILE ONLY: it compiles nothing itself and reads no time; it reads the listings stoppath.py already wrote.

    jumps69.py --selftest
    jumps69.py read RUNDIR IDS...     (RUNDIR = a `stoppath.py compile` run dir: RUNDIR/ID/{subj,mark}/ID.s)

§4.4: "per covered row of the draw and of covchoice's C67 losers, per function holding WL copies, the byte loops found by
§4.3's reading and, inside each (from its head label to its back-edge, by address), every forward `j<cc>` whose target lies
inside the same range, with the instruction and target."
- Functions holding WL copies: the functions of MARK's listing that hold the `WLCOPY` marker (stoppath.py's copies(F)).
- The byte loops: stoppath.py's reading, imported from stoppath.py beside this file (ISA, funcs), not restated: a byte load
  and, within 8 instructions, a conditional branch that jumps back (the back-edge is that branch, the head its target label),
  or that jumps forward while a branch within 11 instructions jumps back (the back-edge is that closing branch, the head its
  target). The same loop found from two of its loads is listed once (by head and back-edge).
- Read in SUBJ's listing (N's artifact as emitted), listing order standing for address order (gcc -S writes them in order).
- arm64 listings are read by the same tables (stoppath.py's ISA) for the Mac's DIRECTIONAL run; the verdict is x86's.
Prints `ID FUNC loop K head LABEL back 'INSN' fwd N [| 'JCC' -> TARGET ..]` per loop, `ID NOLISTING` / `ID NOMARK`, and
last `jumps69: COMPLETE rows N read R functions F loops L with-forward W forward-jumps J`.
--selftest: two PLANTED listings per instruction syntax, literals here, no compiler: `fwd` (one loop holding a forward j<cc>
to a label inside it, and one forward j<cc> that leaves it) must list exactly 1 forward jump; `none` (the same loop without
the inner branch) must list 0. 4 of 4 is a PASS."""
import os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stoppath as SP  # noqa: E402  (stoppath.py, r69build_evidence, copied beside this file by the job)


def ins_of(lines):
    return [(i, l) for i, l in enumerate(lines) if l.startswith('\t') and not l.startswith('\t.') and not l.startswith('\t;')
            and not l.startswith('\t#')]


def byte_loops(lines, T):
    """[(head_line, back_line)]: stoppath.py's loop detection, returning the range instead of the signature"""
    ins = ins_of(lines)
    lab = {}
    for i, l in enumerate(lines):
        m = T['lab'].match(l)
        if m:
            lab[m.group(1)] = i
    tgt_of = lambda x: (T['ub'].match(x).group(1) if T['ub'].match(x) else T['target'](T['cb'].match(x)) if T['cb'].match(x) else None)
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
                res.append((lab[tgt], j))
            else:
                for q, x in ins[kk + 1:kk + 12]:
                    if T['ret'].match(x):
                        break
                    t2 = tgt_of(x)
                    if t2 is not None and lab.get(t2, 10 ** 9) <= i:
                        res.append((lab[t2], q)); break
                    if T['ub'].match(x):
                        break
            break
    out = []
    for r in res:
        if r not in out:
            out.append(r)
    return out, lab


def forward_in(lines, T, head, back, lab):
    """every conditional branch in (head, back] whose target label lies after it and no later than back"""
    f = []
    for i, l in ins_of(lines):
        if not head < i <= back:
            continue
        m = T['cb'].match(l)
        if not m:
            continue
        t = T['target'](m)
        if t in lab and i < lab[t] <= back:
            f.append((l.strip().replace('\t', ' '), t))
    return f


def read_row(run, i):
    try:
        subj = open(os.path.join(run, i, 'subj', i + '.s'), encoding='latin-1').read()
        mark = open(os.path.join(run, i, 'mark', i + '.s'), encoding='latin-1').read()
    except FileNotFoundError:
        return [i + ' NOLISTING'], None
    T = SP.ISA[SP.isa_of(subj)]
    M, S = SP.funcs(mark, T), SP.funcs(subj, T)
    held = [f for f, ls in M.items() if any('WLCOPY' in x for x in ls)]
    if not held:
        return [i + ' NOMARK'], None
    out, st = [], dict(functions=0, loops=0, withfwd=0, fwd=0)
    for f in held:
        st['functions'] += 1
        lines = S.get(f, [])
        L, lab = byte_loops(lines, T)
        if not L:
            out.append('%s %s noloop' % (i, f))
        for k, (h, b) in enumerate(L):
            fw = forward_in(lines, T, h, b, lab)
            st['loops'] += 1; st['withfwd'] += bool(fw); st['fwd'] += len(fw)
            hl = T['lab'].match(lines[h]).group(1)
            out.append("%s %s loop %d head %s back '%s' fwd %d%s" % (i, f, k, hl, lines[b].strip().replace('\t', ' '), len(fw),
                                                                     ''.join(" | '%s' -> %s" % x for x in fw)))
    return out, st


# ---- the planted listings (no compiler) ---------------------------------------------------------------------------------
def _plant(isa, inner):
    if isa == 'x86':
        L = lambda n: '.L' + n
        body = ['f:', L('2') + ':', '\tmovzbl\t(%rdi,%rax), %ecx', '\taddq\t$1, %rax', '\tcmpb\t$48, %cl',
                '\tje\t' + L('9'),                                  # forward, OUT of the loop: never listed
                *(['\tcmpb\t$49, %cl', '\tje\t' + L('5')] if inner else []),   # forward, INSIDE the loop: listed
                '\tcmpb\t$50, %cl', L('5') + ':', '\tcmpq\t%rsi, %rax', '\tjb\t' + L('2'),
                L('9') + ':', '\tret']
    else:
        L = lambda n: 'L' + n
        body = ['_f:', L('2') + ':', '\tldrb\tw3, [x0], 1', '\tcmp\tw3, 48', '\tb.eq\t' + L('9'),
                *(['\tcmp\tw3, 49', '\tb.eq\t' + L('5')] if inner else []),
                '\tcmp\tw3, 50', L('5') + ':', '\tcmp\tx1, x2', '\tb.lo\t' + L('2'),
                L('9') + ':', '\tret']
    subj = '\n'.join(body) + '\n'
    mark = subj.replace('\tret', '\tWLCOPY\n\tret', 1)
    return subj, mark


def selftest(tmp):
    n = bad = 0
    for isa in ('arm64', 'x86'):
        for kind, inner, want in (('fwd', True, 1), ('none', False, 0)):
            d = os.path.join(tmp, isa + kind)
            s, m = _plant(isa, inner)
            for k, t in (('subj', s), ('mark', m)):
                os.makedirs(os.path.join(d, 'p', k), exist_ok=True)
                open(os.path.join(d, 'p', k, 'p.s'), 'w').write(t)
            lines, st = read_row(d, 'p')
            got = st['fwd'] if st else -1
            ok = got == want and SP.isa_of(s) == isa and st['loops'] == 1
            n += 1; bad += not ok
            print('selftest %-5s %-4s want fwd %d got %d loops %s %s | %s' % (isa, kind, want, got, st and st['loops'],
                  'ok' if ok else 'FAIL', ' / '.join(lines)))
    print('selftest: %d of %d %s' % (n - bad, n, 'PASS' if not bad else 'FAIL'))
    return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--selftest']:
        import tempfile
        with tempfile.TemporaryDirectory(prefix='jumps69.') as t:
            sys.exit(selftest(t))
    if a[:1] != ['read'] or len(a) < 2:
        sys.exit(__doc__)
    run, ids = a[1], a[2:]
    tot = dict(rows=0, read=0, functions=0, loops=0, withfwd=0, fwd=0)
    for i in ids:
        lines, st = read_row(run, i)
        print('\n'.join(lines), flush=True)
        tot['rows'] += 1
        if st:
            tot['read'] += 1
            for k in st:
                tot[k] += st[k]
    print('jumps69: COMPLETE rows %(rows)d read %(read)d functions %(functions)d loops %(loops)d with-forward %(withfwd)d '
          'forward-jumps %(fwd)d' % tot)
