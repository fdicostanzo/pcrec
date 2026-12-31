#!/usr/bin/env python3
"""confirm.py SWEEP.tsv -- for each claim a sweep found WRONG: a text that shows it, judged by python `re` alone.
The pattern must match the whole text and the claim must not; `CONFIRMED` only then. (group claims: the marked pattern is not in the file, left out)"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import ask as Q
for l in open(sys.argv[1]):
    c = l.rstrip('\n').split('\t')
    if c[3] in ('-', 'none', 'group') or c[5] != 'some': continue
    p, args = c[1].encode().decode('unicode_escape'), c[2].split(' ')
    t = Q.witness('(?:%s)&%s' % (p, c[4]), args).decode('latin-1')
    claim = re.sub(r'\(\?s-i:', '(?s:', c[4][1:])
    f = re.I if '-i' in args else 0
    a, b = re.fullmatch(p, t, f), re.fullmatch(claim, t)
    print('CONFIRMED' if a and not b else 'NOT CONFIRMED', c[0], repr(t), c[4])
