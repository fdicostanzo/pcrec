"""Spec of long_text.rxt: python3 -I tests/lib/p2gen.py tests/shown/long_text.gen.py > tests/shown/long_text.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = "# Long texts and traps (runs, anchors and required bytes).\n# Patterns shown to the owner (tests/shown/CLAUDE.md). Generated from the .gen.py beside this file;\n# every expectation is libpcre2 10.46's.\n"
ROWS = [
    (r'[a-z]{3,40}@', 'abc@', 'ab@ abc', {'more': ['a' * 3000 + ' ' + 'b' * 39 + '@', 'abc ' * 700 + '@']}),
    (r'[a-z]+ [a-z]+', 'ab cd', 'ab  cd', {'more': ['a' * 3000 + ' 1 ' + 'b' * 500 + ' c']}),
    (r'[a-z]+@', 'abc@', 'abc @', {'more': ['a' * 3000 + '!@ x@']}),
    (r'([a-z]+)@', 'abc@', 'abc @', {'more': ['abc ' * 700 + 'z@']}),
    (r'[a-z]+@(?:[a-z]+@)*[a-z]+[ ]', 'a@b@cd ', 'a@b@cd.', {'more': ['ab@' * 800 + '!x@y ', 'ab@' * 800]}),
    (r'(?:^|,)a.*zz', ',abzz', ',abz z', {'pre': 'q', 'more': ['x,' * 900 + 'a' + 'z ' * 900 + 'zz', 'abc' + ' z' * 1500]}),
    (r'\d{16}', '1234567890123456', '123456789012345 6', {'more': ['123456789012345 ' * 200 + '9' * 16]}),
    (r'(?:^|x)[ab]*a[ab]{12}c', 'xbbaabababababac', 'xabababababc',
     {'more': ['x' + 'ab' * 1500 + 'c', 'ab' * 1500 + ' x' + 'ba' * 20 + 'abbbbbbbbbbbbc', 'ab' * 1500]}),
    (r'(?i)error: .+', 'ERROR: é€😀 disk', 'error:x errors: 1', {'more': ['info: ok\n' * 250 + 'Error: late\ntail', 'error: \n' * 100]}),
]
BLOCKS = blocks(ROWS, None)
