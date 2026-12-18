#!/usr/bin/env python3
"""flipcen: summarise e1.tsv. usage: e1_report.py e1.tsv"""
import sys, csv, collections
rows = list(csv.DictReader(open(sys.argv[1]), delimiter='\t'))
for r in rows:
    for k in ('steps', 'skipped', 'seed_entered_gt_B', 'seed_member_gt_B', 's0_gt_B', 'other_gt_B', 'nbytes', 'best_seed_stay', 'n_elig32', 'n_elig1', 'nseeds', 's0'):
        r[k] = int(r[k])
A = [r for r in rows if r['arm'] == 'A']; E = [r for r in rows if r['arm'] == 'E2']
mach = {}
for r in A: mach.setdefault(r['name'], r)
print('machines instrumented (arm A):', len(mach), collections.Counter(r['origin'] for r in mach.values()))
print('s0 != 0:', [(n, r['s0']) for n, r in mach.items() if r['s0'] != 0], ' stopfrom values:', collections.Counter(r['stopfrom'] for r in mach.values()).most_common(4))
band = collections.Counter()
for n, r in mach.items():
    b = r['best_seed_stay']; band['0' if b == 0 else '1-31' if b < 32 else '32-191' if b < 192 else '192+'] += 1
print('best non-s0 seed-state stay, bins (all primed machines):', dict(band))
pop = {n for n, r in mach.items() if r['origin'] == 'bench' or 32 <= r['best_seed_stay'] < 192}
print('C-E1 POPULATION as specified (32-191 band + bench machines):', len(pop), ' (32-191: %d, bench: %d)' % (sum(1 for n in pop if mach[n]['origin'] != 'bench'), sum(1 for n in pop if mach[n]['origin'] == 'bench')))
def regime_of(r): return r['regime']
def table(title, sel):
    print('==', title)
    byreg = collections.defaultdict(list)
    for r in A:
        if sel(r): byreg[regime_of(r)].append(r)
    for reg in ('rare', 'dense', 'lit', 'random', 'chunk512', 'bench'):
        cells = byreg.get(reg, [])
        if not cells: continue
        pooled = sum(c['seed_entered_gt_B'] for c in cells) / sum(c['nbytes'] for c in cells)
        pooled_m = sum(c['seed_member_gt_B'] for c in cells) / sum(c['nbytes'] for c in cells)
        passing = [c for c in cells if c['seed_entered_gt_B'] >= 0.05 * c['nbytes']]
        passing_m = [c for c in cells if c['seed_member_gt_B'] >= 0.05 * c['nbytes']]
        print('  %-9s cells %4d  pooled seed-entered>B %6.2f%%  pooled seed-member>B %6.2f%%  cells >=5%% (seed-entered) %3d (machines %3d)  (seed-member) %3d (machines %3d)' % (
            reg, len(cells), 100 * pooled, 100 * pooled_m, len(passing), len({c['name'] for c in passing}), len(passing_m), len({c['name'] for c in passing_m})))
    return byreg
table('C-E1 over the SPECIFIED population', lambda r: r['name'] in pop)
table('C-E1 over ALL instrumented primed machines (wider than specified)', lambda r: True)
print('== passing machines in the specified population (any regime, seed-entered >= 5%):')
seen = {}
for r in A:
    if r['name'] in pop and r['seed_entered_gt_B'] >= 0.05 * r['nbytes']:
        seen.setdefault(r['name'], []).append((r['regime'], r['subject'], round(100 * r['seed_entered_gt_B'] / r['nbytes'], 1)))
for n, v in seen.items(): print('  ', n, mach[n]['origin'], 'best_stay', mach[n]['best_seed_stay'], v[:4], '...' if len(v) > 4 else '')
print('== per ENTRY kind over the specified population: bytes in runs > B, summed over all cells')
# entry kind is only in the seed-entered / seed-member split here; derive NEXT-entered seed-state runs = member - entered
tot = sum(r['nbytes'] for r in A if r['name'] in pop)
se = sum(r['seed_entered_gt_B'] for r in A if r['name'] in pop); sm = sum(r['seed_member_gt_B'] for r in A if r['name'] in pop)
print('   seed-state runs >B entered by a SEED assignment: %d bytes (%.2f%% of %d); entered by a NEXT edge: %d bytes (%.2f%%)' % (se, 100 * se / tot, tot, sm - se, 100 * (sm - se) / tot))
print('   s0 runs > B: %d (%.2f%%); other-state runs > B: %d (%.2f%%)' % (sum(r['s0_gt_B'] for r in A if r['name'] in pop), 100 * sum(r['s0_gt_B'] for r in A if r['name'] in pop) / tot,
      sum(r['other_gt_B'] for r in A if r['name'] in pop), 100 * sum(r['other_gt_B'] for r in A if r['name'] in pop) / tot))
print('== run-length histogram, specified population, arm A, all cells (runs / bytes per bucket; consumer forward-seed = non-s0 seed-column state, forward = s0 and other states; entry kind 1 = entered by a seed assignment, 0 = by a NEXT edge)')
BN = ['1-5', '6 (=B)', '7-15', '16-31', '32-63', '64-127', '128-255', '256+']
agg = collections.defaultdict(lambda: [0, 0])
for r in A:
    if r['name'] in pop and r['hist'] != '-':
        for h in r['hist'].split(';'):
            c, e, b, n, by = map(int, h.split(':')); agg[(c, e, b)][0] += n; agg[(c, e, b)][1] += by
CN = {0: 'forward(other)', 1: 'forward(s0)', 2: 'forward-seed'}
for c in (2, 1, 0):
    for e in (1, 0):
        row = ['%s:%d/%d' % (BN[b], agg[(c, e, b)][0], agg[(c, e, b)][1]) for b in range(8) if agg[(c, e, b)][0]]
        if row: print('   %-15s entry=%s  %s' % (CN[c], 'seed' if e else 'NEXT', '  '.join(row)))
print('== DIS-3 proxy: machines with > 4 eligible states (non-s0 seed, stay >= 32 / >= 1):')
print('   stay>=32:', [(n, r['n_elig32']) for n, r in mach.items() if r['n_elig32'] > 4], ' stay>=1:', sum(1 for r in mach.values() if r['n_elig1'] > 4), 'machines', [(n, r['n_elig1']) for n, r in mach.items() if r['n_elig1'] > 4][:6])
print('== C-E2: walk-stuck = arm A table steps >= 50% of the subject length ON THE RARE SUBJECT (whole + 512 B chunks: the regime where a skip is possible; on dense/lit subjects steps ~ subject is the walk doing its job, counted separately below)')
pat = {}
if len(sys.argv) > 2:
    for l in open(sys.argv[2]):
        c = l.rstrip('\n').split('\t')
        if len(c) > 6: pat[c[0]] = c[6]
def rare(r): return r['subject'] == 'rare'
def stuck(r): return r['steps'] >= 0.5 * r['nbytes']
Am = {(r['name'], r['regime'], r['subject']): r for r in A}
arms = {a: {(r['name'], r['regime'], r['subject']): r for r in rows if r['arm'] == a} for a in ('E2', 'E1f')}
for a in arms: print('   %s arm answer differences vs A: %d of %d cells' % (a, sum(1 for k, r in arms[a].items() if r['answer'] != Am[k]['answer']), len(arms[a])))
ws = sorted({r['name'] for r in A if rare(r) and stuck(r)})
print('   walk-stuck machines on the rare subject:', len(ws), ' (all regimes: %d machines stuck on some subject)' % len({r['name'] for r in A if stuck(r)}))
for n in ws:
    o = mach[n]; cells = [r for r in A if r['name'] == n and rare(r) and stuck(r)]
    line = '   %-24s %-7s steps/len %s  eligible>=32:%d >=1:%d' % ((pat.get(n, n))[:24], o['origin'], ','.join('%s:%.2f' % (r['regime'], r['steps'] / r['nbytes']) for r in cells), o['n_elig32'], o['n_elig1'])
    for a in ('E2', 'E1f'):
        ec = [arms[a][(n, r['regime'], r['subject'])] for r in cells if (n, r['regime'], r['subject']) in arms[a]]
        line += '  %s: %s' % (a, ('n/a(no eligible state)' if not ec else ','.join('%.2f' % (e['steps'] / e['nbytes']) for e in ec)))
    print(line)
for a in ('E2', 'E1f'):
    still = [n for n in ws if any((not ((n, r['regime'], r['subject']) in arms[a])) or stuck(arms[a][(n, r['regime'], r['subject'])]) for r in A if r['name'] == n and rare(r) and stuck(r))]
    print('   STILL STUCK under %s: %d of %d  %s' % (a, len(still), len(ws), [(pat.get(n, n))[:20] for n in still]))
print('   (cells on dense/lit/random/chunk with arm-A steps >= 50%%: %d of %d)' % (sum(1 for r in A if not rare(r) and stuck(r)), sum(1 for r in A if not rare(r))))
