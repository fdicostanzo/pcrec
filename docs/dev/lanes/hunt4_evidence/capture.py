#!/usr/bin/env python3
"""capture.py SEED < LIST > LIST : some of each pattern's `(?:` become `(`, and a lookaround or a run at times gets a group of its own, so that captures ride on the same shapes"""
import random, re, sys
r = random.Random(int(sys.argv[1]))
for l in sys.stdin:
    f, p, a = l.rstrip('\n').split('\t'); q = re.sub(r'\(\?:', lambda m: r.choice(['(', '(?:']), p)
    if q == p: q = re.sub(r'(\[ab\]|\ba|b)(\{\d+,?\d*\})', r'(\1\2)', p, count=1)
    if q != p and q.count('(') < 20: print('\t'.join([f, q, a]))
