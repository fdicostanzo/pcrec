"""score.py census.txt lift.out -- how many census programs fit under each candidate `&` limit (span_row.md's census lines + the lifted counts)."""
import re, sys
P, L = [], {}
for l in open(sys.argv[2], encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if len(c) > 5 and c[1].startswith('classes'):
        n = lambda i: re.search(r'(past )?(\d+)(?:/(\d+))?$', c[i])
        L[c[0].rstrip()] = None if any('past' in c[i] for i in (2, 3)) else dict(k=int(c[1].split()[1]), s=n(2).groups()[1:], r=n(3).groups()[1:])
for l in open(sys.argv[1], encoding='utf-8'):
    m = re.match(r'(\w+): (.*?)\s+classes (\d+)\s+search (past \d+|\d+/\d+)\s+reverse (\d+)/(\d+)\s+match-here (\d+)/(\d+)\s+built cells (\S+)\s+emitted cells (\S+)\s+mandatory (\S+)\s+(.*)', l)
    if not m: continue
    g, nm, k, s, r0, r1, _, _, bc, ec, mu, v = m.groups(); k = int(k); past = s.startswith('past')
    lift = L.get(f'{g}: {nm}', 'absent') if past else None
    d = dict(g=g, n=nm, k=k, past=past, built=None if past else int(bc), sb=None if past else int(s.split('/')[0]), sm=None if past else int(s.split('/')[1]) * k, rm=int(r1) * k, must=None if past else int(mu))
    if past and isinstance(lift, dict):
        d['sb'] = int(lift['s'][0]); d['sm'] = int(lift['s'][1]) * k; d['must'] = d['sm'] + d['rm']; d['built'] = d['sb'] * k
    P.append(d)
st = lambda d: not d['past']
R = [('16,384 cells as built (how the lookaround budget counts)', lambda d: st(d) and d['built'] <= 16384),
     ('16,384 cells in the final tables', lambda d: st(d) and d['must'] <= 16384),
     ('65,535 final cells per machine, source cap as today', lambda d: st(d) and max(d['sm'], d['rm']) <= 65535 and d['must'] <= 135000),
     ('general limits today (32,000 built states, 1,000,000 bytes)', lambda d: st(d) and d['must'] <= 135000),
     ('about 300,000 final cells, source cap raised to match', lambda d: st(d) and d['must'] <= 300000),
     ('general, source cap off', lambda d: st(d)),
     ('built states unlimited up to 2,000,000 built cells, 32,000 FINAL states, source cap as today', lambda d: d['must'] is not None and d['sb'] * d['k'] <= 2000000 and d['sm'] // d['k'] <= 32000 and d['must'] <= 135000),
     ('the same with built cells to the lifted run\'s cap', lambda d: d['must'] is not None and d['sm'] // d['k'] <= 32000 and d['must'] <= 135000),
     ('the same, source cap off', lambda d: d['must'] is not None and d['sm'] // d['k'] <= 32000),
     ('16,384 FINAL cells, built states lifted', lambda d: d['must'] is not None and d['must'] <= 16384)]
for nm, f in R: print('%-95s' % nm, *('%s %d/%d' % (g, sum(f(d) for d in P if d['g'] == g), sum(d['g'] == g for d in P)) for g in ('three', 'many')), sep='  ')
print()
for d in P:
    if d['past'] or d['g'] != 'report' and not (d['built'] or 0) <= 16384: print(d['g'], d['n'][:90], 'past32k' if d['past'] else '', 'built states', d['sb'], 'built cells', d['built'], 'final search cells', d['sm'], 'final', d['must'], sep=' | ')
