"""r71c variants: the walk-line forms the census compiles, each ONE substitution at the rotated walk line of a row's tn.c
(the night's N text). `exp1` IS r70why tcheck.py's VARIANTS['exp1'] (imported, not retyped).

  python3 -I variants.py VAR IN.c OUT.c        VAR in: B N exp1 exp2 exp3

  B     `while (C) lo++;`                         the deny's line (tcheck `plain`: the night's ta.c differs from it only
                                                  in the prefix and the `.name` string; the census compiles the night's
                                                  ta.c for B where it has it)
  N     the night's tn.c unchanged                `if (C) do lo++; while (C);`
  exp1  `if (__builtin_expect(C, 1)) do lo++; while (C);`            the guard hinted taken (r70why)
  exp2  exp1, and the loop's BOUND term hinted true:
        `if (__builtin_expect(C, 1)) do lo++; while (__builtin_expect(A, 1) && T);`   C = `A && T`
        (M131b132db4's exp1 stops by a taken jne because gcc lays the END-of-subject exit inline and the landmark
        exit out of line; hinting the bound true marks the end exit unlikely, so the landmark exit is the likely one)
  exp3  exp1, and the whole loop condition hinted true: `if (__builtin_expect(C, 1)) do lo++; while (__builtin_expect(C, 1));`
"""
import os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'r70why_evidence'))
import tcheck  # noqa: E402

ROT = tcheck.ROT
SPLIT = re.compile(r'^(landmark_position < subject_length) && (!\w+_landmark_bytes\[subject\[landmark_position\]\])$')


def _exp2(m):
    s = SPLIT.match(m[2])
    assert s, m[2]
    return '%sif (__builtin_expect(%s, 1)) do %s++; while (__builtin_expect(%s, 1) && %s);' % (m[1], m[2], m[3], s[1], s[2])


VARIANTS = {
    'B': tcheck.VARIANTS['plain'],
    'N': lambda s: s,
    'exp1': tcheck.VARIANTS['exp1'],
    'exp2': tcheck._sub(_exp2),
    'exp3': tcheck._sub(lambda m: '%sif (__builtin_expect(%s, 1)) do %s++; while (__builtin_expect(%s, 1));' % (m[1], m[2], m[3], m[2])),
}

if __name__ == '__main__':
    var, i, o = sys.argv[1:4]
    s = open(i, encoding='latin-1').read()
    t = VARIANTS[var](s)
    assert var == 'N' or t != s, var
    open(o, 'w', encoding='latin-1').write(t)
