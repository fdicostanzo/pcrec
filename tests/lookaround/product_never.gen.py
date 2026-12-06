HEAD='''# tests/lookaround/product_never.rxt -- K178 (lane k178fix, 2026-12-06): a
# lookbehind PRODUCT that can never match, whose only accept is reached from
# an INFEASIBLE start-index cell. The builder fills the column's whole cross
# product (priming row x context atom); a cell pairing the row "the last
# byte was b" with the atom "the last byte is not b" is selected by no scan,
# and its seed is the one state from which the accept is reachable. A proof
# that read every state (or every cell) said `no`; since K178 the walk
# starts only in the cells a priming run can select, and each artifact here
# is `RX_DFA_SCAN "empty"` (tests/lookaround/run_product_emit.sh's FILES row
# reads it). Satisfiable near misses (`(?<=ab)(?<!a)c`) are the negative
# control in tests/core/product_check.c's never-match line.
#
# Run two ways: by test-corpus like every file here (a default compile, the
# VM answers), and by run_product_emit.sh under `--harness=product
# --engine=dfa`.
#
# Generated: python3 tests/lib/p2gen.py tests/lookaround/product_never.gen.py
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe).
'''
F = 'lookaround'
def every(subj): return [(i, subj) for i in range(len(subj) + 1)]
S = ['abc', 'xabc', 'abcabc', 'bc', 'c', 'ac', 'abbc', (1, 'abc'), (2, 'abc'), (3, 'abcc'), (2, 'xabc')]
BLOCKS = [
 dict(c="THE TRIAGE'S WITNESS: after `ab` the last byte is `b`, so `(?<!b)` fails.",
      p='(?<=ab)(?<!b)c', f=F, s=S),
 dict(c='A three-byte window.',
      p='(?<=abc)(?<!c)d', f=F, s=['abcd', 'xabcd', 'abd', 'cd', (3, 'abcd'), (1, 'abcd')]),
 dict(c='A class in the window: the priming table keys on classes.',
      p='(?<=a[bc])(?<![bc])x', f=F, s=['abx', 'acx', 'ax', 'x', (2, 'acx'), (1, 'abx')]),
 dict(c='A repeated byte.',
      p='(?<=aa)(?<!a)x', f=F, s=['aax', 'ax', 'x', 'baax', (2, 'aax'), (3, 'baax')]),
 dict(c='Three lookbehinds, the third contradicting the second.',
      p='(?<=b)(?<!ab)(?<=ab)c', f=F, s=S),
 dict(c='MOVED FROM product_edge.rxt (it was an edge-FOLD witness, a dead branch whose\nedge distances sat on unread states): the whole pattern is dead (`$` then\n`[ab]`), an EOL-class instance on a product; now `empty`, no edge table.',
      p='(?m)(?<=\\n[ab])$[ab]+?', f=F + ',assertions,modifiers',
      s=every('\na') + every('\nab\n') + every('a\nb') + ['', '\n']),
]
