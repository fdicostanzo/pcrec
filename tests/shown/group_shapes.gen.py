"""Spec of group_shapes.rxt: python3 -I tests/lib/p2gen.py tests/shown/group_shapes.gen.py > tests/shown/group_shapes.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = ("# Patterns shown to the owner on 2026-12-29 and held by no other file (tests/shown/CLAUDE.md): groups that move,\n"
        "# groups inside a lookahead, optional lookbehinds. Generated from the .gen.py beside this file; libpcre2's answers.\n")

PO = {'po': 1}
BARE = {'po': 1, 'pre': '', 'post': ''}
END = {'post': ''}
EMPTY = {'empty': 1}
ROWS = [
    (r'a{1,4}', 'aaa', 'b', {'more': ['aaaaa', 'aaaaaaaaa', (2, 'aaaa')]}),
    (r'a{1,4}$', 'aaa', 'aab', dict(END, more=['aaaaaa', 'aa\n', 'aa\n\n', (3, 'aaaaaa')])),
    (r'(?:|(?<=aaa))a{1,4}$', 'aaa', 'aab', dict(END, more=['aaaaaa', 'baaaaaaa', (3, 'aaaaaa')])),
    (r'(?<=aaa)?a{1,4}$', 'aaa', 'aab', dict(END, more=['aaaaaa', 'baaaaaaa', (3, 'aaaaaa')])),
    (r'(?<=aaa)?', '', 'a', dict(EMPTY, more=['aaa', 'aaaa'])),
    (r'(?:(?=)|)', '', 'a', dict(EMPTY, more=['ab'])),
    (r'(?:\b)+', 'ab', '--', dict(PO, empty=1, more=['a b'])),
    (r'(\d{4})-(\d{2})', '2026-12', '2026-1', dict(PO, more=['12026-12', '2026-123'])),
    (r'(\d{4})-(\d\d)', '2026-12', '2026-1', dict(PO, more=['12026-12', '2026-123'])),
    (r'a(?=\w*z)', 'abcz', 'abc', dict(PO, more=['a bz', 'aaz', 'aab aaz'])),
    (r'(\S+)', 'ab,c', ' \t\n', dict(PO, more=['  a b'])),
    (r'([^"]*)', 'ab', '"', dict(EMPTY, more=['a"b', '""'])),
    (r'(.*)', 'ab', '\n', dict(EMPTY, more=['a\nb'])),
    (r'(.+)', 'ab', '\n', {'more': ['a\nb', '\nb']}),
    (r'(.*?)', 'ab', '\n', dict(EMPTY, more=['a\nb'])),
    (r'(k*)', 'kk', 'a', dict(EMPTY, more=['akk'])),
    (r'X+', 'XX', 'x', {}),
    (r'((((?:.){1,3})))((?:(?:a)*|.)(?:ba|a))(?:(?:b|b)|a)ab', 'aaaaaab', 'aaab',
     dict(BARE, more=['aaaaaaaaaabcb', 'aaaaaaaabab', 'xbabab', 'xyzbabab', (1, 'aaaaaaab')])),
    # groups inside a lookahead: they overlap the match, or lie past its end
    (r'(?=(\w+))(\w)', 'abc', '--', dict(PO, more=['a', 'ab cd'])),
    (r'(?=(\w+)=)(\w)(\w*)=(\d+)', 'key=12', 'key=x', dict(PO, more=['a=1', 'a=b=2', '=1'])),
    (r'(?=(a+))(a|b)+', 'aabab', 'bb', {'more': ['baab', 'ab']}),
    (r'(?:(?=(\w+=))|)(\w+)', 'key=v', '==', dict(PO, more=['key', 'a b=', (1, 'ab=')])),
    (r'(?=.*(\d+))(\w+)', 'ab12', 'ab', dict(PO, more=['ab 7', '1\na', 'a1b22c'])),
    (r'(?!(a)b)(\w+)', 'ac', '--', dict(PO, more=['ab', 'abab', 'aab'])),
    (r'(?=(a|ab))(\w+)c', 'abc', 'ab', dict(PO, more=['ac', 'bac', 'abcc'])),
    (r'(\w+)(?=(\d+))', 'ab12', 'ab', dict(PO, more=['1', '12', 'a1b'])),
    (r'(?:(a+)(?=bc)|(a+))', 'aabc', 'b', {'more': ['aab', 'aabaabc']}),
    (r'(?:(?<=fo)(a+)|(a+))', 'foaa', 'fo', {'more': ['aa', 'fa', 'afoa', (2, 'foa')]}),
    (r'[A-Z]{2}', 'AB', 'Ab', {'more': ['aABC']}),
    (r'\b[A-Z]', 'Ab', 'aB', dict(PO, more=['a B', '_B'])),
    (r'[aeiou]', 'e', 'xyz', {}),
    (r'[aeiou]\d', 'a1', 'b1', dict(PO, more=['aa1', 'a 1'])),
    (r'\d\d:\d\d', '12:34', '12:3', dict(PO, more=['112:345'])),
    (r'\s\d', ' 7', '7', dict(PO, more=['a7', '\n7'])),
    (r'[a-z]+ing', 'sing', 'ing', {'more': ['inging', 'sin', 'singin']}),
    (r'^(.+)\W(.+)..$', 'ab,cdef', 'ab,cd', dict(BARE, more=['a,b,cde', 'a b c d e', 'abcdef', 'a,bcd\n'])),
    (r'(a|b)*a(?:a|b){9}', 'abbbbbbbbb', 'bbbbbbbbbb', {'more': ['ababababababab', 'aabbbbbbbb', 'bbabbbbbbbbbbb']}),
    # the family written `(a*)(b*)...`, held at four letters
    (r'(a*)(b*)(c*)(d*)', 'aabbd', 'x', dict(EMPTY, more=['abcd', 'dcba'])),
]
BLOCKS = blocks(ROWS, 'all')
