HEAD='''# tests/assertions/dead_edge.rxt -- K224 (lane revend, 2026-12-23): a counted
# run of the scan loop whose fall-through is DEAD (`[^a]aa?$` walked back from
# the end: after two `a` only a non-`a` goes on). The subjects FILL the run and
# pass it; before the fix the walk then stepped from the dead state, an
# out-of-bounds table read (a crash, or a wrong answer by luck's draw). Each
# hand block names the walk that holds the run; the sampled blocks after them
# are patterns tests/fuzz/edge_sweep.py found stepping from the dead state on
# the compiler before the fix.
#
# Generated: python3 tests/lib/p2gen.py tests/assertions/dead_edge.gen.py
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe).
'''
A, L = 'assertions', 'assertions,lookaround'
RUN = ['aaaa', 'aaa', 'baaaa', 'baa', 'ba', 'baa\n', 'aaaa\n', 'aaaaaaaa', 'aabaaa', 'baaabaa', (1, 'aaaa'), (2, 'baaaa'), (1, 'baa')]
DIG = ['1111', '111', 'a1111', 'a11', 'a11\n', '1111\n', 'a', 'a1a111', (1, '1111'), (2, 'a1111')]
SP = ['   a', '    a', '  a', ' a a', 'a   a', 'a  a b', '   ', (1, '   a'), (1, 'a   a')]
AT = ['x@aaaa', 'x@aaab', 'x@aab', 'x@aaaab', 'x@aaaa x@ab', 'xx@aaa', (1, 'xx@aaaa'), (1, 'xx@ab')]
E8 = ['éééé', 'aéééé', 'aéé', 'aé\n', 'éé', 'aéa€ééé', (2, 'éééé')]
BLOCKS = [
 dict(c='REVERSE FROM THE END, one seed (the reported patterns).', p='[^a]aa?$', s=RUN),
 dict(c='', p='\\D\\d{0,2}$', f='classes', s=DIG),
 dict(c='', p='[^a]a{1,3}$', s=RUN),
 dict(c='`\\z` and `\\Z`.', p='[^a]a{0,2}\\z', f=A, s=RUN),
 dict(c='', p='[^a]a{1,3}\\Z', f=A, po=1, s=RUN),
 dict(c='THE REVERSE PASS after a forward scan: `$` before every newline.',
      p='(?m)[^a]a{1,2}$', f='assertions,modifiers', s=RUN + ['aaaa\nbaa', 'baaa\nbaa\naaa'], mg=['aaaa\nbaa', 'ba\nba']),
 dict(c='FORWARD and reverse on one artifact (a corpus pattern).',
      p='(?:\\W{0,2}\\b\\w)+', f='classes,assertions', s=SP, mg=['   a   a', 'a b   c']),
 dict(c='FORWARD with an accept behind the run.', p='(?:\\W{0,2}\\b\\w)*', f='classes,assertions', s=SP),
 dict(c='ANCHORED: the match-at-a-position entry (a corpus pattern).',
      p='[^a]{1,3}?(?:(?<!\\w)|)\\w', f='classes,lookaround', po=1, s=['bbbb', '----', '---a', '-----a', 'b', (1, '----a')]),
 dict(c='', p='a{1,3}[^a]', s=['aaaa', 'aaab', 'aaaab', 'aaa', (1, 'aaaa'), (1, 'aaaab')]),
 dict(c='THE LANDMARK WALK: its verify run holds the edge.',
      p='\\w+@a{1,3}[^a]', f='classes', s=AT, mg=['x@aaaa x@ab x@aab']),
 dict(c='THE FIND-ALL RETRY after an empty match holds one, and so does the forward scan.',
      p='(?:a{1,3}[^a])*', s=['aaaa', 'aaab', 'aabaaaa', (1, 'aaaaa')], mg=['aaaa', 'baaaab', 'aabaaaab', 'aaaaaaa']),
 dict(c='', p='a{0,3}[^a]?', s=['aaaa', 'aaab', 'aaaab'], mg=['aaaa', 'aaaab', 'aaab']),
 dict(c='A LOOKBEHIND resolved below the search start.',
      p='(?<=[^a]a)a{1,2}$', f=L, s=RUN),
 dict(c='UTF-8: the run counts one byte of an ASCII class beside wider characters.',
      p='[^a]aa?$', e='utf8', s=['aaaa', 'éaaa', 'éaa', '€a\n', 'aaa\n', (2, 'éaaaa')]),
 dict(c='', p='\\D\\d{0,2}$', f='classes', e='utf8', s=['1111', 'é1111', 'é11', '€1\n', (2, 'é111')]),
 dict(c='UTF-8: a run of a two-byte character (no edge today, the same shape).',
      p='[^é]é{1,2}$', e='utf8', po=1, s=E8),
]
