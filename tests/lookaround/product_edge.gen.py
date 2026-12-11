HEAD='''# tests/lookaround/product_edge.rxt -- [CHECKERS] U2e-2 (d) EDGE-EMIT
# (docs/design/checkers/checkers.md, "U2e-2: the emitter", item (d) and gate item 3a):
# the FOURTH emitter commit's own file. Every block is a lookbehind hosted as
# a checker PRODUCT on a REVERSE-PASS artifact (a fixed-width host takes
# `end-minus-width` and never reads the edge: green by construction, r167
# C1). Eight of the ten blocks are asked where the reverse walk TERMINATES at
# subject position 0 with a NEGATIVE lookbehind still pending: there the
# obligation resolves as if its checker died (the EDGE ACCEPT, checkers.md
# 3.4), and the termination arm records the state's edge cell
# (`<p>_reverse_is_accepting_at_edge`). The other TWO (`[ab]+(?<=ab)$` and
# `[ab]+(?<!ab)$`, the match-end blocks) need nothing of (d): they are 0 diff
# with the edge record deleted (r174 CHECKS-5), product-route controls whose
# obligation the match's own bytes read. The last THREE (r175 ANSWERS-1/-2)
# are dead branches whose unread reverse states carry an edge distance on a
# plain-kind machine: they compile and fold the edge table (the guard, the
# fold and the table read the views a run reads, `dist_accepts`' population).
# Without (d) the walk records only the plain accept at 0 and answers a later
# start or nomatch (`(?<!ab)c+` on `cc`: `1 2`, libpcre2 `0 2`).
#
# Blocks: the scalar tail from 0 (ADMIT at the edge) and from inside the
# window (the RESOLVE twin walks down to 0), the END/EOL views, a chain
# (`\\d{4}`), the by-class tail, and an EDGE distance above 255 (the edge
# table's element type widens: a `u8` cell answers a wrong start). Run two
# ways: by test-corpus like every file here (a default compile, the VM
# answers), and by tests/lookaround/run_product_emit.sh under
# `--harness=product --engine=dfa`, which reads each
# block's artifact for the edge table (REACH).
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe; `mg` counts by the same probe, one search at a time).
'''
F = 'lookaround'
def every(subj): return [(i, subj) for i in range(len(subj) + 1)]
X299 = 'x' * 299
BLOCKS = [
 dict(c='THE PREMISE WITNESS (r172 ruling 1): `cc` from 0 is `0 2` (without (d)\n`1 2`), `c` -> `0 1`, `bc` -> `1 2` (the pending negative obligation\ndies at the start). From 1 on `bcc`/`xcc` the RESOLVE twin walks to 0.',
      p='(?<!ab)c+', f=F,
      s=every('cc') + every('c') + every('bc') + every('bcc') + every('abcc') + [(1, 'xcc'), (2, 'xbcc')],
      mg=['cc', 'bcabcc', 'cbc']),
 dict(c='r172 ruling 1\'s witness (an EOL/END-viewed walk): `c` from 0 is `0 1`.',
      p='(?<!b\\n)c*$', f=F + ',assertions',
      s=every('c') + every('cc') + every('\nc') + every('b\nc') + every('b\n') + ['', '\n', 'cc\n', 'b\ncc\n']),
 dict(c='r172 ruling 1\'s witness on a CHAIN-bearing walk: `cc1111` from 0 is `0 6`.',
      p='(?<!ab)c+\\d{4}', f=F + ',classes',
      s=every('cc1111') + every('bcc1111') + [(0, 'abcc1111'), (1, 'xcc1111')]),
 dict(c='A NEGATIVE lookbehind at the END view (the SIMULATE-2 class): the\nswitch reads the view\'s twin and the edge reads the view\'s cell.',
      p='(?<!ab)c*\\z', f=F + ',assertions',
      s=every('c') + every('bc') + every('b') + every('ab') + ['', 'abc']),
 dict(c='THE BY-CLASS TAIL at position 0: the bound accept\'s scalar arm, then\nthe edge cell.',
      p='(?<![a-z]{2})\\b\\w+', f=F + ',assertions,classes',
      s=every('a1') + every('ab') + every('1b cd') + every('b c')),
 dict(c='THE BY-CLASS TAIL reached from INSIDE the window (r174 CHECKS-5): the\n`\\b` host above can never start at 1 (the checker alive there kills the\nstart), so its RESOLVE-to-edge leg is unreachable; `\\B` can: `ab` and `a1`\nfrom 1 are `1 2`, the twin walking down to the edge at 0.',
      p='(?<![a-z]{2})\\B\\w+', f=F + ',assertions,classes',
      s=every('ab') + every('a1') + every('xab')),
 dict(c='A lookbehind at the MATCH END on a reverse-pass host (6.3\'s `ab(?<=ab)$`\nis a fixed-width `end-minus-width` host): the obligation is read by the\nmatch\'s own bytes. NOT the second EDGE plant\'s witness (S4193 stays green\nhere); that plant reds on product_resolve.rxt\'s empty END-view matches,\n`(?<=ab)c*\\z` on `ab` from 2.',
      p='[ab]+(?<=ab)$', f=F + ',assertions',
      s=every('ab') + every('bab') + every('ba') + ['aab\n', 'abb']),
 dict(c='Its negative sibling: `ab` is nomatch, `ba` from 0 is `0 2`.',
      p='[ab]+(?<!ab)$', f=F + ',assertions',
      s=every('ab') + every('ba') + every('bb') + ['aab', 'abab\n']),
 dict(c='AN EDGE-ONLY DISTANCE: two bytes below any start kill the negative\nlookbehind, so its only nonzero-distance accept is the EDGE one (`xc` -> `1 2`);\n`dist_accepts` must count the edge (dfa.c `dr_reads`) or the machine takes\nthe plain value kind and the edge table refuses (plant S4194).',
      p='(?<![\\s\\S]{2})c+', f=F + ',classes',
      s=every('xc') + every('xcc') + every('c') + every('cc') + ['xxc', 'xxcc']),
 dict(c='AN EDGE DISTANCE ABOVE 255 (gate item 7\'s u8 EDGE plant, re-derived\nper r173 ANSWERS-1): x^299 c from 0 is `299 300`, the walk reading\n299 x with `(?<!x{300})` pending to position 0 (edge 299: a `u8` cell\nholds 1 + 299 = 300 as 44 and answers `43 300`).',
      p='(?<!x{300})c+', f=F,
      s=[(0, X299 + 'c'), (0, X299 + 'cc'), (0, 'x' + X299 + 'c'), (0, 'y' + X299 + 'c'), (5, X299 + 'c')]),
 dict(c='A DEAD BRANCH WITH AN EDGE DISTANCE (r175 ANSWERS-2, the rev-end admission):\n`\\Z\\w` can never match, so the reverse states its lookbehind reaches are read\nby no run, yet they carry an edge distance (cell 2) on a plain-kind machine.\nThe edge guard, fold and table read the population of `dist_accepts` (the\nviews a run reads): the block compiles (`rev-end`) and FOLDS its edge table;\nbefore the fix it refused with the edge table\'s internal error.',
      p='c$|\\Z\\w(?<=\\nb)$', f=F + ',assertions,classes',
      s=every('c') + every('abc') + every('c\n') + every('\nb') + every('a\nb\n') + ['', '\n']),
 dict(c='The same over-refusal before the admission (r175 ANSWERS-1, BASE too):\n`\\z\\w+` is dead, its reverse states unread.',
      p='c|\\z\\w+(?<=[^a]b)', f=F + ',assertions,classes',
      s=every('c') + every('abc') + every('bb') + every('xbc') + ['']),
]
# K178 (lane k178fix): the multiline kin `(?m)(?<=\\n[ab])$[ab]+?` moved to
# product_never.gen.py: the whole pattern is dead, and the never-match proof's
# run walk now calls it empty (no edge table left to fold).
