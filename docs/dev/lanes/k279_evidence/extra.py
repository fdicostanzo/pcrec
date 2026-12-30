#!/usr/bin/env python3
"""Second look at held-out cells whose text did not reach the shape (chosen AFTER seeing heldout.tsv).  extra.py WORKTREE"""
import sys, os
sys.argv = [sys.argv[0], sys.argv[1], '/var/tmp/pcrec-pcrec/scratch/k279/x.tsv']
src = open(os.path.dirname(os.path.abspath(__file__))+'/heldout.py').read()
a, b = src.index('P = ['), src.index('def fill(')
P = '''P = [
 (r'(?:\\d{1,3};){2}',         1, 1, '12;34;',       ('1;', '', '')),
 (r'\\d{1,3}(?:\\.\\d{1,3}){3}',1, 1, '10.0.0.1.',    ('1.', '', '')),
 (r'=[^;]{0,16};',            1, 1, '=v;',          ('=', ';', '')),
 (r'[a-z]{2,8}@',             0, 1, 'abc@',         ('a', '@', '')),
 (r'@[a-z]{1,8};',            0, 0, '@ab;',         ('@a', ';', '')),
]
'''
exec(compile(src[:a] + P + src[b:], 'heldout', 'exec'))
