"""Spec of literals_alt.rxt: python3 -I tests/lib/p2gen.py tests/shown/literals_alt.gen.py > tests/shown/literals_alt.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = "# Literals, alternations and small captures.\n# Patterns shown to the owner (tests/shown/CLAUDE.md). Generated from the .gen.py beside this file;\n# every expectation is libpcre2 10.46's.\n"
ROWS = [
    (r'foo(bar)', 'foobar', 'fooba'),
    (r'foo|bar', 'bar', 'fob ba'),
    (r'(?:a|ab)c', 'abc', 'ab a b c'),
    (r'aa|bb|cc', 'bb', 'abcabc'),
    (r'true=true|false=false', 'false=false', 'true=false'),
    (r'(cat)', 'cat', 'ca t cot'),
    (r'(xyzzy)', 'xyzzy', 'xyzz y'),
    (r'(a|ab)(c|bcd)?(d*)', 'abcd', 'zzz', {'more': ['a', 'abc', 'abd']}),  # groups 2, 3 unset or empty
    (r'(a)b(c|d)?', 'abd', 'ac', {'more': ['ab', '-- ab --']}),  # group 2 unset
    (r'"(GET) ', '"GET ', '"GET/ GET '),
    (r'"([^"]*)"', '"é€😀 x"', '"open', {'mg': ['"" "a" "b']}),
    (r'([^a-z ])', 'é', 'abc def', {'sep': ' ', 'more': ['abc é def', 'abc def+ghi']}),
    (r'([+-])\d', '-7', '- 7 +x'),
    (r'([aeiou])[bcdfg][hjklm]...', 'abhxyz', 'abhxy'),
    # 2026-12-27; a tuple is (start offset, text)
    (r'foo\d+', 'foo42', 'foo x1', {'more': ['fo0 foofoo7', (1, 'foo1 foo2'), (1, 'foo1')]}),
    (r'[^a-z ]', 'é', 'abc def', {'sep': ' ', 'more': ['abc é def', 'abc def+', (2, 'aQ bQ'), (2, 'aQ b')]}),
]
BLOCKS = blocks(ROWS, None)
