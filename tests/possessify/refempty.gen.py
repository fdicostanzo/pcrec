HEAD='''# tests/possessify/refempty.rxt -- K265 (lane k265): a loop, then a group and a
# reference to it that can only be empty TOGETHER. The loop must give back when
# a cut, or the loop itself, has set the group to a text the reference cannot
# find again (`PossCap.varies`, src/opt/possessify.c). Every block but the ones
# marked "right before" answered wrongly before the fix.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe). Three blocks with two groups named n ask it with (*NO_AUTO_POSSESS),
# because its own auto-possessification loses their match
# (docs/dev/upstream_issues.md U32). The sweep over every short text is run_refempty.sh.
'''
B=['bbk','bk','bbkk','bbkkk','b','kbbkbb','bbkc','c']
L=['bkbck','bk','bkbckc','bckbk','bkbckbk','bckc','k']
U32=dict(why='U32: libpcre2 auto-possessification loses this match; asked with (*NO_AUTO_POSSESS)',pre='(*NO_AUTO_POSSESS)')
def b(p,c,s=B,**k): return dict(c=c,p=p,f='all',s=s,**k)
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
 b(r'(?J)b+(?<n>k)?+(?<n>)\k<n>','The first SET group of the name is read, and it is the one under the cut.',po=1,orc=U32),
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
 b(r'b+(k*+)\1|c\1','r403: a second reference to a group already resolved.'),
 b(r'(?:b+(k*+)\1|kk\1)','r403: the same, in two branches of a group.'),
 b(r'b+(k*+)\1(?:c\1)?','r403: the same, optional.'),
 b(r'(?:b(c?)k)+\1|k\1','r403: a second reference, the loop setting the group.',L),
 b(r'(?J)b+(?<n>k)?+(?<n>)\k<n>|c\k<n>','r403: a second reference to the name: its kept sum.',po=1,orc=U32),
 b(r'(?J)b+(?<n>k*+)(?<n>c?)\k<n>|c\k<n>','r403: the same, two groups that can both be empty.',po=1),
 b(r'(?J)c\k<n>k|b+(?<n>k)?+(?<n>)\k<n>|k\k<n>','r403: the name read before and after its groups.',po=1,orc=U32),
 b(r'b++(k*+)\1','r403: written possessive; a harmless-cut removal must not take the cut away.'),
 b(r'(?:b(c?)k)++\1','r403: the same, a loop that sets the group.',L),
 b(r'b*+(k*+)\1','r403: the same, from no pass up.'),
 b(r'(?>b+)(k*+)\1|bbk','r403: the same, written atomic.'),
 b(r'(?:(k?)b+\1)+','r403: a loop further out sets the group again (wider than the proof needs).'),
 b(r'(?:(k?)b+\1)+c\1','r403: the same, a reference after the loop.'),
 b(r'''(?:\s+(\w+)=(["']?)\w+\2)*''','r403: an ordinary shape, a repeated item with an optional quote.',[' a=b',' a="b" c=d'," a='b'",' a="b',' aa=bb cc="dd"','x',' =b']),
 b(r'''(?:\s+(\w+)=(["']?)\w+\2)*+>''','r403: the same, possessive.',[' a=b>',' a="b" c=d>',' a="b>','>',' a=b c=d']),
 b(r'''<(\w+)(?:\s+(\w+)=(["']?)[^\s"'>]+\3)*\s*>''','r403: an ordinary shape, a tag.',['<a>','<a b=c>','<a b="c" d=e >','<a b="c>',"<ab cd='e'>",'<a b=>']),
 b(r'''(?:,(["']?)[^,"']*\1)*''','r403: an ordinary shape, a comma list.',[',a',',"a",b',',\'a\',"b"',',a\'',',,','x']),
 b(r'(\w+)(?:,(-?)\d+\2)*','r403: an ordinary shape, signed numbers.',['a,1','a,-1-,2','a,-1','ab,12,34','a,','a']),
 b(r'''(?>(["']?))\w+\1''','r403: an ordinary shape, a quoted word.',['a','"a"',"'ab'",'"a','a"',"'a\""]),
 b(r'(?:"(\w*)"\s*)+\1','r403: an ordinary shape, repeated strings.',['"a"','"a" "b"b','"a" ""','""','"ab"ab','"a']),
 b(r'b+((?2))\1(?(DEFINE)(k*+))','r403: the group is set through a call.',po=1),
 b(r'b+(?=(k*+))\1','r403: the group is set in a lookahead.'),
 b(r'b+(?=(k*+))c?\1','r403: the same, an option between.'),
 b(r'(?:cb+\1|(?=(k*))k)+','r403: the lookahead in the other branch of the loop.',['kcbbk','kcbb','kcbk','cbb','k','kk']),
 b(r'(?:c(k?)){2}b+\1','r403: a loop of one fixed count never gives back.',['cckb','ccbb','ckckbk','cckbk','ccb','cc']),
 b(r'(?:(?:b(c?)k){2})+\1','r403: a fixed count under a loop that gives back.',L+['bkbkbkbk','bkbckc','bckbckc']),
 b(r'(?:(?:b(c?)k){1})+\1','r403: a count of one under a loop.',L),
 b(r'(?:b(c?)k){0}b+(k*+)\2','r403: a group that is never set.',['bbk','bk','bbkk','b','kbbk']),
 b(r'(?>[bc]+(k*+)\1|bbk)c','r403: in an atomic group, a class loop.',['bbkc','bkc','bc','bbkkc']),
 b(r'(b+(k*+)\2|bbk)++c','r403: in a possessive group.',['bbkc','bkc','bc','bbkkc','bbkbbkc']),
 b(r'(ck*?|k*+b){2}+\1+','r403: Python answers differently from libpcre2 here; libpcre2 is pinned.',['ckcc','ckc','bcc','cbb','cc','bb'],po=1),
 b(r'(?:b++|(?:((?>k|))){2}(?:\1|c)){0,3}(?i:\1)','r403: Python answers differently from libpcre2 here too; libpcre2 is pinned.',['bkk','bk','kk','bbkk','c','kkc'],po=1),
 b('b+(\u00e9*+)\\1','utf8, a two-byte letter in the group.',['bb\u00e9','b\u00e9\u00e9','bb\u00e9\u00e9\u00e9','b'],e='utf8',po=1),
]
