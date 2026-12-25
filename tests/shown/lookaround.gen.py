"""Spec of lookaround.rxt: python3 -I tests/lib/p2gen.py tests/shown/lookaround.gen.py > tests/shown/lookaround.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = "# Lookaround, \\K and recursion.\n# Patterns shown to the owner (tests/shown/CLAUDE.md). Generated from the .gen.py beside this file;\n# every expectation is libpcre2 10.46's.\n"
ROWS = [
    (r'\d\K\d', '42', '4 2 4', {'mg': ['1234567']}),
    (r'(?<=\d)\d', '42', '4 2 a4', {'mg': ['1234567']}),
    (r'(?<=[gG])[jkq]t', 'Gkt', 'akt gxt'),
    (r'(?:(?<=q)|(?<=v))[QXZ]on[dD]', 'vXonD', 'aXonD qXon'),
    (r'(?<p>\((?:[^()]|(?&p))*\))', '(a(é€)(😀))', '(a(b', {'mg': ['()(())((']}),
    # short subjects only; the 30-`a` subject is tests/known_fail/req_lookahead_byte.rxt ([REQ-LOOKAHEAD-BYTE])
    (r'(?=([a-z]+)+@)a', 'aaaa@', 'aaaa', {'sep': ' '}),
    (r'^(?=([a-z]+)+@)a', 'aaaa@', 'aaaaaaaa', {'pre': ''}),
]
BLOCKS = blocks(ROWS, 'all')
