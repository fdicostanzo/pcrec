#!/usr/bin/env python3
"""u2cause: writes the cause job's population and its cells, from the U2 run's committed evidence ONLY (no new timing).
  python3 -I u2cause_pop.py EVIDENCE_DIR U2TIME_POP.tsv OUT_POP.tsv OUT_CELLS.tsv
EVIDENCE_DIR is docs/dev/lanes/u2time_evidence/x86 (slower.tsv, result.tsv.gz). The rule is docs/dev/lanes/u2cause_rule.md.

CELLS: every (cell, id, text) of the U2 x86 run at gcc-15.2.0-O2 and clang-21.1.8-O2 whose ratio was over the 1.03 mark (the
ratio texts; `short` is not a ratio and is not here), each with its CLASS read from the run's own counters, a byte (old -> new):
  E  entry/exit:  taken branches up by 0.25 or more, or instructions up by 5 % or more
  P  placement:   none of the three counters moved that far (instructions within 5 %, taken within 0.25, misses within 0.01)
  M  misses:      only the mispredicts rose (by more than 0.01): a FINDING, no hypothesis (the rule says why)
plus CONTROLS (class W): the 3 gcc-15.2.0-O2 movers with the lowest geometric mean NEW/OLD over the four natural texts, those
four texts each (the wins a variant must not take away), by the run's medians.
POP: one row per (args, pattern) the cells name, the u2time_pop.tsv row where it has one, else (a pcrec-bench row of that run)
src bench, args `-`; a population row before a bench row, then the first id by sort order is kept, later ids of the same (args, pattern) map to it (`alias` column)."""
import collections, csv, gzip, math, os, statistics as st, sys

CELLS = ('gcc-15.2.0-O2', 'clang-21.1.8-O2'); NAT = ('prose', 'log', 'source', 'records')


def cls(o, n):
    oi, ot, om = map(float, o.split('/')); ni, nt, nm = map(float, n.split('/'))
    if nt - ot >= 0.25 or ni >= oi * 1.05:
        return 'E'
    if nm - om > 0.01:
        return 'M'
    return 'P'


def main(a):
    ev, upop, opop, ocells = a
    S = list(csv.DictReader(open(ev + '/slower.tsv', encoding='latin-1'), delimiter='\t'))
    P = {r['id']: r for r in csv.DictReader(open(upop, encoding='latin-1'), delimiter='\t')}
    cells = []
    for r in S:
        if r['cell'] in CELLS and r['text'] != 'short' and float(r['ratio_or_delta']) > 1.03:
            cells.append([r['cell'], r['id'], r['text'], cls(r['old_ins/taken/miss'], r['new_ins/taken/miss']),
                          r['ratio_or_delta'], r['old_ins/taken/miss'], r['new_ins/taken/miss'], r['pattern_esc']])
    # controls: natural-text winners at gcc-O2, from result.tsv's medians (cycles, column 12)
    med = collections.defaultdict(list)
    for l in gzip.open(ev + '/result.tsv.gz', 'rt', encoding='latin-1'):
        f = l.rstrip('\n').split('\t')
        if len(f) == 16 and f[1] == CELLS[0] and f[5] in NAT and f[4] in ('OLD', 'NEW'):
            med[f[3], f[5], f[4]].append(float(f[11]))
    g = {}
    for i in {k[0] for k in med}:
        q = [st.median(med[i, t, 'NEW']) / st.median(med[i, t, 'OLD']) for t in NAT if med[i, t, 'NEW'] and med[i, t, 'OLD']]
        if len(q) == 4:
            g[i] = math.exp(sum(map(math.log, q)) / 4)
    pat = lambda i: P[i]['pattern_esc'] if i in P else next(c[7] for c in cells if c[1] == i)
    seenpat = set(); ctl = []
    for i in sorted(g, key=lambda i: (g[i], i)):
        k = (P[i]['args'] if i in P else '-', pat(i))
        if i in P and k not in seenpat:
            seenpat.add(k); ctl.append(i)
        if len(ctl) == 3:
            break
    for i in ctl:
        for t in NAT:
            cells.append([CELLS[0], i, t, 'W', '%.4f' % g[i], '-', '-', P[i]['pattern_esc']])
    # population, deduplicated by (args, pattern)
    canon = {}; rows = []
    for i in sorted({c[1] for c in cells}, key=lambda i: (i not in P, i)):
        r = dict(P[i]) if i in P else dict(id=i, src='bench', args='-', band='?', form='-', d='-', walks='0', moved='?',
                                            pattern_esc=pat(i))
        k = (r['args'], r['pattern_esc'])
        if k in canon:
            continue
        canon[k] = i; rows.append(r)
    alias = {}
    for i in {c[1] for c in cells}:
        r = P.get(i); k = ((r['args'] if r else '-'), pat(i)); alias[i] = canon[k]
    cols = ('id', 'src', 'args', 'band', 'form', 'd', 'walks', 'moved', 'pattern_esc')
    with open(opop, 'w', encoding='latin-1') as f:
        f.write('\t'.join(cols) + '\n')
        for r in rows:
            f.write('\t'.join(r[c] for c in cols) + '\n')
    with open(ocells, 'w', encoding='latin-1') as f:
        f.write('cell\tid\talias\ttext\tclass\tu2_ratio\tu2_old_ins/taken/miss\tu2_new_ins/taken/miss\tpattern_esc\n')
        for c in sorted(cells, key=lambda c: (c[0], c[3], c[1], c[2])):
            f.write('\t'.join([c[0], c[1], alias[c[1]]] + c[2:]) + '\n')
    n = collections.Counter((c[0], c[3]) for c in cells)
    print('u2cause_pop rows %d cells %d: %s; controls %s' % (len(rows), len(cells), ', '.join('%s %s %d' % (k[0], k[1], v) for k, v in sorted(n.items())), ' '.join(ctl)))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
