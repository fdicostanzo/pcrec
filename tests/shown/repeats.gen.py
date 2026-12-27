"""Spec of repeats.rxt: python3 -I tests/lib/p2gen.py tests/shown/repeats.gen.py > tests/shown/repeats.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = "# Repeats, line ends and required bytes: the patterns shown to the owner on 2026-12-26 and 12-27, with\n# the repeating text each was shown with (tests/shown/CLAUDE.md). Generated from the .gen.py beside this\n# file; every expectation is libpcre2 10.46's.\n"
# `po`: python re's \s and \w differ from PCRE2's on the multi-byte characters shown_spec puts beside a fragment.
PO = {'po': 1}
NEWLINES = '\n' * 2000
MANY_Q = 'xqa;' + 'q' * 2000
ROWS = [
    # shown with a repeating text
    (r'(?:^|\n)\s*(?:\n|$)', '\n \t\n', 'a \t b', dict(PO, more=[NEWLINES])),
    (r'(?:^|\s)\w+\s[0-9](?:$|\s)', 'ab 7', 'ab 77', dict(PO)),
    (r'(?:^|x|yy)ERR\p{L}+\.\.(?m:$)', 'yyERRabc..', 'yERRabc..',
     dict(PO, post='', more=['aé' * 1000, 'xERR' + 'aé' * 500 + '..\nmore', 'ERR' + 'aé' * 500 + '.'])),
    (r'(?>^|/)([^,]*+)@(?!\w)', '/ab@', '/ab@c',
     dict(PO, c='never matches: the possessive [^,]*+ eats every @, so the matching fragment is n too')),
    (r'(?:^|x)q[^;]*;(?:$|\s)', 'xqa;', 'xqa;a', {'po': 1, 'more': [MANY_Q, MANY_Q + ';']}),
    (r'(?:^|x)q[^;]*;(?=;)', 'xqa;;', 'xqa;a', {'more': [MANY_Q, MANY_Q + ';;']}),
    (r'(?:^|\W).*=\d(?:$|\s)', 'a=1', 'a=12', dict(PO, more=['=a=a=a=7', '=a' * 1000 + '=1'], mg=['=a' * 1000 + '=1'])),
    (r'\n\s*(?:\n|$)', '\n \t\n', '\n a', dict(PO, more=[NEWLINES])),
    (r'[a-z]*;', 'ab;', 'ab:', {'more': ['x' * 2000]}),
    # the rest of the list
    (r'x|\s*$', 'x', 'y  z',
     dict(PO, more=['y  \n', '   '], c='no near miss exists: the empty match at the end of any text')),
    (r'.*=\d(?:$|\s)', 'k=5', 'k=55', dict(PO)),
    (r'q[^;]*;(?=;)', 'qab;;', 'qab;x', {}),
    (r'\w+\s[0-9](?:$|\s)', 'ab 7', 'ab 77', dict(PO)),
    (r'et(\d+)y', 'et12y', 'eT12y', {}),
    (r'e[tT](\d+)y', 'eT12y', 'ex12y', {}),
    (r'q(?i:t)(\d+)y', 'qT12y', 'Qt12y', {}),
    (r'(?i:t)(\d+)y', 'T12y', 't y', {}),
    (r'e(\d+)y', 'e12y', 'e12', {}),
    (r'e(?i:t)(\d+)', 'eT34', 'et x', {}),
    (r'(\w+)@(\w+)', 'ab@cd', 'ab@ cd', dict(PO)),
    (r'[A-Za-z0-9]{3}x', 'a1Bx', 'a1 x', {}),
    (r'[aeiou0-9_]{2}[A-Z]', 'a_Q', 'abQ', {}),
]
BLOCKS = blocks(ROWS, 'all')
for b in BLOCKS:
    # x|\s*$ matches empty at every end: p2gen counts no empty match under utf8.
    if b['p'] == r'x|\s*$' and b['e'] == 'utf8':
        b['mg'] = []
