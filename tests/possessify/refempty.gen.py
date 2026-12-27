HEAD='''# tests/possessify/refempty.rxt -- K265 (lane k265): a loop, then a group and a
# reference to it that can only be empty TOGETHER. The loop must give back when
# a cut, or the loop itself, has set the group to a text the reference cannot
# find again (`PossCap.varies`, src/opt/possessify.c). Every block but the ones
# marked "right before" answered wrongly before the fix.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe) with its own auto-possessification off, which loses the match in
# the block with two groups named n (docs/dev/upstream_issues.md U32). The sweep over every short text is run_refempty.sh.
'''
B=['bbk','bk','bbkk','bbkkk','b','kbbkbb','bbkc','c']
L=['bkbck','bk','bkbckc','bckbk','bkbckbk','bckc','k']
def b(p,c,s=B,**k): return dict(c=c,p=p,f='all',nap=1,s=s,**k)
BLOCKS=[
 b(r'b+(k*+)\1','The report.'),
 b(r'b*(k*+)\1','The loop may give back everything.'),
 b(r'b+(k?+)\1','A possessive option.'),
 b(r'b+(?>(k*))\1','The cut is around the group.'),
 b(r'b+((?>k*)c?)\1','The cut is inside the group.'),
 b(r'b+(?>(k)|(c*))\2','The cut settles another branch than the group\'s.'),
 b(r'b+(k*+)c?\1','An option between the two.'),
 b(r'a+(b*+)c?\1','The same, other letters.',['aab','aabb','aabcb','aac','aa','ab']),
 b(r'[bc]+(k*+)\1','A class loop.'),
 b(r'[ab]+(k*+)\1','A class loop, other letters.',['abk','bbkk','aabkkk','k','a']),
 b(r'(b+(k*+)\2)','All of it in a group.'),
 b(r'(b+(k*+))c?(?:\2)','The loop shares a group with the cut one.'),
 b(r'b+(k*+)(\1)\2','A reference to a group that holds the reference.'),
 b(r'b+(?i:(k*+))\1','The group is caseless.',B+['bbK']),
 b(r'b+(k*+)(?i:\1)','The reference is caseless.',B+['bbkK']),
 b(r'(?J)b+(?<n>k)?+(?<n>)\k<n>','The first SET group of the name is read, and it is the one under the cut.',po=1),
 b(r'(?>b+(k*+)\1|bbk)c','In an atomic group: a match that is not one.',['bbkc','bkc','bc','bbkkc']),
 b(r'(?:cb+|(?>(?:\1|k)(k*))){4}','The reference is in the cut with its group, and an outer loop comes back to it.',['kcbbk','kcbbkk','kcbk','kkkk']),
 b(r'(?:b(c?)k)+\1','No cut: the loop that gives back sets the group.',L),
 b(r'(?:b(c?)k)*\1','The same, from no pass up.',L),
 b(r'(?:b(c?)k){1,2}\1','The same, counted.',L),
 b(r'(?:b(?>(c?))k)+\1','The same with a cut in the loop.',L),
 b(r'(b(c?)k)+\2','The same, the group in a group.',L),
 b(r'(?:b(c?)k)+(?:\1|kk)','The same, the reference in a branch.',L),
 b(r'(?:b(c?)k)+(?>\1)','The same, the reference in a cut.',L),
 b(r'b+(k*)\1','Right before: no cut, so trying again finds the empty group.'),
 b(r'b+(k*+)\1c','Right before: a `c` must follow.'),
 b(r'b+(?>(k*)\1)','Right before: the group can be retried inside the cut.'),
 b(r'(k*+)b+\1','Right before: the group is set before the loop starts.',['kbbk','kbb','bb','bbk']),
 b(r'(?:b(c?)k){2}\1','Right before: a fixed count has nothing to give back.',L),
 b(r'b+(k*+)\1','The report, utf8.',e='utf8',po=1),
 b('b+(\u00e9*+)\\1','utf8, a two-byte letter in the group.',['bb\u00e9','b\u00e9\u00e9','bb\u00e9\u00e9\u00e9','b'],e='utf8',po=1),
]
