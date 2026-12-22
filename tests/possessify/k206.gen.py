HEAD='''# tests/possessify/k206.rxt -- K206 (lane possquad): a link of the position
# automaton reads the successors as one union (`gk_link`,
# src/opt/possessify.c), so two successors that overlap EACH OTHER must still
# be seen as a conflict. In each block `b` is followed by `a` and by `[ab]b`,
# one iteration has two ends, and a possessive loop loses the match.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe).
'''
BLOCKS=[
 dict(c='Two overlapping successors of `b`, both new in one link.', p='(z)(?:b(?:[ac]|[ab]b))+d', f='', po=1, s=['zbabd','zbad','zbabbabd','zbab']),
 dict(c='The same under a counted loop.', p='(z)(?:b(?:[ac]|[ab]b)){1,3}d', f='', po=1, s=['zbabd','zbcbabd','zbabbabbabd','zbabbabbabbabd']),
 dict(c='A nest: the ambiguity is in the inner loop, so the outer one is ambiguous too.', p='(z)(?:x(?:b(?:[ac]|[ab]b))+)+d', f='', po=1, s=['zxbabd','zxbabxbabd','zxbad']),
]
