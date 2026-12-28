"""K275's patterns, for tests/lib/p2gen.py (python3 -I tests/lib/p2gen.py THIS > FILE.rxt; expectations from libpcre2)."""
HEAD = """# A LOOKAROUND UNDER A QUANTIFIER WITH NO UPPER LIMIT (K275; lane hunt1, 2026-12-27).
# PCRE2 reads `{m,}` on an assertion as `{m,m+1}` (its manual, "Assertions": "{3,} is treated as {3,4}"), so `+`
# allows a second pass, and a second pass can set a group the first did not. pcrec makes no pass after an empty one.
"""
F = 'all'
def b(c, p, *s): return dict(c=c, p=p, f=F, s=list(s))
BLOCKS = [
 b('the second pass reads the group the first one set', r'^(?=(b\1*))+\1$', 'bbbb', 'bb', 'b'),
 b('the same, only the group shows it', r'(?=(b\1*))+', 'bb', 'bbbb'),
 b('lazy', r'^(?=(b\1*))+?\1$', 'bbbb', 'bb'),
 b('{3,} is {3,4}', r'^(?=(b\1*)){3,}\1$', 'bbbb'),
 b('{2,} is {2,3}: right today', r'^(?=(b\1*)){2,}\1$', 'bbbb'),
 b('bounded: right today', r'^(?=(b\1*)){1,2}\1$', 'bbbb'),
 b('`*` is {0,1}: right today', r'^(?=(b\1*))*\1$', 'bbbb', 'bb'),
 b('two groups, each set by its own pass', r'^(?=(?:(\2a)|(a)))+\1', 'aa', 'a'),
 b('a lookahead that can be tried again: no group reads another', r'^(?*(a)|(aa))+\1\2$', 'aaa', 'aa'),
 b('the same bounded: right today', r'^(?*(a)|(aa)){1,2}\1\2$', 'aaa', 'aa'),
]
