#!/usr/bin/env python3
"""flipcen: summarise lc.tsv (lc_census.py) for the 555 population, other dfa, and vm consumers.
usage: lc_report.py census.tsv lc.tsv"""
import sys, collections, csv
cen = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(sys.argv[1])}
rows = list(csv.DictReader(open(sys.argv[2]), delimiter='\t'))
def grp(h):
    c = cen[h]; return c[2] + '/' + c[3]
def show(title, sel):
    print('==', title)
    c = collections.Counter(); ents = [r for r in sel]
    for r in ents: c[r['status'].split('-', 1)[0] if r['status'].startswith('unparsed') else r['status']] += 1
    print(' entries', len(ents), 'statements', len({(r['key'], r['var']) for r in ents}))
    for k, v in sorted(c.items(), key=lambda x: -x[1]): print('  %-22s %d' % (k, v))
    st = [r for r in ents if r['status'] == 'stated']
    if st:
        print('  stated: lclen dist', sorted(collections.Counter(int(r['lclen']) for r in st).items()))
        ex = sum(int(r['lc_exact_bits']) for r in st); hu = sum(int(r['lc_hull_bits']) for r in st)
        print('  stated: info bits EXACT %d HULL %d; entries with >=1 EXACT position-bit %d; with HULL bits %d; cut at 8: %d' % (ex, hu,
              sum(1 for r in st if int(r['lc_exact_bits']) > 0), sum(1 for r in st if int(r['lc_hull_bits']) > 0), sum(int(r['cut8']) for r in st)))
        print('  stated: entries whose every position is all-256 (0 bits):', sum(1 for r in st if int(r['lc_exact_bits']) + int(r['lc_hull_bits']) == 0))
    gap = [r for r in ents if r['status'] == 'omit-gap']
    if gap:
        print('  gap entries: stated by (b)2 would add bits', sum(1 for r in gap if int(r['lclen']) > 0))
    cnt = collections.Counter(r['n'] for r in ents if r['n'] not in ('', None))
    print('  alignment COUNT dist (entries):', sorted(((int(k) if k.isdigit() else 9999, v) for k, v in cnt.items())))
    print('  K dist:', sorted(collections.Counter(r['K'] for r in ents).items(), key=lambda x: (x[0] == '', x[0].lstrip('-').isdigit() and int(x[0]) or 0))[:20])
    print('  kind', dict(collections.Counter(r['kind'] for r in ents)))
pop = {h for h, c in cen.items() if c[2] == 'dfa' and c[3] == 'vm'}
show('POPULATION 555, default compile (DFA consumer)', [r for r in rows if r['key'] in pop and r['var'] == 'a' and r['kind'] in ('run', 'byte')])
show('POPULATION 555, default compile, stamp handoff only', [r for r in rows if r['key'] in pop and r['var'] == 'a' and r['kind'] in ('run', 'byte') and r['stamp'].endswith('/handoff')])
show('POPULATION 555, deny compile (VM consumer)', [r for r in rows if r['key'] in pop and r['var'] == 'd' and r['kind'] in ('run', 'byte')])
show('dfa/dfa (364) default', [r for r in rows if grp(r['key']) == 'dfa/dfa' and r['var'] == 'a' and r['kind'] in ('run', 'byte')])
show('vm/vm (649) default (VM / hybrid)', [r for r in rows if grp(r['key']) == 'vm/vm' and r['var'] == 'a' and r['kind'] in ('run', 'byte')])
print('== statements by status (non-entry rows)')
c = collections.Counter((grp(r['key']), r['var'], r['status'].split('-')[0]) for r in rows if r['kind'] in ('nosite', 'site', '-'))
for k, v in sorted(c.items()): print(' ', k, v)
unp = collections.Counter(r['status'] for r in rows if r['status'].startswith('unparsed'))
print('== unparsed reasons', unp.most_common(12))
print('== consumer stamps over pop statements (default):', collections.Counter(r['stamp'] for r in {(r['key']): r for r in rows if r['key'] in pop and r['var'] == 'a' and r['stamp']}.values()).most_common(8))
print('== POPULATION 555, per consumer (stamp = engine/prefilter of the default compile; deny = VM): entries by status')
t = collections.defaultdict(collections.Counter)
for r in rows:
    if r['key'] in pop and r['kind'] in ('run', 'byte'):
        t[('default ' if r['var'] == 'a' else 'deny    ') + r['stamp']][r['status']] += 1
for k, v in sorted(t.items()): print('  %-28s %s' % (k, dict(v.most_common())))
print('== K=None (unbounded/none handoff) entries per consumer, default compile:', collections.Counter(r['stamp'] for r in rows if r['key'] in pop and r['var'] == 'a' and r['kind'] in ('run', 'byte') and r['K'] == 'None'))
print('== entries with LC longer than 8 positions (cut at MF_MAX_BACK=8), default compile pop:', sum(1 for r in rows if r['key'] in pop and r['var'] == 'a' and r['status'] == 'stated' and int(r['lclen']) > 8), 'entries;', sum(int(r['cut8']) for r in rows if r['key'] in pop and r['var'] == 'a' and r['status'] == 'stated'), 'positions')
print('== stated entries, EXACT-only / HULL-containing / all-256-only:', sum(1 for r in rows if r['key'] in pop and r['var'] == 'a' and r['status'] == 'stated' and int(r['lc_hull_bits']) == 0 and int(r['lc_exact_bits']) > 0), sum(1 for r in rows if r['key'] in pop and r['var'] == 'a' and r['status'] == 'stated' and int(r['lc_hull_bits']) > 0), sum(1 for r in rows if r['key'] in pop and r['var'] == 'a' and r['status'] == 'stated' and int(r['lc_hull_bits']) + int(r['lc_exact_bits']) == 0))
