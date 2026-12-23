"""Spec of small_counts.rxt (K207); `python3 tests/lib/p2gen.py THIS > small_counts.rxt`."""
HEAD = """# tests/size/small_counts.rxt -- K207: nested repeats of 2 to 7, whose
# default attempt has no counter loop, ship at a smaller unroll factor instead
# of being refused for their size (docs/spec/limits.md 8.4p1d). Which refusal
# each of them met, and the stamps, are tests/codegen/run_size_term.sh 3d's;
# these cells are the ANSWERS of the artifacts that now exist, captures
# included. libpcre2 compiles each pattern as written.
#
# Generated: python3 tests/lib/p2gen.py tests/size/small_counts.gen.py"""


def nest(body, q, d, op='(?:'):
    for _ in range(d):
        body = '%s%s)%s' % (op, body, q)
    return body


BLOCKS = [
    dict(c='code bytes, the default attempt complete and over the limit',
         p='(((?:(?:(?:a|bc)d|y){7}){6}+){5}){2}', f='all',
         s=['y' * 420, 'y' * 419, 'x' + 'y' * 421, 'ad' * 200 + 'bcd' * 220, 'y' * 300 + 'ay' * 60]),
    dict(c='code bytes, the default attempt stopped at three times the limit; possessive and open ends',
         p='(?:(((?:(?:(?>b|cb)|y){5}c){6}c){4,}c){3,3}c){4}q', f='all',
         s=[(((('y' * 5 + 'c') * 6 + 'c') * 4 + 'c') * 3 + 'c') * 4 + 'q',
            (((('y' * 5 + 'c') * 6 + 'c') * 4 + 'c') * 3 + 'c') * 4,
            ((((('b' * 4 + 'cb') + 'c') * 6 + 'c') * 5 + 'c') * 3 + 'c') * 4 + 'q']),
    dict(c='a lookahead in the innermost body',
         p='(?:((?:(?:a(?=b)|c){7}|y){5,5}+){3}?c){6}', f='all',
         s=[('y' * 15 + 'c') * 6, ('y' * 14 + 'c') * 6, (('c' * 7) * 15 + 'c') * 6]),
    dict(c='inside a negative lookahead',
         p='(?!(?:((?:(?:a*b|c){4,5}|y){5}|y){3}c){5}?)a', f='all',
         s=['a', 'b', 'aaab', 'ya']),
    dict(c='lazy, with an optional tail',
         p='((?:((?:[ab]c|ax?){1,7}c){4}c){4}x?){5}?q', f='all',
         s=[(('acc' * 4 + 'c') * 4) * 5 + 'q', (('acc' * 4 + 'c') * 4 + 'x') * 5 + 'q', (('acc' * 4 + 'c') * 4) * 4 + 'q']),
]
