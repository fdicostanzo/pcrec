"""Spec of k266_empty_ways.rxt: python3 -I tests/lib/p2gen.py tests/known_fail/k266_empty_ways.gen.py > tests/known_fail/k266_empty_ways.rxt"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'shown'))
from shown_spec import blocks  # noqa: E402

HEAD = "# K266 (docs/dev/known_issues.md): a loop body that passes a place empty in two ways, one of them setting a\n# group, is made possessive though a later reference tells the ways apart. The answers here are libpcre2 10.46's\n# (the right ones). The K266 fix moves this file and its .gen.py to tests/shown/.\n"
ROWS = [
    (r'(?:b(?:|())k){2}\1', 'bkbk', 'bkb k', {'more': ['bk', 'bkbkbk', (1, 'bkbkbk'), (2, 'bkbkbk')]}),
    (r'(?:b()??k){2}\1', 'bkbk', 'bkb k', {'more': ['bk', 'bkbkbk', (1, 'bkbkbk'), (2, 'bkbkbk')]}),
    (r'(?:b(?:|())k)+c\1', 'bkbkc', 'bkbk', {'more': ['bkc', 'bkbkbkc', (1, 'bkbkbkc'), (2, 'bkbkc')]}),
]
BLOCKS = blocks(ROWS, 'all')
