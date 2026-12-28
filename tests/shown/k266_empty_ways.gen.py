"""Spec of k266_empty_ways.rxt: python3 -I tests/lib/p2gen.py tests/shown/k266_empty_ways.gen.py > tests/shown/k266_empty_ways.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = "# K266 (docs/dev/known_issues.md, fixed): a loop body that passes a place empty in two ways, one of them\n# setting a group, was made possessive though a later reference tells the ways apart. The answers here are\n# libpcre2 10.46's.\n"
ROWS = [
    (r'(?:b(?:|())k){2}\1', 'bkbk', 'bkb k', {'more': ['bk', 'bkbkbk', (1, 'bkbkbk'), (2, 'bkbkbk')]}),
    (r'(?:b()??k){2}\1', 'bkbk', 'bkb k', {'more': ['bk', 'bkbkbk', (1, 'bkbkbk'), (2, 'bkbkbk')]}),
    (r'(?:b(?:|())k)+c\1', 'bkbkc', 'bkbk', {'more': ['bkc', 'bkbkbkc', (1, 'bkbkbkc'), (2, 'bkbkc')]}),
]
BLOCKS = blocks(ROWS, 'all')
