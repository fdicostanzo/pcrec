"""Spec of backrefs.rxt: python3 -I tests/lib/p2gen.py tests/shown/backrefs.gen.py > tests/shown/backrefs.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = "# Backreferences.\n# Patterns shown to the owner (tests/shown/CLAUDE.md). Generated from the .gen.py beside this file;\n# every expectation is libpcre2 10.46's.\n"
ROWS = [
    (r'([a-z]+)[0-9]\1', 'abc7abc', 'abc7abd'),
    (r'([a-z])[a-z]*\1[0-9]', 'xyzx4', 'xyz4'),
    (r'(\bfoo)\1', 'foofoo', 'xfoofoo foo foo'),
    (r'(\w+)\s+\1', 'the  the', 'the thn', {'more': ['the then'], 'mg': ['a a b b c c']}),
    (r'(\w+)=\1', 'on=on', 'on=off'),
    (r"""(["']).*?\1""", '"a\'é€"', '"abc\'', {'mg': ["'x' \"y\" ''"]}),
    (r'<(\w+)>[^<]*</\1>', '<b>é 😀</b>', '<b>x</i>'),
    (r'(\w)(?:\1|x)y', 'aay', 'aby', {'more': ['qxy']}),
    (r'([abc])\1', 'bb', 'abcab'),
    (r'(true|false)=\1', 'false=false', 'true=false'),
    (r'(a+)x\1', 'aaxaa', 'aax', {'more': ['a' * 40 + 'x' + 'a' * 40]}),
    # 2026-12-27; a tuple is (start offset, text); the K266 spellings that answer wrong are tests/known_fail/
    (r'(?:b(?:()|)k){2}\1', 'bkbk', 'bkb k', {'more': ['bk', 'bkbkbk', (1, 'bkbkbk'), (2, 'bkbkbk'), (1, 'bkbk')]}),
]
BLOCKS = blocks(ROWS, 'all')
