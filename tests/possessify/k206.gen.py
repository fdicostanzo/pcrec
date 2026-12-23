HEAD='''# tests/possessify/k206.rxt -- K206 (lane possquad): a link of the position
# automaton reads the successors as one union (`gk_link`,
# src/opt/possessify.c), so two successors that overlap EACH OTHER must still
# be seen as a conflict. In each block `b` is followed by `a` and by `[ab]b`,
# one iteration has two ends, and a possessive loop loses the match. The blocks
# after them have a gate behind `a+` that lets the next `a` through: each one
# loses the match when the pass drops that gate from the list it carries.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe).
'''
BLOCKS=[
 dict(c='Two overlapping successors of `b`, both new in one link.', p='(z)(?:b(?:[ac]|[ab]b))+d', f='', po=1, s=['zbabd','zbad','zbabbabd','zbab']),
 dict(c='The same under a counted loop.', p='(z)(?:b(?:[ac]|[ab]b)){1,3}d', f='', po=1, s=['zbabd','zbcbabd','zbabbabbabd','zbabbabbabbabd']),
 dict(c='A nest: the ambiguity is in the inner loop, so the outer one is ambiguous too.', p='(z)(?:x(?:b(?:[ac]|[ab]b))+)+d', f='', po=1, s=['zxbabd','zxbabxbabd','zxbad']),
 dict(c='The overlap is with what `a` had already: the back edge of `a+?` and its exit are two links.', p='(z)(?:ba+?a)+c', f='', po=1, s=['zbaaac','zbaac','zbaabaaac','zbac']),
 dict(c='The same with an alternation in the inner loop.', p='(z)(?:b(?:a|c)+a)+c', f='', po=1, s=['zbaac','zbacac','zbcabaac','zbac']),
 dict(c='A gate no left character changes, in front of the byte it lets through.', p='(z)a+(?=a)a', f='assertions,lookaround', po=1, s=['zaaa','zaa','za']),
 dict(c='The same as one branch of two.', p='(z)a+(?:(?=a)|b)a', f='assertions,lookaround', po=1, s=['zaaa','zaba','zaa','za']),
 dict(c='Two gates with one set and different functions: both are in the list.', p='(z)a+(?:\\B|\\b)a', f='assertions', po=1, s=['zaaa','zaa','za']),
 dict(c='A list of two gates joined with a list of one.', p='(z)a+(?:(\\b|(?<=[bx]))|\\B)a', f='assertions,lookaround', po=1, s=['zaaa','zaa','za']),
 dict(c='Two lists of the same two gates, joined in the two orders: what the first join marked is not in the second list.', p='b+(?:\\B|(?<=x))b|(z)a+(?:(?<=x)|\\B)a', f='assertions,lookaround', po=1, s=['zaaa','zaa','za','bbb','bb']),
 dict(c='A body of exactly 256 positions, the most the automaton holds: the `b` whose two successors overlap is the last position (r302 F2b).', p='(z)(?:b(?:[ac]|[ab]b|'+'x'*252+'))+d', f='', po=1, s=['zbabd','zbad','zbab']),
 dict(c='A lookbehind whose set starts past the first of the loop\'s characters: `,` is outside it and `a` inside (r302 F2c).', p='(z)[,a]+(?<=a),', f='assertions,lookaround', po=1, s=['za,','zaa,,','z,,']),
 dict(c='The same with one class of two letters.', p='(z)[ab]+(?<=[b])a', f='assertions,lookaround', po=1, s=['zaba','zbaba','zaa']),
]
