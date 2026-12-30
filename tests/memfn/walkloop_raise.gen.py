HEAD = '''# tests/memfn/walkloop_raise.rxt -- R-12 (lane r67loop1, 2026-12-30; review r426 LOOP-1): the window search's
# loop macro at a RAISE site. A leading \\b puts a core offset below the candidate (clo = -1), so the statement
# raises C to |clo| = 1 before the loop macro's use; at N < |clo| (N = 0) C exceeds N there, and the gcc arm's
# start must stay in [S, S + N] (`S + (C < N ? C : N)`; `S + C` would be a pointer past one past the end, C11
# 6.5.6p8, though no byte is read and no answer moves). The sets are the frozen list's judged rows g0008, g0026
# and g0040, their groups made non-capturing so this file's default flags reach the loop macro. The subjects run
# N = 0..|clo| and on, from start 0 and from a start past the raise.
# What a run here proves is the ANSWERS at those lengths; the formation itself is seen by the shape check
# (tests/memfn/wrap_shape_check.py --form walk-loop: the RAISE witness and the clamp clause), and the
# guard-page run of these sets in every arm is tests/memfn/walkloop_raise_check.py.
#
# Generated: python3 tests/lib/p2gen.py tests/memfn/walkloop_raise.gen.py > tests/memfn/walkloop_raise.rxt
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 (tests/lib/p2gen.py over p2probe). The first two blocks carry
# `# pcre2-only`: python's str `re` reads bytes 0xc5..0xff as word characters, PCRE2's default tables do not.
'''
SHORT = [b'', b'a', b'A', b'_']
BLOCKS = [
    dict(c='g0008', p='\\b[\\xc7-\\xff][A-Z]', f='assertions', po=1,
         s=SHORT + [b'\xc7', b'a\xc7', b'\xc7A', b'a\xc7A', b'\xffZ', b'_\xffZ', b'0\xc7\xc7A', b'ab\xc6A',
                    b'x\xc7A\xc7B', (1, b'a'), (1, b'a\xc7A'), (2, b'a\xc7A'), (1, b'\xc7A')]),
    dict(c='g0026', p='\\b(?:[\\xc5-\\xff]{3})\\b', f='assertions', po=1,
         s=SHORT + [b'\xc5', b'a\xc5', b'a\xc5\xc5', b'a\xc5\xc5\xc5', b'a\xc5\xc5\xc5b', b'\xc5\xc5\xc5b',
                    b'Z\xff\xfe\xc5_', b'a\xc5\xc5\xc5\xc5b', (1, b'a'), (1, b'a\xc5\xc5\xc5b')]),
    dict(c='g0040', p='\\b(?:[\\x10-\\x15]{3})\\b', f='assertions',
         s=SHORT + [b'\x10', b'a\x10', b'a\x10\x15', b'a\x10\x11\x15', b'a\x10\x11\x15b', b'\x10\x11\x15b',
                    b'9\x15\x15\x15_', b'a\x16\x10\x10\x10b', (1, b'a'), (1, b'a\x10\x11\x15b')]),
]
