"""details_fold_lib.py -- lane predfold1203: the edit helpers fold.py uses (copied from predfix151_evidence; the six
predicate files in memory; a replacement must match its stated count; an item lands at the end of its details field)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
DP = os.path.join(ROOT, 'docs', 'design', 'predicates')
NAMES = ('core', 'library', 'parked', 'core_details', 'library_details', 'parked_details')
T = {n: open(os.path.join(DP, n + '.md'), encoding='utf-8').read() for n in NAMES}
FILE = {'core': 'core_details', 'lib': 'library_details', 'parked': 'parked_details'}
FIELDS = ('slugs', 'rulings', 'rejected', 'readings', 'evidence', 'history')
def rep(f, old, new, n=1):
    c = T[f].count(old)
    if c != n: sys.exit('fold: %s: expected %d, found %d: %r' % (f, n, c, old[:90]))
    T[f] = T[f].replace(old, new)
def add(tag, field, item):
    f = FILE[tag.split('/')[0]]; t = T[f]
    m = re.search(r'^## ' + re.escape(tag) + ' — .*$', t, re.M)
    if not m: sys.exit('fold: no entry ' + tag)
    e = t.find('\n## ', m.end()); e = len(t) if e < 0 else e
    lines = t[m.start():e].split('\n'); i = [k for k, l in enumerate(lines) if l.startswith(field + ':')]
    if len(i) != 1: sys.exit('fold: %s has %d %s: lines' % (tag, len(i), field))
    k = i[0] + 1
    while k < len(lines) and not any(lines[k].startswith(x + ':') for x in FIELDS): k += 1
    while k > i[0] + 1 and not lines[k - 1].strip(): k -= 1
    lines.insert(k, item)
    T[f] = t[:m.start()] + '\n'.join(lines) + t[e:]
def save():
    for n, t in T.items(): open(os.path.join(DP, n + '.md'), 'w', encoding='utf-8').write(t)
