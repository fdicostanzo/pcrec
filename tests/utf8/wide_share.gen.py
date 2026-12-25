HEAD='''# tests/utf8/wide_share.rxt -- K260 (lane rangemem): the encoding lowering
# gives classes with EQUAL sets one byte tree. These patterns write wide
# classes more than once, equal and different (as many ranges, other members),
# through every spelling that makes a set: a literal, a negation, `(?i)`,
# `(*UCP)`, a property; and at the places that read the tree: a repeat, a
# capture, both lookaround directions, an alternation. A class that got
# another set's tree answers wrongly here (sabotage S5451).
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 at PCRE2_UTF (tests/lib/
# p2gen.py over p2probe); python's `re` reads these as Latin-1 and is no oracle.
'''
U='unicode-props'
BLOCKS=[]
def b(c, p, s, **k):
    for eng in (None, 'vm'):
        d=dict(c=c, p=p, po=1, e='utf8', s=s, **k)
        if eng: d['eng']=eng
        BLOCKS.append(d)
b('Two literals of one range each.', '\\x{e9}\\x{df}', ['éß','éé','ßß','ßé'])
b('Equal, different, equal.', '[éà][ñö][éà]', ['éñà','éñö','ñéà','àöé'])
b('A set and its complement.', '[é][^é][é]', ['éàé','ééé','éaé'])
b('Two properties and one again.', '\\p{Lu}\\p{Ll}\\p{Lu}', ['ÉéÀ','éÉà','ÉÉÉ'], f=U)
b('A property and its complement.', '\\p{L}\\P{L}\\p{L}', ['é1é','ééé','1é1','é€é'], f=U)
b('A caseless letter beside the same letter in one case.', '(?i:é)é(?i:é)', ['ÉéÉ','ÉÉÉ','ééé'], f='modifiers')
b('(*UCP) word and digit sets.', '(*UCP)\\w\\d\\w\\D', ['é1é-','ééé-','é٣é-','é1é1'], f='classes,ucp')
b('The same set in a repeat, a capture and bare.', '[α-ω]+([α-ω])x[α-ω]', ['αβγxδ','αxβ','αβxΑ'])
b('A lookbehind and the consumed class of one set.', '(?<=[éà])[éà](?=[éà])', ['éàé','xàé','éàx'], f='lookaround')
b('A lookbehind of another set.', '(?<=[ñö])[éà](?![éà])', ['ñà','éà','ñàé'], f='lookaround')
b('Branches that begin with equal and different sets.', '(?:[éà]1|[ñö]2|[éà]3)', ['à3','ñ2','é2','ö1'])
