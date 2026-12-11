HEAD = '''# tests/lookaround/product_walk.rxt -- [CHECKERS] U3 step 3d-A THE ONE
# PRIMING WALK (docs/design/checkers/checkers.md, step 3d, unit 3d-A): the witnesses
# of the walk's three shapes, each a product whose machine is PRIMED, so
# every start past 0 calls the side's one walk `<prefix>_prime_<side>`:
#   SYNC  the latest synchronizing byte in the window fixes the row and the
#         walk goes on from just after it (forward) or just before it
#         (reverse, walked right to left);
#   FOLD  a one-class table whose row after k bytes is k: the row is
#         `min(k, before)`, no table read;
#   WALK  neither: the plain window walk.
# The shape is `prime=` on PCREC_DFA_BUILD_TRACE's priming line; the
# sabotage rows S4031, S4091, S4092 and S4463-S4466 assert it on their
# witness here (REACH) and go red on these answers.
#
# Run two ways: by test-corpus like every file here (a default compile, the
# VM answers), and by tests/lookaround/run_product_emit.sh under
# `--harness=product --engine=dfa`, which reads each artifact's walk call.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe; `mg` counts by the same probe, one search at a time).
'''
F = 'lookaround'
FM = 'lookaround,modifiers'
BLOCKS = [
 dict(c='SYNC (S4463): the class of `a` is synchronizing to a row that is not row 0;\na walk restarted from row 0 after it loses the look-behind on `xxabc`.',
      p='(?<=ab)c', f=F,
      s=['xxabc', 'abc', 'xabxabc', 'xxabxc', (2, 'xxabc'), (3, 'xxabc'), (4, 'xxabc')],
      mg=['xxabcabc']),
 dict(c='FOLD (S4464, S4465): one priming class, the row is the bytes read, capped\nat the window; `abcx` reads row 3, `abx` row 2.',
      p='(?<=(?s).{3})x', f=FM,
      s=['abcx', 'abx', 'x', 'abcdx', 'xxxx', (1, 'abcx'), (3, 'abcx'), (2, 'abcdx')],
      mg=['abcxdefxx']),
 dict(c='FOLD in REVERSE: the row is the bytes to the right of the match end.',
      p='a+(?=(?s).{4})', f=FM,
      s=['aaaaaa', 'aab', 'aaaa', 'aaaaa', 'baaaaaa'],
      mg=['aaaaaaaaa']),
 dict(c='A TRUNCATED WINDOW (S4466): `before` is 3, the start at 2 has two bytes\nbefore it, and their row is not row 0.',
      p='(?<=ab|xyz)c', f=F,
      s=['abc', 'xyzc', 'yzc', 'zabc', 'xyabc', (2, 'abc'), (3, 'xyzc'), (1, 'abc')],
      mg=['abcxyzcc']),
 dict(c='SYNC in REVERSE (S4092): the window `baz` right of the end holds `z`\n(synchronizing); `a` and `b` are walked right to left from just before it.',
      p='a+(?=baz)', f=F,
      s=['aabaz', 'abaz', 'aabax', 'baz', 'aaabazbaz', 'aazab'],
      mg=['aabazabaz']),
 dict(c='WALK: no class of the priming table is synchronizing (`a` then any two).',
      p='(?<=a(?s).{2})x', f=FM,
      s=['abbx', 'abx', 'aaax', 'babx', 'aabbx', (3, 'abbx'), (2, 'abbx')],
      mg=['abbxaxyx']),
 dict(c='WALK in REVERSE.',
      p='x+(?=(?s).a)', f=FM,
      s=['xxba', 'xxab', 'xa', 'xxxba'],
      mg=['xxbaxxba']),
 dict(c='SYNC with two synchronizing classes and a class that is not.',
      p='(?<=[0-9]{2}|[a-z]x)!', f=F,
      s=['12!', 'a1!', 'ax!', 'zzx!', '9!', 'x!'],
      mg=['12!ax!b!']),
]
