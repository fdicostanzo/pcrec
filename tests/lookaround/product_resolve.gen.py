HEAD='''# tests/lookaround/product_resolve.rxt -- [CHECKERS] U2e-2 (b) RESOLVE
# (docs/design/checkers.md, "U2e-2: the emitter", item (b) and gate item 3a):
# the THIRD emitter commit's own file. Every block is a lookbehind hosted as a
# checker PRODUCT and asked from a start INSIDE its window
# (`start - search_from < before`): the reverse walk reaches `search_from`
# with the lookbehind still pending, takes the phase switch (the state's
# RESOLVE twin), and walks on down until the twin dies (its bounded checker
# dies at most one byte below `search_from - before`; there is no resolve
# floor since lane u2e2b5) or the walk reaches position 0. Without (b) the
# walk stops at `search_from` and answers nomatch or a later start.
#
# Every cell here needs (b) and no LATER site ((d) EDGE): positive
# lookbehinds never accept at the subject's edge, and the negative one is
# asked only from starts above its window (its twin dies before position 0),
# so it carries no `mg` (find-all starts at 0). Blocks cover the
# scalar tail, a viewed walk (the switch reads the position view's state),
# the by-class tail, and the counted runs whose scan edges the twin conjunct
# and the twin-as-view-target rule shape (src/opt/scanedge.c). Run two ways:
# by test-corpus like every file here (a default compile, the VM answers),
# and by tests/lookaround/run_product_emit.sh under `--harness=product
# --harness=product-emit --engine=dfa`, which reads each block's artifact for
# the twin table (REACH).
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe; `mg` counts by the same probe, one search at a time).
'''
F = 'lookaround'
def every(subj): return [(i, subj) for i in range(len(subj) + 1)]
BLOCKS = [
 dict(c='THE PREMISE WITNESS: `abc` from 2 is `2 3` (the walk stops at 2 with\n`(?<=ab)` pending; before (b) it answered nomatch).',
      p='(?<=ab)c+', f=F,
      s=[(2, 'abc'), (2, 'abcc'), (3, 'abcc'), (3, 'xabc'), (1, 'abc'), 'abc'],
      mg=['abcabc', 'abcxabcc']),
 dict(c='r172 ruling 1\'s witness: `bbbbbbb` from 3 is `3 7` ((c) answered `6 7`).\nThe twin heads a counted run: the twin-as-view-target rule trims it.',
      p='(?<=b{3})b+', f=F,
      s=every('bbbbbbb') + every('bbbb') + [(2, 'abbbb')],
      mg=['bbbbbbb', 'bbbabbbb']),
 dict(c='r172 ruling 1\'s witness: `aaaaa` from 2 is `2 5` ((c) answered `4 5`).',
      p='(?<=[a-z]{2})[a-z]+', f=F,
      s=every('aaaaa') + [(2, 'ab1aa'), (3, '1abcd')],
      mg=['aaaaa', 'ab1abc']),
 dict(c='A lookbehind whose body is a counted run (r172 population g27).',
      p='(?<=ab{3})b*', f=F,
      s=every('abbbbb') + every('abbb')),
 dict(c='THE CHAIN TWIN CONJUNCT\'s witness (r167 CHECKS-9): each counted member\nhas its own twin, so no reverse chain spans them; from 2, 3, 4 a chain\nstopped at the floor answered nomatch.',
      p='(?<=a\\d{5})c+', f=F + ',classes',
      s=every('a12345c') + every('a12345cc'),
      mg=['a12345ca12345cc']),
 dict(c='A CHAIN-BEARING resolves machine (E-16): its reverse chain survives the\nconjunct (every member\'s twin is STOP) and runs below the switch.',
      p='(?<=ab)\\d{4,8}c', f=F + ',classes',
      s=every('ab1111c') + every('ab11111111c')),
 dict(c='A NEGATIVE lookbehind with a chain, asked from above its window only\n(position 0 is (d)\'s EDGE).',
      p='(?<!ab)c+\\d{4}', f=F + ',classes',
      s=[(3, 'abcc1111'), (3, 'xxcc1111'), (4, 'xxccc1111'), (3, 'xabc1111'), (4, 'xabcc1111')]),
 dict(c='A VIEWED walk (the END view): the switch takes the twin of the position\nview\'s state and writes both variables. `xab`/`aab`/`abab` from 3/3/4 are\nthe floor>0 cells where S4131 (the switch from the base state) goes red;\n`ab` from 2 is an END-view accept at floor 0 that (b) already answers.',
      p='(?<=ab)c*\\z', f=F + ',assertions',
      s=[(2, 'abcc'), (2, 'ab'), (3, 'abcc'), (2, 'abcx'), (1, 'abc'), (3, 'xab'), (3, 'aab'), (4, 'abab')]),
 dict(c='THE BY-CLASS TAIL: the reverse accept reads the class of the byte\nbelow (`\\b`), so the switch sits in the tail\'s bound arm, the bound\naccept is written to read the floor\'s left byte, and the twin steps at once.\nThe floor is `search_from` or 0 since (d) deleted the RESOLVE floor\n(checkers.md (d) AS BUILT): at `search_from` the read is S74\'s, at 0 it is\nthe edge arm, witnessed by product_edge.rxt\'s `\\B` block (r173 CHECKS-3\nclosed with the floor). Negative:\nasked from above its window only.',
      p='(?<![a-z]{2})\\b\\w+', f=F + ',assertions,classes',
      s=[(3, 'ab1cd'), (3, 'ab cd'), (3, '1b cd'), (4, 'ab1 cd'), (3, 'abcd'), (4, '12abc'), (3, 'a1bcd')]),
]
