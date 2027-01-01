"""the newline row by the weight of the returning byte against the ways on: turn.py NL1 NL2 folders; M and L, step form less unit C, cycles and %, sorted by the ratio"""
import json, sys, statistics as st
T = []
for d in sys.argv[1:]:
    D = json.load(open(d + '/raw.json'))
    for x in json.load(open(d + '/pop.json')):
        if 'bad' in x or not x['share']: continue
        q, on = x['share'][0]; r = q * (1 - on) / on if on else float('inf'); f = {(z, y): st.median(v[0] for v in V) for z, y, V in D[str(x['n'])]}
        for z in x['kinds']:
            c = (f[z, 'ca'] + f[z, 'cb']) / 2; n, v, _ = x['cnt'][z]; T.append((r, x['k'][1], z, n / v if v else 0, c, (f[z, 'st'] + f[z, 'sb']) / 2 - c, f[z, 'lo'] - c))
print('%7s %-34s %-3s %9s %8s %14s %8s' % ('ratio', 'pattern', 'txt', 'ret/visit', 'unit C', 'step', 'loops'))
for r, p, z, n, c, a, b in sorted(T, key=lambda t: (t[0], t[1])): print('%7.3f %-34s %-3s %9.3f %8.1f %+7.1f %+5.1f%% %+8.1f' % (r, p[:34], z, n, c, a, 100 * a / c, b))
