#!/usr/bin/env python3
"""analyze.py MDIR trace.tsv count.tsv [time.tsv ...] -- apply RULE.md. With no time files the verdicts are PREDICTED
(cache simulation) and, in a second column, ROUGH (user-space cycles taken while other lanes compiled)."""
import csv, statistics as st, sys
from collections import defaultdict
M, TR, CO, TM = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
mach = {r['name']: r for r in csv.DictReader(open(f'{M}/machines.tsv'), delimiter='\t')}
FLOOR = {'P': 6, 'I': 10, 'C': 9, 'R': 9}                 # address chain in cycles: add+load; +sign extend+multiply; +owner compare and select
def floor(f): return FLOOR[f[0]]
K = lambda c: (c[1], c[2].split('.')[1] if '.' in c[2] else 'syn', c[3], c[4])
T, C, X = {}, {}, {}
for l in open(TR):
    c = l.rstrip('\n').split('\t')
    if c[0] == 'TRACE':
        v = list(map(float, c[5:15])); size, lines, tl, pages, m1, m2, m3, t1, t2, m2s = v
        T[K(c)] = dict(size=size, touched=64 * lines, ttouched=64 * tl, pages=pages, m1=m1, m2=m2, t1=t1, m2s=m2s,
                       cyc=floor(c[3]) + (m1 - m2) * 10 + (m2 - m3) * 46 + m3 * 396 + t1 * 7,
                       cyc256=floor(c[3]) + (m1 - m2s) * 10 + m2s * 46 + t1 * 7)
for l in open(CO):
    c = l.rstrip('\n').split('\t')
    if c[0] == 'COUNT': C[K(c)] = dict(ins=float(c[5]), cyc=float(c[6]) if len(c) > 6 else 0, brm=float(c[7]) if len(c) > 7 else 0)
void = []
if TM:
    raw = defaultdict(lambda: defaultdict(list)); 
    for f in TM:
        for l in open(f):
            c = l.rstrip('\n').split('\t')
            if c[0] == 'TIME': raw[K(c)][c[5]].append((float(c[6]), float(c[7]), float(c[8])))
    for k, a in raw.items():
        A, B = (st.median(x[0] for x in a[s]) for s in 'AB'); al = a['A'] + a['B']
        X[k] = dict(cyc=st.median(x[0] for x in al), cold=st.median(x[1] for x in al), hot=st.median(x[2] for x in al), aa=abs(A / B - 1), n=len(a['A']))
        if X[k]['aa'] > .05: void.append(k)
    print(f'A/A: {len(X)} points, {len(void)} void (> 5% between arms), launches {min(x["n"] for x in X.values())}; run {"VOID" if len(void) > .1 * len(X) else "valid"}\n')
    for k in void: X.pop(k)
def today(n):
    m = mach[n]; return 'P16' if int(m['cells']) <= 65535 else 'I16' if int(m['states']) <= 32000 else 'P32'
srcs = [('predicted', T)] + ([('timed', X)] if TM else [('rough', C)])
print('## synthetic: same loop, same state sequence')
print('states read\ttable rows\ttable bytes\ttouched bytes\tpages\t' + '\t'.join(s + (' cyc/B' if s != 'timed' else ' ns/B') for s, _ in srcs) + '\tform')
for k in sorted((k for k in T if k[0].startswith('syn_')), key=lambda k: (k[2], *map(int, k[0].split('_')[1:]))):
    t = T[k]; _, a, b = k[0].split('_'); print(a, b, int(t['size']), int(t['touched']), int(t['pages']), *('%.2f' % d[k]['cyc'] if k in d else '-' for _, d in srcs), k[2], sep='\t')
fam = defaultdict(list)
for n, m in mach.items():
    if m['family'] != 'row' and m['src'] != 'FAILED': fam[m['family']].append(n)
pts = []
print('\n## ordinary machines, the form shipped today (P32 where today refuses), numbering as built')
print('machine\tstates\tcells\tform\tsubject\ttable bytes\ttouched bytes\tpages\tL1 miss/B\tL2 miss/B\t' + '\t'.join(f'{s}\t{s} ratio' for s, _ in srcs))
for f, ns in fam.items():
    ns.sort(key=lambda n: int(mach[n]['cells']))
    for n in ns:
        for sb in ('hot', 'typical', 'adversarial'):
            k = (n, sb, today(n), 'asis'); b = (ns[0], sb, today(n), 'asis')
            if k not in T: continue
            r = {s: (d[k]['cyc'] / d[b]['cyc'] if k in d and b in d and d[b]['cyc'] else None) for s, d in srcs}; t = T[k]
            pts.append((n, sb, int(mach[n]['cells']), t['size'], t['touched'], r))
            print(n, mach[n]['states'], mach[n]['cells'], k[2], sb, int(t['size']), int(t['touched']), int(t['pages']), '%.3f' % t['m1'], '%.3f' % t['m2'],
                  *(x for s, d in srcs for x in (('%.2f' % d[k]['cyc'], '%.2f' % r[s]) if r[s] else ('-', '-'))), sep='\t')
print('\n## rule 3b and rule 4')
for s, _ in srcs:
    P = [p for p in pts if p[5][s]]
    for nm, i in (('cells', 2), ('table bytes', 3), ('touched bytes', 4)):
        best = min((sum((p[i] > c) != (p[5][s] >= 1.5) for p in P), c) for c in [0] + sorted({p[i] for p in P}))
        extra = ''
        if i == 2:
            up = {p[0] for p in P if p[2] > best[1]}; ty = {p[0] for p in P if p[0] in up and p[1] == 'typical' and p[5][s] >= 1.5}
            extra = f'; machines above the cut {len(up)}, stuttering on typical {len(ty)}; USEFUL SPEED LIMIT: {"yes" if best[0] <= .2 * len(P) and up and 2 * len(ty) >= len(up) else "no"}'
        print(f'{s}: {nm}: best cut > {int(best[1])}, wrong {best[0]} of {len(P)} (stuttering {sum(p[5][s] >= 1.5 for p in P)}, badly {sum(p[5][s] >= 3 for p in P)}){extra}')
print('\n## options against today\'s form (cost ratio; pays <= 0.9, loses >= 1.1), typical / adversarial')
OPT = [('I32', 'asis'), ('P32', 'asis'), ('P16A', 'asis'), ('P32A', 'asis'), ('P8', 'asis'), ('I8', 'asis'), ('COMB', 'asis'), ('RD16', 'asis'), ('RD32', 'asis')] + [(None, o) for o in ('shuffled', 'structure', 'trained', 'firstvisit')] + [('P32A', 'trained')]
for s, d in srcs:
    print(f'-- {s}\nmachine\tcells\tform\t' + '\t'.join(f'{f or "today"}:{o}' for f, o in OPT))
    for f, ns in fam.items():
        for n in ns:
            row = []
            for fo, o in OPT:
                q = []
                for sb in ('typical', 'adversarial'):
                    a, b = (n, sb, fo or today(n), o), (n, sb, today(n), 'asis'); q.append('%.2f' % (d[a]['cyc'] / d[b]['cyc']) if a in d and b in d else '-')
                row.append('/'.join(q))
            print(n, mach[n]['cells'], today(n), *row, sep='\t')
print('\n## table and touched bytes by option (typical)')
print('machine\tform\ttoday table\ttouched\tP16A/P32A table\ttouched\tCOMB table\ttouched\tRD table\ttouched\ttrained touched')
for f, ns in fam.items():
    for n in ns:
        g = lambda fo, o='asis': (lambda t: f'{int(t["size"])}\t{int(t["touched"])}' if t else '-\t-')(T.get((n, 'typical', fo, o)))
        tt = T.get((n, 'typical', today(n), 'trained')); print(n, today(n), g(today(n)), g('P16A' if today(n) == 'P16' else 'P32A'), g('COMB'), g('RD16') if (n, 'typical', 'RD16', 'asis') in T else g('RD32'), int(tt['touched']) if tt else '-', sep='\t')
if len(sys.argv) and __import__('os').path.exists(M + '/../short.tsv'):
    H = {}
    for g in ('short.tsv', 'short_rd.tsv'):
        for l in open(f'{M}/../{g}'):
            c = l.rstrip('\n').split('\t'); H[K(c)] = tuple(map(float, c[5:8]))
    print('\n## one short call (at most 100 bytes): distinct lines read, table + accept; typical')
    print('machine\tcells\tform\tbytes walked\ttoday\tP16A/P32A\tRD\ttoday trained')
    for f, ns in fam.items():
        for n in ns:
            q = lambda fo, o='asis': (lambda h: '%.0f+%.0f' % h[1:] if h else '-')(H.get((n, 'typical', fo, o))); t = today(n)
            print(n, mach[n]['cells'], t, '%.0f' % H[(n, 'typical', t, 'asis')][0], q(t), q('P16A' if t == 'P16' else 'P32A'), q('RD16') if (n, 'typical', 'RD16', 'asis') in H else q('RD32'), q(t, 'trained'), sep='\t')
print('\n## smaller second-level cache (256 KB): predicted cost over the 1 MB prediction, today\'s form')
for n, sb, cells, size, tb, r in pts:
    t = T[(n, sb, today(n), 'asis')]; q = t['cyc256'] / t['cyc']
    if q >= 1.05: print(n, sb, cells, int(tb), '%.2f' % q, sep='\t')
print('\n## lockstep (JSONL, k rows): rough cycles per byte, against the product')
for k in range(1, 9):
    for sb in ('typical', 'adversarial'):
        a, b = (f'lock{k}', sb, 'LOCK', 'asis'), (f'json{k}', sb, today(f'json{k}'), 'asis')
        if a in C and b in C: print(k, sb, 'lockstep %.2f (%.1f instructions)' % (C[a]['cyc'], C[a]['ins']), 'product %s %.2f (%.1f)' % (b[2], C[b]['cyc'], C[b]['ins']), sep='\t')
if TM:
    print('\n## lockstep and short lines (timed, ns): cold call / warm call')
    for k in sorted(X): 
        if k[0].startswith('lock'): print(*k[:2], '%.3f ns/B' % X[k]['cyc'], '%.0f / %.0f' % (X[k]['cold'], X[k]['hot']), 'product %.3f, %.0f / %.0f' % tuple(X[('json' + k[0][4:], k[1], today('json' + k[0][4:]), 'asis')][z] for z in ('cyc', 'cold', 'hot')) if ('json' + k[0][4:], k[1], today('json' + k[0][4:]), 'asis') in X else '', sep='\t')
    print('\nindexed over premultiplied on the same machine (the form change at 65,535 cells):', '%.2f median of %d' % (lambda v: (st.median(v), len(v)))([X[k]['cyc'] / X[(k[0], k[1], 'P16', 'asis')]['cyc'] for k in X if k[2] == 'I16' and (k[0], k[1], 'P16', 'asis') in X]))
    print('\ncold short call, option over today (typical / adversarial)\nmachine\tcells\t' + '\t'.join(f'{f or "today"}:{o}' for f, o in OPT))
    for f, ns in fam.items():
        for n in ns:
            v = lambda sb, fo, o: (lambda a, b: '%.2f' % (X[a]['cold'] / X[b]['cold']) if a in X and b in X else '-')((n, sb, fo or today(n), o), (n, sb, today(n), 'asis'))
            print(n, mach[n]['cells'], *('/'.join(v(sb, fo, o) for sb in ('typical', 'adversarial')) for fo, o in OPT), sep='\t')
    print('\nshort lines, today\'s form, ratio of the cold call to the family\'s smallest')
    for f, ns in fam.items():
        for n in ns:
            for sb in ('hot', 'typical', 'adversarial'):
                k, b = (n, sb, today(n), 'asis'), (ns[0], sb, today(n), 'asis')
                if k in X and b in X: print(n, sb, '%.0f' % X[k]['cold'], '%.0f' % X[k]['hot'], '%.2f' % (X[k]['cold'] / X[b]['cold']), sep='\t')
