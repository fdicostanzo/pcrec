"""Spec of words.rxt: python3 -I tests/lib/p2gen.py tests/shown/words.gen.py > tests/shown/words.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = "# Word boundaries and \\w runs.\n# Patterns shown to the owner (tests/shown/CLAUDE.md). Generated from the .gen.py beside this file;\n# every expectation is libpcre2 10.46's.\n"
ROWS = [
    (r'\b\d*eee\W', '12eee!', 'x12eee! 12eeex', {'more': ['z' * 3000 + ' 7eee. ' + 'e' * 200]}),
    (r'\b\w{2}ooooo\w{3}', 'abooooocde', 'abooooocd', {'more': ['oooo ' * 600 + 'xyooooozzz']}),
    (r'\b\w+oo\b', 'igloo', 'oops boot', {'more': ['boot ' * 600 + 'kangaroo']}),
    (r'\b(\d{4})\b', '2026', '20261 a2026'),
    (r'(*UCP)\bfoo', 'foo', 'xfoo afoo _foo', {'more': ['éfoo xfoo'], 'mg': ['éfoo foo -foo']}),
    (r'(?:^|\s)foo', ' foo', 'xfoo', {'pre': 'a'}),
    (r'(?:^|b)[a-c]+\d', 'bac7', 'xac7', {'pre': '-', 'more': ['ac7x', 'ac7']}),
    (r'\bkey=[a-z]+[^#]*d\b', 'key=ab the end', 'xkey=abd key=a#d',
     {'more': ['x ' * 900 + 'key=abc ' + 'q ' * 600 + 'd', 'key=abc ' + 'd' * 1500 + '#', 'key=a#' + 'd ' * 800]}),
    (r'(\w+)ing', 'singing', 'ing s ng'),
    (r'((?:\w+ )+)the', 'over there the', 'the'),
    (r'(\w+?)ed\b', 'walked', 'edge ed'),
    (r'\w+', 'héllo_1', '€ 😀 !!', {'po': 1}),
    (r'\w+=', 'k_1=', 'k = €='),
    # 2026-12-27; a tuple is (start offset, text)
    (r'[[:xdigit:]](?!\w)', 'f', 'fg ag', {'po': 1, 'more': ['abc', 'a_ 9', (2, 'abc!'), (2, 'a! bg')]}),
    (r'[A-Za-z0-9]\b', 'z', 'a_ b_', {'po': 1, 'more': ['ab cd', 'aé', (1, 'ab'), (2, 'ab'), (1, 'a_b'), (1, 'a b_')]}),
    (r'\W', '!', 'abc_1', {'po': 1, 'more': ['a b', (1, '!a'), (1, '!a!'), (2, 'a_ b')]}),
]
BLOCKS = blocks(ROWS, 'all')
