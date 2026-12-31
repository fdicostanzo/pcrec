"""pivot.py work.tsv [min states] -- one line a pattern: compiler M by form."""
import sys, collections
L = [l.rstrip('\n').split('\t') for l in open(sys.argv[1])]; lo = int(sys.argv[2]) if sys.argv[2:] else 0
R = collections.OrderedDict(); F = []
for r in L[1:]:
    if r[10] == 'refused': print('refused', r[0], r[1], r[11]); continue
    if r[10] not in F: F.append(r[10])
    R.setdefault((r[0], r[1]), [r, {}])[1][r[10]] = (r[11], r[12])
print('family', 'n', 'states', 'jumps', 'regs', 'writes', 'C bytes', 'knot', 'knots', 'parts', *F, *('obj ' + f for f in F if f != 'stub'), sep='\t')
for (f, n), (r, w) in R.items():
    if int(r[2]) >= lo: print(f, n, *r[2:10], *(w.get(x, ('-', '-'))[0] for x in F), *(w.get(x, ('-', '-'))[1] for x in F if x != 'stub'), sep='\t')
