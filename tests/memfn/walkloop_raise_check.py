#!/usr/bin/env python3
"""tests/memfn/walkloop_raise_check.py -- R-12 (lane r67loop1, 2026-12-30; review r426 LOOP-1): the loop macro at
a RAISE site, at N = 0..|clo| and on, under guard pages, in every arm.

A RAISE site (a core offset clo < 0: a leading \\b) raises C to |clo| (or F + |clo|) before the loop macro's use, so
at N < |clo| C exceeds N there. The gcc arm's start must then be `S + (C < N ? C : N)`: `S + C` is a pointer past
one past the end (C11 6.5.6p8). No byte is read through it and no answer moves, so NO answer leg sees the defect;
this check's net is STRUCTURAL, and its answer leg proves the clamp changed nothing a caller sees.

Over the patterns of tests/memfn/walkloop_raise.gen.py (the frozen list's judged rows g0008, g0026, g0040), per
pattern:
  SHAPE    the default text against the deny's (`--memfn=no-walk-loop`) by wrap_shape_check.py's wl_shape (the
           undo to the deny, the gcc arm's literal with its start rebuilt from the USE's RAISE text); and, directly,
           RAISE stands before the use and the gcc arm's start is the clamped one. Either failing is a FAIL.
  ANSWERS  find-all on the two-sided guard-page driver (timing/r67_gdriver.c) at six modes over every subject of
           length 0..3 over a five-byte alphabet drawn from the set and its edges, plus the .gen.py's subjects, in
           five arms (the census's: gccD the deny under gcc, gccN, clangN, clangF `#if 1`, gccF `#if 0`): all equal
           gccD at every mode, gccD finding at least one match (the floor, K35).
Independent control: the clamp is read from the TEXT (the use's RAISE line), never from the kit's plan; the deny
arm is today's text.
UBSan (`-fsanitize=undefined`, pointer-overflow included) does NOT see the defect: it checks address wrap-around,
not a pointer past its object, and S is never NULL here. Measured by lane r67loop1 on the unclamped text: clean.
So it is not this check's net.

Usage: walkloop_raise_check.py --pcrec PCREC --out DIR [--gcc gcc-16] [--clang clang]
Last line `walkloop raise: PASS ...` or `walkloop raise: FAIL ...`; exit 0 iff PASS. Opt-in, never run by make.
"""
import argparse
import itertools
import os
import runpy
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'timing')]
import wrap_shape_check as WS      # noqa: E402  (wl_shape, WL_RAISED)
import r67_census as RC            # noqa: E402  (run_arm, sh, MODES, GNUC_IF)

CLAMP = b'rx_mf1_p = rx_mf1_s + (rx_mf1_c < rx_mf1_n ? rx_mf1_c : rx_mf1_n), '


def emit(pcrec, pat, d, extra):
    os.makedirs(d, exist_ok=True)
    r = subprocess.run([pcrec, '-p', 'rx', '--features', 'all', *extra, '-o', os.path.join(d, 'a.c'),
                        '--pattern', pat], capture_output=True, timeout=120)
    if r.returncode:
        return None
    return open(os.path.join(d, 'a.c'), 'rb').read()


def alphabet(subs):
    """five bytes: the subjects' own bytes, most frequent first, then word and non-word fillers"""
    seen = []
    for s in subs:
        for x in s:
            if x not in seen:
                seen.append(x)
    for x in b'a\x00\xff_A':
        if x not in seen:
            seen.append(x)
    return bytes(seen[:5])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--pcrec', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--gcc', default='gcc-16' if sys.platform == 'darwin' else 'gcc')
    ap.add_argument('--clang', default='/usr/bin/clang' if sys.platform == 'darwin' else 'clang')
    a = ap.parse_args()
    spec = runpy.run_path(os.path.join(HERE, 'walkloop_raise.gen.py'))
    fails, rows = [], 0
    for b in spec['BLOCKS']:
        pat = b['p']
        d = os.path.join(a.out, b['c'])
        new = emit(a.pcrec, pat, d + '/new', [])
        old = emit(a.pcrec, pat, d + '/old', ['--memfn=no-walk-loop'])
        if new is None or old is None:
            fails.append('%s: does not compile (default %s, deny %s)' % (b['c'], new is not None, old is not None))
            continue
        probs, calls, _ = WS.wl_shape(old, new)
        if calls != ['RX_MF1_WL']:
            probs.append('uses %s: not one loop macro site' % calls)
        if not WS.WL_RAISED.search(new):
            probs.append('no RAISE before the use: not a RAISE site')
        if CLAMP not in new:
            probs.append('the gcc arm\'s start is not the clamped one')
        fails += ['%s: SHAPE %s' % (b['c'], p) for p in probs]
        subs = [s[1] if isinstance(s, tuple) else s for s in b['s']]
        al = alphabet([s for s in subs if s])
        S = [bytes(t) for n in range(4) for t in itertools.product(al, repeat=n)] + subs
        w = os.path.join(d, 'run')
        os.makedirs(w, exist_ok=True)
        shutil.copy(os.path.join(HERE, 'timing', 'r67_gdriver.c'), os.path.join(w, 'gdriver.c'))
        shutil.copy(os.path.join(d, 'new', 'a.h'), os.path.join(w, 'a.h'))
        with open(os.path.join(w, 'subj.bin'), 'wb') as f:
            for s in S:
                f.write(struct.pack('<I', len(s)) + s)
        nt = new.decode('latin-1')
        if nt.count(RC.GNUC_IF) != 1:
            fails.append('%s: R-67\'s condition line %d times' % (b['c'], nt.count(RC.GNUC_IF)))
            continue
        for nm, txt in (('old', old.decode('latin-1')), ('new', nt), ('if1', nt.replace(RC.GNUC_IF, '#if 1\n')),
                        ('if0', nt.replace(RC.GNUC_IF, '#if 0\n'))):
            open(os.path.join(w, nm + '.c'), 'w', encoding='latin-1').write(txt)
        arms = {'gccD': RC.run_arm(w, [a.gcc], 'old.c', 'gD'), 'gccN': RC.run_arm(w, [a.gcc], 'new.c', 'gN'),
                'clangN': RC.run_arm(w, [a.clang], 'new.c', 'cN'), 'clangF': RC.run_arm(w, [a.clang], 'if1.c', 'cF'),
                'gccF': RC.run_arm(w, [a.gcc], 'if0.c', 'gF')}
        ref = arms['gccD']
        for k, v in arms.items():
            if v != ref:
                fails.append('%s: ANSWERS arm %s differs from gccD: %s vs %s' % (b['c'], k, v, ref))
        nm = int(ref.get('end', '0 x').split()[0]) if ref.get('end', '').split()[:1] != [] and \
            ref.get('end', '').split()[0].isdigit() else 0
        if nm < 1:
            fails.append('%s: FLOOR gccD found %s matches (end mode)' % (b['c'], ref.get('end')))
        rows += 1
        print('%s %s: subjects %d (lengths 0..3 over %r, and the spec\'s), matches %d, arms 5 x modes %d equal: %s'
              % (b['c'], pat, len(S), al, nm, len(RC.MODES), all(v == ref for v in arms.values())))
    for f in fails:
        print('FAIL: ' + f)
    ok = not fails and rows == len(spec['BLOCKS']) and rows >= 3
    print('walkloop raise: %s rows=%d failed=%d' % ('PASS' if ok else 'FAIL', rows, len(fails)))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
