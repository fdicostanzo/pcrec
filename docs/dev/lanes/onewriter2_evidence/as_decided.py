"""onewriter2, no part of the verdict: the figures with copying as decided (the find body out of line, a VM artifact's prefilter free), from cells.tsv; the C files' sizes in the
final spelling, from c_bytes.tsv (comments left out).   as_decided.py"""
import sys, os, statistics as st
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import ana
C = [dict(r, cyc_b=r['cyc_n' if r['engine'] == 'dfa' else 'cyc_s']) for r in ana.load(H + '/cells.tsv')]; ana.rule(C, 'b')
say = lambda t, d: print('%s: median %+.0f, from %+.0f to %+.0f, %d grow' % (t, st.median(d), min(d), max(d), sum(z > 0 for z in d)))
P = list({r['n']: r for r in C}.values()); say('object, code and data', [r['obj_n' if r['engine'] == 'dfa' else 'obj_s'] - r['obj_t'] for r in P])
say('C bytes', [int(l.split('\t')[4]) - int(l.split('\t')[3]) for l in open(H + '/c_bytes.tsv').read().split('\n')[1:] if l])
