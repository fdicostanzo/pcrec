"""Spec of recent_shapes.rxt: python3 -I tests/lib/p2gen.py tests/shown/recent_shapes.gen.py > tests/shown/recent_shapes.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = ("# Patterns shown to the owner on 2026-12-27/28 and held by no other file (tests/shown/CLAUDE.md; lane shown6).\n"
        "# Generated from the .gen.py beside this file; every expectation is libpcre2 10.46's, asked through the\n"
        "# interpreter (p2probe never JIT-compiles: U33).\n")

# `po`: python re lacks the construct, or its \w differs on the multi-byte characters shown_spec puts beside a fragment.
PO = {'po': 1}
BARE = {'po': 1, 'pre': '', 'post': ''}
# a tuple in `more` is (start offset, text)
ROWS = [
    (r'(?:^|x)\p{Lu}{1,34}\p{N}*,', 'xAB12,', 'xab12,',
     dict(PO, more=['AB,', 'A1,', 'yAB,', 'xA12', 'x,', 'x' + 'A' * 34 + ',', 'x' + 'A' * 35 + ',', 'A' * 34 + '1,',
                    'x\u00c9\u0394\u0661,', (1, 'AB,'), (1, 'xAB,')])),
    (r'<(\w+)>', '<em>', '<>', dict(PO, more=['<a', 'a>', '<a b>', '<<a>>', '<a><b>', (1, '<a><b>')])),
    (r'"[^"]*"', '"ab c"', '"ab', {'more': ['""', '"', 'a"b"c"d', '"\n"', '"\u00e9"', (1, '"a"b"')]}),
    (r'(\w+)=(\w+)', 'key=val', 'key= val', dict(PO, more=['a=b=c', '=b', 'a=', 'a==b', 'x a1=_2;', (1, 'ab=c')])),
    (r'(\1.*|\w){3,}+', 'aac', 'aa', dict(BARE, more=['abc', 'aaaaaa', 'ab', 'a b c', 'abab', ' abc', (1, 'aaac')])),
    (r'((\2.|\w){3,}+)', 'aac', 'aa', dict(BARE, more=['abc', 'aaaaaa', 'ab', 'a b c', 'abab', ' abc', (1, 'aaac')])),
    # no text matches this one: \3 is unset until group 3 ends, and group 3 recurses into the group that needs it
    (r'\w{2,3}((?:((?:\3))|(\w(?1)))+)[^a](?:\2)', 'abcd!', 'abc',
     dict(BARE, more=['abb', 'abbb', 'abcbb', 'aaaaaa', 'ab', 'abcc c', 'abcdab', 'xx a', (1, 'abcd!')])),
    (r'(ab){3,7}', 'ababab', 'abab', {'more': ['ab' * 7, 'ab' * 8, 'ab' * 2 + 'a', 'ababaab', 'xababababx', (1, 'ab' * 4)]}),
    (r'(?:^|x)foo', 'foo', 'afoo', {'more': ['xfoo', 'yfoo', 'yxfoo', '\nfoo', 'fofoo', 'xxfoo foo', 'fo', (1, 'foo'), (1, 'xfoo'), (3, 'fooxfoo')]}),
    # no text matches this one: the possessive group takes every x, and an x must follow. 10.46's JIT crashes on it (U33)
    (r'(?!.xx.{2,3})((?:\1)?x{1,}){2,}+x\w\wxxxx\z', 'xxxabxxxx', 'xxab',
     dict(BARE, more=['xxxxxxxxx', 'xxxxabxxxx', 'xabxxxx', 'abxxxabxxxx', 'xx', (4, 'abcdxxxabxxxx')])),
]
BLOCKS = blocks(ROWS, 'all')
