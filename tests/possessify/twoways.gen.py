HEAD='''# tests/possessify/twoways.rxt -- K266 (lane k266): a loop whose body can pass a
# place EMPTY in two ways that leave a group differently, and something that
# reads the group. Both ways take the same letters, so possessify's "one way
# through the body" missed the second one and the loop could not go back for it
# (`(U3)`, src/opt/possessify.c). Every block but the ones marked "right before"
# answered wrongly before the fix.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe). The sweep over every short
# text is run_refempty.sh; a callout as the reader is in
# tests/callouts/shapes.rxt.
'''
U32=dict(why='U32: libpcre2 auto-possessification loses this match; asked with (*NO_AUTO_POSSESS)',pre='(*NO_AUTO_POSSESS)')
B=['bb','bbc','bbk','cbb','bcb','cbcb','bcbc','bbb','b']
K=['bkbk','bkbkc','bck','bckbk','bkbck','bckbckc','bk']
def b(p,c,s=B,**k): return dict(c=c,p=p,f='all',s=s,**k)
UNSET_FIRST=['(?:|())','()??','(c?)??','(?:|(c?))','(c?){1,2}?','(c?)*?','(c?)+?','((c?))??','(?:c|())??',
             '(?:c?|())','(?:|()(?:|()))','(?:(?:|c)|())','(?:|()\\b)']
SET_FIRST=['(?:()|)','()?','(c?)?','(c?){2}','(c?){1,2}','(c?)*','(c?)+','(?:(c?)|)','((c)?)?','(?:()|(c?))']
W='(?:|())'
BLOCKS=[
 b(r'(?:b(?:|())k){2}\1','The report: the first way leaves the group unset, the second sets it.',K),
 b(r'(?:b()??k){2}\1','The same with a lazy option.',K),
 b(r'(?:b(?:|())k)+c\1','The row for a loop that cannot begin what follows.',K),
]
BLOCKS+=[b('(?:%sb){2}\\1'%i,'Unset first, then set.') for i in UNSET_FIRST]
BLOCKS+=[b('(?:%sb){2}(?!\\1)'%i,'Set first: it is the unset group, or the one left from the pass before, that lets the rest match.') for i in SET_FIRST]
BLOCKS+=[b('(?:%sb){2}\\1k'%i,'Set first, and the text of the pass before is what the reference needs.',['cbbck','cbbk','cbbcck','cbcbck','bbk','bcbck'])
         for i in ('(c?)?','(c?){2}','(c?)*','((c)?)?')]
BLOCKS+=[b(l%W+r,c) for l,r,c in [
 ('(?:%sb)*','c\\1','From no pass up.'),
 ('(?:%sb)?','c\\1','An option.'),
 ('(?:%sb){1,2}','c\\1','Counted.'),
 ('(?:%sb){1,2}?','c\\1','Counted, lazy.'),
 ('(?:%sb){2}?','\\1','A fixed count, written lazy.'),
 ('(?:%sb)+?','k\\1','No upper count, lazy.'),
 ('(?:(?:%sb){2}c?)+','\\1','A loop around the loop.'),
 ('(?:%sb){2}','\\1c','A letter after the reference.'),
 ('(?:%sb){2}','(?:\\1|c)','The reference in a branch.'),
 ('(?:%sb){2}','(?=\\1)','The reference in a lookahead.'),
 ('(?:%sb){2}','(?i:\\1)k','A caseless reference.'),
 ('(?:%sb){2}','(\\1)','The reference in a group.'),
 ('(?:%sb){2}','(?&r)(?(DEFINE)(?<r>\\1))','The reference is reached by a call.'),
 ('(?:(?:%sb){2}\\1c?){1,2}','','The reference is in the next loop out.'),
 ('(?>(?:%sb){2}\\1)','','Loop and reference in one atomic group.'),
]]
BLOCKS+=[
 b(r'((?:(?:|())b){2}\2)(?1)?','Loop and reference in a group that is called.'),
 b(r'(?:(?:|()())b){2}\1\2','The second way sets two groups.'),
 b(r'(?:(?:|c?())b){2}\1','The second way passes an option, then sets a group.'),
 b(r'(?J)(?:b(?:(?<n>)|(?<n>c?))k){2}k\k<n>','Two groups of one name: right before, the first SET one is read.',['bkbkk','bckbkk','bkbckk','bckbckkc'],po=1),
 b(r'(?J)(?:(?:|(?<n>))b){2}(?<n>k)?+\k<n>','Two groups of one name, one of them after the loop.',po=1),
 b(r'(?J)(?<n>k)?(?:(?:|(?<n>))b){2}\k<n>','Two groups of one name, the first before the loop.',B+['kbb','kbbk'],po=1),
 b(r'(?:(?:|())b){2}\1','The report, utf8.',e='utf8',po=1),
 b('(?:(\u00e9?)??b){2}\\1','utf8, a two-byte letter in the group.',['bb','b\u00e9b','\u00e9bb','bb\u00e9'],e='utf8',po=1),
 b(r'(?:b(?:|())k){2}+\1','Right before: a cut the loop does need. The removal of a harmless cut reads the same fact.',K),
 b(r'(?>(?:b(?:|())k){2})\1','Right before: the same cut as an atomic group.',K),
 b(r'(?:b(?:|())k)++\1','Right before: the same without an upper count.',K),
 b(r'(?:b(?:()|)k){2}\1','Right before: the first way sets the group and the reference matches.',K),
 b(r'(?:b(?:(c)|c)k){2}\1','Right before: the two ways begin with one letter, which the letters show.',K),
 b(r'(?:b(?:(c)|)k){2}\1','Right before: one way only is empty.',K),
 b(r'(?:b(?>|())k){2}\1','Right before: the cut leaves one way.',K),
 b(r'(?:b(?:|())k){2}(a)?','Right before: nothing reads the group, so the loop keeps what it took and the first way.',K+['bkbka']),
 b(r'(?:b(?:|())k){2}(a)\2','Right before: a reference to another group.',['bkbkaa','bkbka','bkaa']),
]
# Review r404. The first seven have their exact marks in run_possessify_tests.sh.
R='Right before (r404): '
BLOCKS+=[
 b(r'(?:ck)+b(?:b(?:|())k){2}\1','r404: a loop that has one way, before one that has two.',['ckbbkbk','ckckbbkbk','ckbbk','bbkbk','ckbbkbkbk']),
 b(r'(?:b(?:c|())k){2}\1',R+'one of the branches can be empty.',K),
 b(r'(?:b(){1}k){2}\1',R+'a count of one is one way.',K),
 b(r'(?:b(?:(){0}|)k){2}\1',R+'the group is never entered.',K),
 b(r'(?:b(?:()d)?k){2}\1',R+'the group is set only where a letter is taken.',K+['bdkbk','bkbdk','bdkbdk']),
 b(r'(?:b(cd)??k){2}\1',R+'the group cannot be empty.',K+['bcdkbk','bcdkbkcd','bkbcdk','bkbcdkcd']),
 b(r'(?:c(d)?k)+(?:b(?:|())k){2}\2','r404: a loop that sets a group, before one with two ways.',['ckbkbk','cdkckbkbk','ckbk','bkbk']),
 b(r'(k)?(?:c?b(c??)??k){2}k\2','r404.',['bkbkk','bckbkk','kbkbkk','bkbckkc','cbkcbkk','bkbk']),
 b(r'(?:(b)(c??){0,2}k)+?k\2','r404. Python makes no second pass of the inner loop after an empty one, so it answers bckkc otherwise.',['bckk','bkk','bckkc','bkbckk','bk'],po=1),
 b(r'c??(?:(b)()*?k)+?c\2','r404.',['bkc','cbkc','bkbkc','bk']),
 b(r'(?:(\B){0,2}b){2}(?!\1)','r404.',['bb','bbb','bbk','b']),
 b(r'(?J)(?:b(?<n>c|)+?k){1,2}?k\k<n>','r404.',['bckk','bkk','bckkc','bkbckk','bk'],po=1),
 b(r'(k)?(?:b(?:(?i:()))*?){1,2}?k\2','r404.',['bk','bbk','kbk','kbbk','bb']),
 b(r'(?:b(?:|\K)k){2}',R+'the two ways differ in the reported start, which nothing in the pattern reads.',K,po=1),
 b(r'(?:b(?:\K|)k){2}',R+'the same, the other way first.',K,po=1),
 b(r'(?:bk(?:\K|))+',R+'the same at the end of the body.',K,po=1),
 b(r'(?:b(?:|(c?))k){2}(?1)',R+'a call is not a reader; the loop is not possessive all the same (`read_build`).',K+['bkbkc'],po=1),
 b(r'(?:(?:([a-z]*)|(\d*)):){2}\1\2','r404: two empty ways, both read.',['::','a::','a:1:','1:a:a','a:b:b','1:2:2','1:2:12',':1:1','a:']),
]
