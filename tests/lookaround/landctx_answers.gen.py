HEAD='''# tests/lookaround/landctx_answers.rxt -- [FLIP-LOSSES] unit 4 (lane unit4):
# THE LANDMARK CONTEXT's answer rows. The pre-check now rejects a landmark
# hit whose preceding bytes fail the context the pattern states
# (flipcand_design.md H1; the kit's PC1 row), so each row below is a shape
# whose context derivation could drop a match if it were wrong: the design's
# T-LC23 and T-LC24 rows (each spliced in its revision's table), the subject
# edges of the check (an entry at an index below the context's width; a
# start offset inside the context; a context read below the start offset),
# and dense subjects where the check rejects most hits (`mg` counts).
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe).
'''
F='lookaround'
BLOCKS=[
 # T-LC23: the EMPTY consumed extent
 dict(c='T-LC23: the empty consumed extent (an AHEAD run, no consumed tail).', p='z[ac]?(?=cde)', f=F, s=['zacde', 'zcde', 'zade']),
 # T-LC23: THE PLACEMENT RULE's eight
 dict(c='T-LC23 placement: a lookbehind under a zero-admitting repeat is not placed.', p='(?:(?<=ab))?cd', f=F, s=['cd', 'abcd', 'xcd']),
 dict(c='T-LC23 placement: X{0}.', p='(?:(?<=ab)){0}cd', f=F, s=['cd', 'abcd']),
 dict(c='T-LC23 placement: an empty sibling branch.', p='(?:(?<=ab)|)cd', f=F, s=['cd', 'abcd']),
 dict(c='T-LC23 placement: one lookbehind per branch, the union.', p='(?:(?<=b)|(?<=x))cd', f=F, s=['bcd', 'xcd', 'acd', 'acdbcd']),
 dict(c='T-LC23 placement: a lookbehind on one branch path only.', p='(?:x(?<=ax)|y)cd', f=F, s=['ycd', 'axcd', 'xcd']),
 dict(c='T-LC23 placement: under a negative lookahead.', p='(?!(?<=ab))cd', f=F, s=['cd', 'abcd', 'xbcd']),
 dict(c='T-LC23 placement: under a negative lookahead, deeper.', p='(?!(?<=ab)c)cd', f=F, s=['cd', 'abcd']),
 dict(c='T-LC23 placement: inside a negative lookbehind.', p='(?<!b(?<=ab))cd', f=F, s=['cd', 'abcd', 'bcd']),
 dict(c='T-LC23: the offset INTERVAL behind an unbounded piece.', p='(?<=ab)dq|x*dq', f=F, s=['dq', 'abdq', 'xxdq']),
 dict(c='T-LC23: the BYTE grain under UTF-8.', p='(?<=q)[aé]bc', f=F, e='utf8', po=1, s=['qébc', 'qabc', 'xébc']),
 dict(c='T-LC23: the A_CTX PREV row exactly (a multiline ^ is not a lookbehind).', p='(?m)^cd', f=F+',modifiers,assertions', s=['cd\ncd', 'xcd']),
 dict(c='T-LC23: the per-group count, a union held as a hull.', p='b(?<=ab|cd)z', f=F, s=['abz', 'cbz', 'bz']),
 # T-LC24
 dict(c='T-LC24: the branch choice PER COPY.', p='(?:(?<=xa)b|(?<=b)[bc]){2}d', f=F, s=['xabbd', 'xabcd', 'abbd']),
 dict(c='T-LC24: the same, a capture group.', p='((?<=xa)b|(?<=b)[bc]){2}d', f=F, s=['xabbd', 'abbd']),
 dict(c='T-LC24: the one-copy alignment held.', p='(?:(?<=xa)b|(?<=b)[bc]){1,2}d', f=F, s=['xabd', 'xabbd', 'bcd']),
 dict(c='T-LC24: the per-MERGED-BRANCH position.', p='(?:(?<=xw)a|(?<=yw)b)cd', f=F, s=['ywbcd', 'xwacd', 'xwbcd', 'ywacd']),
 # the check's subject edges
 dict(c='EDGES: an entry at an index below the context width; a start offset inside the context.', p='(?<=abc)z', f=F,
      s=['z', 'bcz', 'abcz', (1, 'abcz'), (2, 'abcz'), (3, 'abcz'), (4, 'abcz'), 'xz..abcz', 'zabcz']),
 dict(c='EDGES: a context read below the start offset, the hit later.', p='(?<=ab)c+', f=F,
      s=[(2, 'abc'), (1, 'abcc'), 'acbcabc', 'cccabccc'], mg=['abcabcxcabc', 'cccc']),
 dict(c='A cut context: ten lookbehind bytes, eight stated.', p='(?<=abcdefghij)z', f=F,
      s=['abcdefghijz', 'xbcdefghijz', 'cdefghijz', 'abcdefghiz']),
 dict(c='A union context (not exact).', p='(?<=ab)d|xd', f=F, s=['abd', 'xd', 'bd', 'cd'], mg=['abdxdbdxd']),
 dict(c='A placed lookbehind after an optional.', p='b?(?<=ab)c', f=F, s=['abc', 'ac', 'bc', 'xbc']),
 dict(c='A consumed context, no lookbehind: the run and its members.', p='(?<=xy)abc+', f=F, s=['xyabc', 'zyabc', 'abc'], mg=['xyabcxyabcc yabc']),
 dict(c='The run begins inside a lookbehind (K < 0).', p='(?<=foo)bar', f=F, eng='vm', s=['foobar', 'fobar', 'xoobar']),
 dict(c='A context through a free byte (the member is any byte a dot consumes).', p='x.{3}abcde', f=F, s=['x123abcde', 'xabcde', 'xxxxabcde']),
 dict(c='A dense landmark with a rare context.', p='(?<=item )done', f=F, s=['item done', 'items done', 'done done item done'], mg=['done item done done item done']),
]

# review r258 F1: a line walker's pending-item stack (LC_STACK, 48) full at the
# next item ends the line there; the overflow once DROPPED that item, so
# farther material was placed at the cursor (an over-check: lost matches from
# 49 nested levels on). The witnesses: checks' alternating-class nest before
# a rare member, and soundpc's nest before a run (a variable piece nearest).
def _nest(n):
    cls = [r'[\x00-\x90]' if i % 2 == 0 else r'[\x60-\xf0]' for i in range(n)]
    return '(?n)' + ''.join(c + '(' for c in cls) + ')' * n + r'\xff'
def _nest_subj(n):
    return b'zz' + bytes(1 if i % 2 == 0 else 0xa0 for i in range(n)) + b'\xff zz'
for _n in (48, 49, 55):
    BLOCKS.append(dict(c='r258 F1: %d nested levels left of the member (the stack holds 48).' % _n, p=_nest(_n), f=F + ',modifiers',
                       s=[_nest_subj(_n), b'zz\xff'] ))
BLOCKS.append(dict(c='r258 F1: the 49-level nest, the VM route.', p=_nest(49), f=F + ',modifiers', eng='vm', s=[_nest_subj(49)]))
_deep = '(?n)' + '([^Q]' * 40 + '([a-p]' * 10 + '[^Q]*' + ')' * 50 + 'QXZJKqxzjk'
for _eng in (None, 'vm'):
    BLOCKS.append(dict(c='r258 F1: 50 nested levels, a variable piece nearest the run' + (' (the VM route).' if _eng else '.'),
                       p=_deep, f=F + ',modifiers', **({'eng': _eng} if _eng else {}),
                       s=['a' * 40 + 'e' * 10 + 'QXZJKqxzjk', 'a' * 40 + 'e' * 10 + 'zzQXZJKqxzjk',
                          'zz' + 'a' * 40 + 'e' * 10 + 'zQXZJKqxzjkzz']))

# review r258 F6: the design's answer witnesses no corpus file held (each the
# subject of an answer-red sabotage row; "Answer witnesses" lands its subject
# as a .rxt row where the corpus lacks one).
BLOCKS += [
 dict(c='r258 F6: an unbounded piece between the lookbehind and the entry ends the map.', p='(?<=ab)x*dq', f=F,
      s=['abxdq', 'abdq', 'xdq', 'abxxdq']),
 dict(c='r258 F6: a backreference is a wall (lc-wall-read-through).', p=r'(ab)(?i:\1)dq', f=F + ',backrefs,modifiers',
      s=['abaBdq', 'ababdq', 'abdq']),
 dict(c='r258 F6: a negative lookbehind constrains nothing on its own alignment.', p='(?<=ab)d|(?<!x)yd', f=F,
      s=['abd', 'yd', 'd', 'xyd']),
 dict(c='r258 F6: a lookahead is read through at width 0.', p='(?=[ab])bd|q(?=[ab])bd', f=F, s=['bd', 'qbd', 'ad', 'xbd']),
 dict(c='r258 F6: a lookbehind of varying width is not described.', p='(?<=ab{1,2})c', f=F, s=['abc', 'abbc', 'ac', 'bbc']),
]
