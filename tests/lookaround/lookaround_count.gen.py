HEAD='''# tests/lookaround/lookaround_count.rxt -- K275: PCRE2 turns an unlimited
# maximum on a lookaround into minimum + 1 (pcre2pattern, "Assertions"), so a
# later pass can read what an earlier one captured. The rule holds for the
# assertion itself, never for a group around it.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe). Regenerate: tests/lib/p2gen.py tests/lookaround/lookaround_count.gen.py
'''
F='lookaround,backrefs,atomic-groups,assertions,modifiers,quoting'
S=['', 'b', 'bb', 'bbb', 'bbbb', 'bbbbbbbb', 'abbbb']
def B(c, p, s=S, **kw):
    return dict(c=c, p=p, f=F, s=s, **kw)
def both(c, p, s=S):
    return [B(c, p, s), B('', p, s, e='utf8')]
BLOCKS=[]
# the later pass reads the earlier capture: must change
for c, p in [
    ('+ is {1,2}', r'^(?=(b\1*))+\1$'),
    ('{1,} is {1,2}', r'^(?=(b\1*)){1,}\1$'),
    ('{2,} is {2,3}', r'^(?=(b\1*)){2,}\1$'),
    ('lazy', r'^(?=(b\1*))+?\1$'),
    ('possessive', r'^(?=(b\1*))++\1$'),
    ('lazy brace', r'^(?=(b\1*)){1,}?\1$'),
    ('the alpha spelling', r'^(*pla:(b\1*))+\1$'),
    ('the long alpha spelling', r'^(*positive_lookahead:(b\1*))+\1$'),
    ('non-atomic', r'^(?*(b\1*))+\1$'),
    ('non-atomic alpha', r'^(*napla:(b\1*))+\1$'),
    ('lookbehind around a lookahead', r'^(?<=(?=(b\1*)))+\1$'),
    ('alpha lookbehind', r'^(*plb:(?=(b\1*)))+\1$'),
    ('non-atomic lookbehind', r'^(?<*(?=(b\1*)))+\1$'),
    ('the lookaround inside a capture', r'^((?=(b\2*))+)\2$'),
    ('two in a row', r'^(?=(b\1*))+(?=(c\2*))+\1'),
    ('spaces under x', r'(?x)^(?=(b\1*)) + \1$'),
    ('an empty quote between', r'^(?=(b\1*))\Q\E+\1$'),
    ('a scoped option group inside', r'^(?=(?i:(b\1*)))+\1$'),
]:
    BLOCKS += both(c, p, S + ['bbbbc', 'bc'])
# `*` is {0,1}: greedy takes the one pass
BLOCKS += both('* is {0,1}', r'^(?=(b\1*))*\1$')
# must not change: a group around the assertion is not one
for c, p in [
    ('a plain group', r'^(?:(?=(b\1*)))+\1$'),
    ('a capture group', r'^((?=(b\2*)))+\2$'),
    ('an atomic group', r'^(?>(?=(b\1*)))+\1$'),
    ('an option group', r'^(?i:(?=(b\1*)))+\1$'),
    ('a bounded count', r'^(?=(b\1*)){1,2}\1$'),
    ('a fixed count', r'^(?=(b\1*)){3}\1$'),
    ('no capture read', r'^(?=b)+b+$'),
]:
    BLOCKS += both(c, p)
# negative lookarounds and one-character lookbehinds (nothing to capture)
for c, p in [
    ('negative ahead', r'(?!b)+a'),
    ('negative ahead, brace', r'(?!a(b)){2,}ab'),
    ('negative behind', r'(?<!b)+a'),
    ('negative alpha', r'(*nlb:b){1,}a'),
    ('one-character lookbehind', r'(?<=b)+a'),
    ('one-character lookbehind, star', r'(?<=b)*a'),
    ('lookbehind backreference', r'^(a)(?<=\1)+a$'),
]:
    BLOCKS += both(c, p, ['', 'a', 'ab', 'ba', 'bba', 'aa', 'aab'])
# the rule hunt's own shapes (lane hunt1, and the three-pass form shown to the owner)
for c, p in [
    ('only the group shows the second pass', r'(?=(b\1*))+'),
    ('{2,} unanchored: three passes', r'(?=(b\1*)){2,}'),
    ('{3,} is {3,4}', r'^(?=(b\1*)){3,}\1$'),
    ('two groups, each set by its own pass', r'^(?=(?:(\2a)|(a)))+\1'),
    ('non-atomic, no group reads another', r'^(?*(a)|(aa))+\1\2$'),
    ('the same bounded', r'^(?*(a)|(aa)){1,2}\1\2$'),
]:
    BLOCKS += both(c, p, S + ['a', 'aa', 'aaa', 'aaaa'])
