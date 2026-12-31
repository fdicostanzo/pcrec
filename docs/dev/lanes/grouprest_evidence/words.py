"""grouprest: the 17 patterns and their texts' words -> set17.tsv.   python3 -B words.py TREE SELDIR
A pattern the night held keeps the night's fill and words (capnight_evidence/set.tsv); the others get them from the night's own pick.py (its `words`)."""
import csv, os, sys
H = os.path.dirname(os.path.abspath(__file__)); N = H + '/../capnight_evidence'; TREE, SEL = sys.argv[1:3]
g = {'__file__': N + '/pick.py', '__name__': 'pick'}; s = open(N + '/pick.py').read(); sys.argv = ['pick.py', TREE, SEL]; exec(compile(s[:s.index('def scan(')], N + '/pick.py', 'exec'), g)
have = {r['pattern_esc']: r for r in csv.DictReader([l for l in open(N + '/set.tsv') if l[0] != '#'], delimiter='\t', quoting=3)}
L = csv.DictReader(open(H + '/../covchoice_evidence/groups.tsv', encoding='latin-1'), delimiter='\t', quoting=3); out = []
for r in L:
    if r['free_form'] not in ('walk', 'walk-table', 'hop'): continue
    p = r['pattern_esc']; assert r['enc'] == 'byte'
    if p in have: f, w, src = have[p]['fill'], have[p]['words'], have[p]['id']; assert have[p]['flags'] == '-'
    else: a, _, fill, _ = g['words'](('', p), ''); f, w, src = fill.hex(), ','.join(x.hex() for x in a[:8]), 'pick'
    out.append(('p%02d' % len(out), r['free_form'], src, f, w, p))
open(H + '/set17.tsv', 'w', encoding='latin-1').write('\n'.join('\t'.join(x) for x in [('id', 'form', 'words_from', 'fill', 'words', 'pattern_esc')] + out) + '\n'); print(len(out))
