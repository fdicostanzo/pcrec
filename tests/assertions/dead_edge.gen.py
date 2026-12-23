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
 dict(c='', p='a{0,3}[^a]', s=['aaaax', 'aaax', 'aaaa', (1, 'aaaaax')]),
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
# (pattern, subject): the unfixed compiler's findings of
# `edge_sweep.py --patterns 8000 --seed 1`, one per wrong pattern. An `M` row's
# walk is the match-at-a-position entry's: no .rxt cell calls it, and
# tests/anchored/run_anchored_diff.sh compares it over the corpus's patterns.
SWEPT = [
 ('S', '(?:.\\n{1,2}){1,2}', '\n \n\n\n\n'),
 ('S', '(?:.{1,5}.{0,5}\\n{0,5})?', ' 1a 1aaaa a1\n\n\n\n'),
 ('S', '(?:\\S\\s{0,5}[a-c]+)+\\B', 'a \n\n\n \nbaac'),
 ('S', '(?:\\S{0,5}\\s)?', ' 1111111111a'),
 ('S', '(?:\\W{3}\\b\\w{0,2}|\\W{0,5})(?!\\S)', '1111a'),
 ('S', '(?:\\n\\d+?\\s|[^b]{0,2}b{1,2})(?m:$)', '\n\n1\naaabbb\n'),
 ('S', '(?:\\w{0,2}\\B\\W{3}\\w{0,2})?\\z', '   aa1a'),
 ('S', '(?:\\w{1,5}\\w\\W{0,2})*\\z', '\n111a11   \n'),
 ('S', '(?:\\w{2,4}\\W{0,2}?\\ba{1,5})?(?!\\D{2})', '11   aaaaa'),
 ('S', '.*\\W{1,3}\\w\\w\\w?\\z', '  aaa   a1a1'),
 ('S', '.\\n{0,5}\\S{3}\\S{0,5}\\Z', '\n1a\n\n\n\n\n\n11a11aa'),
 ('S', '.{0,2}\\n{1,2}b\\z', '\n\n\nb'),
 ('S', '.{0,3}\\n{0,5}\\Z', '\n\n\n\n\n\n\n\n\n\n'),
 ('S', '[^a]{0,2}a{0,2}(?m:$)', '\naaaaa'),
 ('S', '[^b]b{0,5}.[^a]$', 'bbbbbbbbb'),
 ('S', '[^b]{0,5}?b{1,5}\\w$', 'aaaaaaabbbbbba'),
 ('S', '\\S\\s{0,2}\\z', '\n\n\n\n'),
 ('S', '\\W?\\w{0,2}(?m:$)', ' aa1\n'),
 ('S', '\\W\\w{0,3}\\s{1,5}?\\B', '  aa11\n\n \n '),
 ('S', '\\W\\w{1,3}$', ' 1111111'),
 ('S', '\\W{0,2}\\w{1,3}(?m:$)', '  a111\n'),
 ('S', '\\n..?\\Z', '\n1aa'),
 ('S', '\\s?\\S{0,3}\\Z', ' 1a1a11'),
 ('S', '\\s[^a]{1,2}aa?$', '\nbaaa\n'),
 ('S', '\\w\\W\\W?\\W{0,5}\\w$', '1        a'),
 ('S', '\\w\\w{0,3}\\W{0,2}', '1a1aa    '),
 ('M', '(?:.{1,2}\\D+b{0,3})?$', '1111\n'),
 ('M', '(?:[^a]{1,2}a+)*$', ' bbaaaa\n'),
 ('M', '(?:\\S{0,3}\\s){1,2}$', '1111111'),
 ('M', '(?:\\W{1,5}\\b\\w\\d)*(?=[ab]{2})', '\n     111'),
 ('M', '(?:\\W{2,3}\\w)+$', '\n   \n'),
 ('M', '(?:\\d\\d\\d?\\d\\D{2,4}|\\s{2,4})\\B', ' 111111    \n \n\n'),
 ('M', '(?:\\d{0,2}\\D*\\D{1,3}|a)(?!\\s{2})', ' 1111'),
 ('M', '(?:\\d{0,2}\\D[^b]{2}){1,2}\\B', '11111'),
 ('M', '(?:\\d{1,2}\\D{2}[ab][ab]?|a)$', '111  aaba1'),
 ('M', '(?:\\d{1,3}\\D[^a])+\\z', '1111 '),
 ('M', '(?:\\n.{1,2}){2}\\z', '\n\na1 '),
 ('M', '(?:\\n{0,5}.\\d){2}\\z', '\n\n\n\n\n\n'),
 ('M', '(?:\\s{0,2}.*.){2}$', '\n\n\n'),
 ('M', '(?:\\w{2,4}.{1,2}\\W+?){2}(?!\\s{2})', 'a1a1a1a1aa'),
 ('M', '(?:a\\S\\S?|\\B\\n{0,2}?.{2})(?!\\n)', '\n\n\n\n'),
 ('M', '(?:a{0,3}[^a][^a][^a]?[^b]|[ab])\\b', 'aaaaa'),
 ('M', '(?:b{0,2}[^b]{1,2}){2}(?=\\s)', 'abbb'),
 ('M', '..?\\n\\n\\n..?\\Z', ' \n\n\n\n1a1\n'),
 ('M', '[^b][^b][^b]?b{1,5}$', ' aaaabbbbb'),
 ('M', '[^b]{0,5}b', '\naaaaa\n'),
 ('M', '[^b]{1,5}b$', '1aaaaaaaaaaa \n'),
 ('M', '[ab][ab][ab]?\\sa{1,5}[^a]{2,4}?', 'ba\naaaaaabbbbb'),
 ('M', '\\B[ab][ab]?[^b]+a{2,3}\\b', '1abb'),
 ('M', '\\B\\D{1,2}?[^a]*?[^a]{2,3}\\b', 'baaabbbbbb'),
 ('M', '\\D{0,2}?\\d', '\naa\n'),
 ('M', '\\D{1,2}\\d{1,3}\\d\\z', '\n  11\n\n'),
 ('M', '\\S?\\W+\\s{2,3}$', '\n11  \n\n'),
 ('M', '\\S{0,2}\\s$', ' aaa '),
 ('M', '\\W\\d{1,2}\\D{2,4}(?=\\D)', ' 111'),
 ('M', '\\W{1,2}?(?!\\W{2})', '   \n'),
 ('M', '\\W{1,2}\\w{3}$', '\n  aaa'),
 ('M', '\\b\\W{2,3}\\w{2}$', 'a       '),
 ('M', '\\d{0,2}\\D{1,2}(?!\\W)\\n{0,3}$', ' 1111'),
 ('M', '\\d{1,3}\\Da{2}\\B', '1111'),
 ('M', '\\s{0,2}\\S', '\n\n\n\n'),
 ('M', '\\s{0,2}\\Sb{1,5}', '\n\n\nabbbb'),
 ('M', '\\s{0,3}\\s{2}\\S\\S\\S?\\B[ab]{3}(?=a)', '\n\n\n \n \na1bbb'),
 ('M', '\\s{0,5}\\w{0,5}\\W\\Z', '\n \n\n aaaa11 '),
 ('M', 'a\\W{0,3}\\w+$', 'a     \n'),
 ('M', 'a\\s{0,2}\\S{1,2}(?!b{1,2})', 'a\n \n'),
 ('M', 'a{0,2}[^a]{2}\\d{0,2}\\b', ' aaaa\n'),
 ('M', 'a{0,3}[^a]', ' aaaaaa'),
 ('M', 'a{1,5}?a[^a]{2,4}[a-c]\\Z', '1aaaaaaabbba'),
 ('M', 'b*\\d{1,3}\\D+', ' bbbbb1111a  a'),
 ('M', 'bb?[^b]{1,2}\\w+$', ' bbbb'),
 ('M', 'b{1,3}[^b]$', ' bbbba'),
]
BLOCKS += [dict(c='Found by the sweep.' if i == 0 else '', p=p, f='all', po=1,
                s=[s, s + 'a', (1, s)]) for i, (_, p, s) in enumerate(SWEPT)]
