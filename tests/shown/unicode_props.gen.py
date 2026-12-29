"""Spec of unicode_props.rxt: python3 -I tests/lib/p2gen.py tests/shown/unicode_props.gen.py > tests/shown/unicode_props.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = "# Unicode properties (byte and utf8).\n# Patterns shown to the owner (tests/shown/CLAUDE.md). Generated from the .gen.py beside this file;\n# every expectation is libpcre2 10.46's.\n"
ROWS = [
    (r'\p{L}+@', 'héΩ中𝔸@', 'hé42 @', {'b': 'héÀö@'}),
    (r'\p{L}+[.?!]', 'Ünï𝔸中?', 'word, 12.', {'b': 'Ünïßé?'}),
    (r'\p{L}{7,}', 'éΩ中𝔸abc', 'éΩ中𝔸ab 1', {'b': 'éàçÿabc'}),
    (r'\p{L}{8,}', 'éΩ中𝔸abcd', 'éΩ中𝔸abc 1', {'b': 'éàçÿabcd'}),
    (r'(?:\p{L}+[ ,.]*){3,8}\?', 'où est, 中 𝔸?', 'a b?', {'more': ['two words?'], 'sep': ' 1 ', 'b': 'où est, là?'}),
    (r'\p{L}+[é.]', 'cafΩé', 'caf 12!'),
    (r'\p{L}{2,30}@', 'aé中@', 'a@ 12@', {'b': 'aéÿ@'}),
    (r'\p{Lu}\p{L}+', 'Ωmega中', 'ωmega A 1', {'b': 'Émegaç'}),
    (r'\p{Lu}.{0,14}x', 'Éa€😀 x', 'abc x', {'more': ['é abc x']}),
    (r'(?:\p{Lu}\p{L}{1,20} ){2,4}\d', 'Élan Ωm中 7', 'Élan 7', {'sep': ' - ', 'b': 'Élan Ölm 7'}),
    (r'[^\p{L}]', '€', 'abcXYZ', {'more': ['abcé中𝔸'], 'pre': 'ab', 'post': 'cd', 'sep': 'x'}),
    (r'(\p{L}{4})x', 'éΩ中𝔸x', 'éΩ中x 1x', {'b': 'éàçÿx'}),
    (r'\b\p{L}+\b', 'naïve', '123 456'),
    (r'^\p{L}+', 'Ω中é', '1abc', {'pre': ''}),
    (r'[\p{L}]', 'é', '12 , !?', {'more': ['12 € 😀'], 'sep': ' '}),
    (r'[\p{L}\p{N}]', '中', ' ,; !?', {'more': ['€ 😀 ,;'], 'sep': ' '}),
    # 2026-12-27; a tuple is (start offset, text)
    (r'(\p{Lowercase}+)\p{Uppercase}', 'éωΩ', 'ABc abc', {'b': 'éàÇ', 'more': ['abcDefG', (1, 'abC'), (2, 'abC'), (2, 'abcD')]}),
]
BLOCKS = blocks(ROWS, 'all')
