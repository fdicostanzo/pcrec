HEAD='''# tests/assertions/never_reach.rxt -- K178 (lane k178fix, 2026-12-06): the
# never-match proof reads only the views a RUN can reach. Each block of the
# first section can never match, and its only accepting state sits behind a
# position view's step on a byte other than its guard's (an EOL/END view is
# entered only at its position: the `b` after `a$` is unreachable), so a
# proof that scanned every state of the machine read `no` here and the
# artifact carried a scan loop; since K178 they are `RX_DFA_SCAN "empty"`
# (tests/codegen/run_dfa_stamps.sh's `empty` witnesses name two of them).
# The second section is the NEGATIVE CONTROL: near-miss shapes that CAN match
# (a newline the view's guard admits, an optional byte after it), where a
# never-match claim would be a WRONG ANSWER (a static nomatch).
#
# Generated: python3 tests/lib/p2gen.py tests/assertions/never_reach.gen.py
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe). Every block carries `# pcre2-only` (python's `\\Z` is PCRE2's
# `\\z`, and `$` before a final newline differs too); tests/assertions/
# verify_pcre2.py re-verifies them.
'''
F = 'assertions'
FM = 'assertions,modifiers'
NEVER = ['a\\nb', 'ab', 'a\\n', 'a', 'xa\\nb', 'a\\nba\\n', 'ba']
NEVER_S = [s.encode().decode('unicode_escape') for s in NEVER] + [
    (1, 'xa\nb'), (2, 'a\nb'), (1, 'ba\n')]
BLOCKS = [
 dict(c='THE NEVER-MATCH WITNESSES (K178; default build, dfa engine).\n`$` then a byte: `$` admits only a final newline or the end.',
      p='a$b', f=F, po=1, s=NEVER_S),
 dict(c='The same on the anchored (attempt) route.',
      p='^a$b', f=F, po=1, s=NEVER_S),
 dict(c='`$` first: nothing follows the end.',
      p='$a', f=F, po=1, s=NEVER_S + ['\n', '\na']),
 dict(c='`\\z` is the very end.',
      p='\\Aa\\zb', f=F, po=1, s=NEVER_S),
 dict(c='`\\Z` admits a final newline, never a `b` after it.',
      p='a\\Zb', f=F, po=1, s=NEVER_S + ['a\nb\n']),
 dict(c='Multiline `$`: the byte after it must be a newline.',
      p='(?m)a$b', f=FM, po=1, s=NEVER_S + ['a\nb\n', 'a\n\nb']),
 dict(c='`$` then a newline then a byte: the newline is final, nothing follows.',
      p='a$\\nb', f=F, po=1, s=NEVER_S),
 dict(c='NEGATIVE CONTROLS: near misses that DO match (never proved empty).\nMultiline `$` before a newline the pattern consumes.',
      p='(?m)a$\\n?b', f=FM, po=1, s=['a\nb', 'ab', 'xa\nb', 'a\n', (1, 'xa\nb'), (2, 'a\nb'), 'ba\nb']),
 dict(c='`\\Z` then an optional final newline.',
      p='a\\Z\\n?', f=F, po=1, s=['a', 'a\n', 'ab', 'a\nb', (1, 'ba\n'), (1, 'ba')]),
 dict(c='`$` then the final newline.',
      p='a$\\n', f=F, po=1, s=['a\n', 'a', 'a\nb', 'ba\n', (1, 'ba\n')]),
 dict(c='`\\z` is the only accept, read in the END view (S4402 turns these red).',
      p='a\\z', f=F, po=1, s=['a', 'ba', 'a\n', 'ab', (1, 'ba')]),
 dict(c='The end assertion alone.',
      p='\\z', f=F, po=1, s=['', 'a', 'a\n']),
 dict(c='`$` then the end assertion again.',
      p='a$\\z|a\\Z', f=F, po=1, s=['a', 'a\n', 'ab', (1, 'ba')]),
]
