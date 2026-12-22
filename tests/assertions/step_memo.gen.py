HEAD='''# tests/assertions/step_memo.rxt -- K193 (lane subsetwide, 2026-12-22): two
# transitions of a DFA build that carry the SAME threads but different
# context must not share a state. The subset construction closes each distinct
# pre-set once (src/ir/dfa.c step_target); each block below reaches one
# pre-set over two bytes that differ only in what its memo key must hold: the
# consumed byte's context (`\\b`, `(?m)^`), what a lookbehind has read, what a
# lookahead still owes. The alternation of 40 words after it is what makes the
# construction keep the pre-set: a small machine keeps none, which is why no
# older `.rxt` row could see a key that left one out.
#
# Generated: python3 tests/lib/p2gen.py tests/assertions/step_memo.gen.py
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe).
'''
WORDS = '|'.join('k%s%s%02d' % (chr(97 + i % 7), chr(104 + i % 11), i) for i in range(40))
A, L = 'assertions', 'lookaround'
CTX = ['a-', '--', 'ax', '-x', 'a', '-', 'xa-', 'x--', '-ax', 'a-x', '-a-', 'kah00', '-kah00', (1, 'a-'), (1, 'ax'), (1, '-x')]
NL = ['\nx', 'ax', 'x', 'a\nx', '\n\nx', 'aax', 'kah00', (1, '\nx'), (1, 'ax')]
LB = ['abx', 'cbx', 'aabx', 'acbx', 'cabx', 'bx', 'abab', 'ababx', 'cbabx', 'kah00', (1, 'abx'), (1, 'cabx')]
LA = ['xab', 'xac', 'xcb', 'yab', 'yac', 'ycb', 'xyab', 'yxab', 'xa', 'ya', 'kah00', (1, 'xyac')]
BLOCKS = [
 dict(c='The word-boundary atom: `a` and `-` reach the same threads.',
      p='[a\\-]\\b[x\\-]|' + WORDS, f=A, s=CTX),
 dict(c='Its complement.', p='[a\\-]\\B[x\\-]|' + WORDS, f=A, s=CTX),
 dict(c='The newline atom: `a` and a newline reach the same threads.',
      p='[a\\n](?m:^)x|' + WORDS, f='assertions,modifiers', po=1, s=NL),
 dict(c='The `$` view of a wide machine (a build that closes no `$` view on a\nmachine that has one reads `$` as never true before a final newline).',
      p='(?:a|' + WORDS + ')$', f=A, po=1, s=['a', 'a\n', 'ab', 'kah00', 'kah00\n', 'kah00\n\n', 'xa\n', (1, 'xa')]),
 dict(c='What a lookbehind has read: `a` and `c` reach the same threads.',
      p='[ac]b(?<=ab)x|' + WORDS, f=L, s=LB),
 dict(c='The negative form, two bytes back.',
      p='[ac]b(?<!ab)x|' + WORDS, f=L, s=LB),
 dict(c='What a lookahead still owes: `x` owes one, `y` does not.',
      p='(?:x(?=ab)|y)a[bc]|' + WORDS, f=L, s=LA),
 dict(c='The negative form.',
      p='(?:x(?!ab)|y)a[bc]|' + WORDS, f=L, s=LA),
]
