"""Spec of non_ascii.rxt: python3 -I tests/lib/p2gen.py tests/shown/non_ascii.gen.py > tests/shown/non_ascii.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = "# Non-ASCII literals and classes (in byte mode a class is over the bytes).\n# Patterns shown to the owner (tests/shown/CLAUDE.md). Generated from the .gen.py beside this file;\n# every expectation is libpcre2 10.46's.\n"
ROWS = [
    (r'[à-ö]+@', 'éáô@', 'éáô #@ abc@'),
    (r'[éèê]{3}', 'éèê', 'é e é', {'more': ['éè e']}),
    (r'@.{2,30}[à-ö]{0,8}\z', '@ab€😀éö', '@a', {'post': '', 'f': 'all'}),
    # 2026-12-27; a tuple is (start offset, text). In byte mode {3,40} repeats é's last byte only.
    (r'é{3,40}@', 'ééé@', 'éé@', {'b': '\xc3\xa9\xa9\xa9@', 'more': ['é' * 41 + '@', (2, 'éééé@'), (2, 'ééé@')]}),
]
BLOCKS = blocks(ROWS, None)
