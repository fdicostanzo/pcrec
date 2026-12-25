"""Spec of fields.rxt: python3 -I tests/lib/p2gen.py tests/shown/fields.gen.py > tests/shown/fields.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = "# Field extraction.\n# Patterns shown to the owner (tests/shown/CLAUDE.md). Generated from the .gen.py beside this file;\n# every expectation is libpcre2 10.46's.\n"
ROWS = [
    (r'(\w+)=(\d+)', 'key_1=42', 'key= 42 =7'),
    (r'(\d{4})-(\d{2})-(\d{2})', '2026-12-25', '2026-1-25'),
    (r'id=(\d+)', 'id=901', 'id=x ID=1'),
    (r'\[(\d\d)/(\w{3})/(\d{4})', '[25/Dec/2026', '[5/Dec/2026'),
    (r'(\d+)-x', '123-x', '123-y -x'),
    (r'^(\d+)$', '123456', '12a', {'pre': '', 'post': '', 'more': ['12\n']}),
]
BLOCKS = blocks(ROWS, None)
