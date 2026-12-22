HEAD='''# tests/recursion/k210.rxt -- K210 (lane possquad): the contexts possessify's
# call-site walk settles in one pass (`cc_solve`, src/opt/possessify.c). Each
# block has an `a+` that must keep its backtracking because of a follow that
# reaches it only through another group's context; one missing edge or one
# unjoined component possessifies it and loses the match. The K93 corpus
# (k93.rxt) has the direct call sites.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe).
'''
F='recursion'
BLOCKS=[
 dict(c="Group 1's site is at the END of group 2, whose own call site is followed by `a`.", p='(a+)b((?1))d(?2)a', f=F, po=1, s=['abadaa','abadaaa','abada','abaadaa']),
 dict(c='The same site as one BRANCH of group 2, beside a branch that must match a\nliteral: what the literal cuts off is not cut off for the other branch.', p='(a+)b((?1)|cb)d(?2)a', f=F, po=1, s=['abadaa','abcbdaa','abcbdcba','abada']),
 dict(c='LAZY: group 2 is called at the end of the pattern, so the match may end\nafter group 1 there and `a+?` must stop at once.', p='(a+?)b((?1))d(?2)', f=F, po=1, s=['abadaa','aabaada','abad']),
 dict(c='MUTUAL RECURSION: groups 2 and 3 call each other, so their contexts are one\ncomponent, and the `a` after the last call reaches group 1 from it.', p='(a+)b(c(?3)|(?1))(d(?2)|x)(?2)a', f=F, po=1, s=['abaxaa','abaxaaa','abcxxaa','abcdaxaa','abaxa']),
 dict(c='A chain of calls written before their groups, five deep.', p='(?5)a|(a+)b|((?1))c|((?2))d|((?3))e|((?4))f', f=F, po=1, s=['aa','aabcdefa','abcdefa','abcdef','aab']),
 dict(c='A chain whose last link ends in the loop itself.', p='(?(DEFINE)(b(?2))(b(?3))(b(?4))(a+))(?1)a', f=F+',conditionals', po=1, s=['bbbaa','bbbaaa','bbba']),
]
