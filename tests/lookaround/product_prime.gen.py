HEAD='''# tests/lookaround/product_prime.rxt -- [CHECKERS] U2e-2 (a) PRIME
# (docs/design/checkers.md, "U2e-2: the emitter", gate item 3a): the FIRST
# emitter commit's own file. Each block but the 7th is a lookbehind hosted as
# a checker PRODUCT whose forward machine starts in a state that depends on
# more than the byte before the start (the machine fact `primed`): the
# artifact walks the priming table over the bytes before the start and reads
# the start-index column at that row. Every block needs that site and no
# later one ((b), (c), (d)): each is a forward-only `end-minus-width`
# artifact under the levers, except the 7th, a lookahead whose REVERSE
# column is primed (answer-neutral there; the reverse plant's witness is
# (c)'s `(?=ab)|a`). The last two have more priming rows than priming
# classes, so a row-stride defect is visible (r171 CHECKS-1).
#
# Run two ways: by test-corpus like every file here (a default compile, the
# VM answers), and by tests/lookaround/run_product_emit.sh under
# `--harness=product --harness=product-emit --engine=dfa`, where the forced
# engine refuses rather than falls back if a lever is missing and the runner
# reads each artifact's priming table (its REACH).
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe; `mg` counts by the same probe, one search at a time).
'''
F='lookaround'
BLOCKS=[
 dict(c="THE DESIGN'S WITNESS (E-1, E-9): a one-byte seed answers nomatch on `abc` and\n`5 6` on `abcabc`; the window walk over the two bytes before the start is\nthe fix. Start positions inside and past the window.",
      p='(?<=ab)c', f=F,
      s=['abc', 'abcabc', 'xabc', 'aabc', 'ab', 'bc', 'abab', (1, 'abc'), (2, 'abc'), (3, 'abc'),
         (2, 'abcabc'), (3, 'abcabc'), (4, 'abcabc'), (1, 'xabc')],
      mg=['abcabc', 'xabcabcc', 'abab']),
 dict(c='A three-byte window, clamped at the subject start.',
      p='(?<=abc)x', f=F,
      s=['abcx', 'bcx', 'xabcx', 'abcabcx', (1, 'abcx'), (3, 'abcx'), (4, 'abcx')],
      mg=['abcxabcx']),
 dict(c='A class inside the lookbehind: the priming table keys on classes, not bytes.',
      p='(?<=a[bc])x', f=F,
      s=['abx', 'acx', 'adx', 'bcx', (2, 'acx'), (1, 'abxacx')],
      mg=['abxacxadx']),
 dict(c='Negative polarity: the pending obligation is what the window decides.',
      p='(?<!ab)c', f=F,
      s=['abc', 'bc', 'c', 'xbc', 'abcc', (2, 'abc'), (3, 'abcc')],
      mg=['abcbcc']),
 dict(c='The lookbehind at the END of the match.',
      p='x(?<=ax)', f=F,
      s=['ax', 'bx', 'x', 'axax', (1, 'ax'), (1, 'axax')],
      mg=['axbxax']),
 dict(c='Two lookbehinds, the second reaching back over the first.',
      p='(?<=a)b(?<=ab)', f=F,
      s=['ab', 'b', 'cb', 'abab', (1, 'ab'), (2, 'abab')],
      mg=['ababcb']),
 dict(c='A PRIMED REVERSE column (a lookahead is consumed-side in reverse; E-15):\nthe reverse start walks the window to the right of the match end. Answer-\nneutral here (the column over-approximates), so this block is REACH only.',
      p='x*(?=ab)[ab]+', f=F,
      s=['xxab', 'abab', 'xba', 'xab', 'ab', (1, 'xxab'), (2, 'xxaba')],
      mg=['xxabxab']),
 dict(c='MORE PRIMING ROWS THAN PRIMING CLASSES (r171 CHECKS-1): five priming rows\nover two priming classes, the start-index column read at row * the\nmachine\'s three classes; a column constant along a row cannot see a stride.',
      p='(?<=aaaa)x', f=F,
      s=['aaaax', 'aaax', 'xaaaax', 'aaaaax', (4, 'aaaax'), (3, 'aaaax'), (5, 'aaaaax'), (1, 'aaaaxaaaax')],
      mg=['aaaaxaaaax']),
 dict(c='The same, with two distinct bytes in the window.',
      p='(?<=aab)x', f=F,
      s=['aabx', 'abx', 'aaabx', 'babx', (3, 'aabx'), (2, 'aabx'), (4, 'aaabx'), (1, 'aabxaabx')],
      mg=['aabxaabxabx']),
]
