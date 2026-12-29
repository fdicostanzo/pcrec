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
    # the captures repairs' questions, 2026-12-27 (docs/design/dfa_engine/capture_repairs.md); a group behind a lookbehind
    (r'(?<=foo)(bar|baz)', 'foobar', 'fobar foobac', {'mg': ['foobarfoobazbar']}),
    (r'(?<=id=)(\d+)', 'id=42', 'id 42 id=x', {'mg': ['id=1id=23,4']}),
    # a lookbehind inside a lookbehind
    (r'(?<=(?<!x)aa)b', 'aab', 'xaab ab', {'mg': ['aabxaabaaab']}),
    (r'(?<=(?<=x)aa)b', 'xaab', 'aab yaab xab', {'mg': ['xaabaabxaab']}),
    (r'(?<p>\((?:[^()]|(?&p))*\))', '(a(é€)(😀))', '(a(b', {'mg': ['()(())((']}),
    # short subjects only; the 30-`a` subject is tests/known_fail/req_lookahead_byte.rxt ([REQ-LOOKAHEAD-BYTE])
    (r'(?=([a-z]+)+@)a', 'aaaa@', 'aaaa', {'sep': ' '}),
    (r'^(?=([a-z]+)+@)a', 'aaaa@', 'aaaaaaaa', {'pre': ''}),
    # 2026-12-27; a tuple is (start offset, text)
    (r'^\w+(?<=ab)c', 'xabc', 'abxc', {'po': 1, 'pre': '', 'more': ['abc', ' xabc', (1, 'xabc'), (1, 'abc abc')]}),
    # U29: under UTF, libpcre2 10.46's interpreter lets the nested (?<!x) not see the x before a later start
    # offset; byte mode and the JIT do not, so the utf8 block is asked in byte mode (ASCII around the lookbehind)
    (r'(?<=(?<!x)a\w)éaca', 'aaéaca', ' xaaéaca',
     {'orc': {'enc': 'utf8', 'why': 'U29: libpcre2 UTF interpreter; expectations are its byte mode', 'byte': 1},
      'more': ['abéaca', (4, ' xaaéaca'), (4, ' yaaéaca'), (3, ' xaaéaca')]}),
]
BLOCKS = blocks(ROWS, 'all')
