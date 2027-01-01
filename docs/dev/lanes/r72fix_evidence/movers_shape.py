"""r72fix movers_shape.py BASE NEW: emit_sweep's c-default movers (NEW default against main b7e963b89, esA) held to
their declared shape, compile only: for each of the 6 mover patterns under 5 flag sets, BASE's and NEW's default texts
(prefix rx, the abi number normalised) are equal, or differ by exactly the walk macro's five lines inserted and the
walk's loop line replaced by the macro's one use, both spelled here (review r454 F1). Any other difference is a FAIL."""
import re, subprocess, sys, difflib
BASE, NEW = sys.argv[1:3]
PATS = [r'[0-9]*aa[bc]', r'(?i)sel(?:ab)*ect', r'(?:^|,)[a-c]+\d', r'(\p{Lowercase}+)\p{Uppercase}', r'\p{L}+[.?!]',
        r'(?:^|b)[a-c]+\d']
FLAGS = [[], ['-e', 'utf8'], ['-i'], ['--no-captures'], ['-i', '--no-captures']]
ABI = [(re.compile(r'\(abi \d+\)'), '(abi N)'), (re.compile(r'(PCREC_\w+_ABI_H \+ 0\) != )\d+'), r'\1N'),
       (re.compile(r'^(#define PCREC_\w+_ABI_H )\d+$', re.M), r'\1N'), (re.compile(r'^(    \.abi = )\d+,$', re.M), r'\1N,')]
C = 'landmark_position < subject_length && !rx_landmark_bytes[subject[landmark_position]]'
PC = 'LO < N && !T[S[LO]]'
def text(b, p, f):
    t = subprocess.run([b, '--features', 'all', '-p', 'rx', *f, '-o', '-', '--pattern', p], capture_output=True).stdout.decode('latin-1')
    for r, s in ABI: t = r.sub(s, t)
    return t.splitlines()
moved = same = bad = 0
for p in PATS:
    for f in FLAGS:
        o, n = text(BASE, p, f), text(NEW, p, f)
        if o == n: same += 1; continue
        m = re.search(r'RX_MF\d+_PFWALK', '\n'.join(n))
        if not m: bad += 1; print('FAIL', p, f, 'moves with no walk macro'); continue
        M = m.group(0)
        blk = ['#if defined(__GNUC__) && !defined(__clang__)',
               '#define %s(S, N, LO, T) if (__builtin_expect(%s, 1)) do LO++; while (%s);' % (M, PC, PC),
               '#else', '#define %s(S, N, LO, T) while (%s) LO++;' % (M, PC), '#endif']
        use, loop = '        %s(subject, subject_length, landmark_position, rx_landmark_bytes)' % M, '        while (%s) landmark_position++;' % C
        ops = [(t, o[i1:i2], n[j1:j2]) for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, o, n, autojunk=False).get_opcodes() if t != 'equal']
        if sorted(map(repr, ops)) == sorted(map(repr, [('insert', [], blk), ('replace', [loop], [use])])):
            moved += 1
        else:
            bad += 1; print('FAIL', p, f, 'diff is not the macro and its use:', ops[:3])
print('movers_shape: texts %d equal %d moved-by-the-macro-only %d other %d' % (same + moved + bad, same, moved, bad))
sys.exit(1 if bad else 0)
