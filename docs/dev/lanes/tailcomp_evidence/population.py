#!/usr/bin/env python3
"""tailcomp population: per (pattern, large regime) set-grain and per-subject
medians for pcrec (latest pins) vs competitor records on one machine.
Reduction = the bench's own (ledger b154 header): per trial, sum over the
cell's subjects of elapsed_ns/iterations; median/min/max over trials.
Cross-record comparisons restricted to subjects common by (subject_id, sha256).
Usage: population.py STORE MACHINE REGIME PCREC_RECORD.. -- COMP_RECORD..
"""
import json, sys, statistics, collections

def load(path):
    rows = collections.defaultdict(lambda: collections.defaultdict(dict))
    with open(path) as f:
        head = json.loads(f.readline())
        sha = {s['subject_id']: s['sha256'] for s in head['subjects']}
        tid = head['testee']['testee_id']
        bad = collections.defaultdict(set)
        for l in f:
            r = json.loads(l)
            if r['kind'] != 'match':
                continue
            key = (r['pattern_id'], r['regime'])
            if r['match_outcome'] not in ('matched-as-expected', 'did-not-match-as-expected') or 'timing' not in r:
                bad[key].add(r['subject_id']); continue
            t = r['timing']
            rows[key][r['subject_id']][r['trial']] = t['elapsed_ns'] / t['iterations']
    return tid, sha, rows, bad

def main():
    a = sys.argv[1:]
    store, regime = a[0], a[1]
    i = a.index('--')
    pcs, comps = a[2:i], a[i+1:]
    recs = [load(store + '/' + p) for p in pcs + comps]
    npc = len(pcs)
    pats = sorted({k[0] for _, _, rows, _ in recs[:npc] for k in rows if k[1] == regime})
    out = []
    for pat in pats:
        key = (pat, regime)
        have = [r for r in recs if key in r[2] and r[2][key] and not r[3].get(key)]
        if len(have) < 2: continue
        common = None
        for tid, sha, rows, bad in have:
            s = {(sid, sha[sid]) for sid in rows[key]}
            common = s if common is None else common & s
        subs = sorted(x[0] for x in common)
        res = {}
        for tid, sha, rows, bad in have:
            trials = sorted({t for sid in subs for t in rows[key][sid]})
            sums = [sum(rows[key][sid].get(t, float('nan')) for sid in subs) for t in trials]
            persub = {sid: statistics.median(rows[key][sid].values()) for sid in subs}
            res[tid] = (statistics.median(sums), min(sums), max(sums), persub)
        pc = [t for t in res if t.startswith('pcrec_')]
        co = [t for t in res if not t.startswith('pcrec_')]
        if not pc or not co: continue
        best = min(co, key=lambda t: res[t][0])
        for p in pc:
            ratio = res[p][0] / res[best][0]
            disjoint = res[p][1] > res[best][2]
            out.append((ratio, pat, p, best, res[p][0], res[best][0], disjoint, len(subs),
                        {c: round(res[c][0] / res[best][0], 3) for c in co}, res[p][3], res[best][3]))
    out.sort(reverse=True)
    for o in out:
        ratio, pat, p, best, pn, bn, dj, n, allc, ps, bs = o
        print(f"{pat}\t{p}\tx{ratio:.3f}\tpcrec={pn:.1f}ns\tbest={best}:{bn:.1f}ns\tdisjoint={dj}\tnsub={n}")
        if ratio > 2 and '-v' in sys.argv[0:1] + []:
            pass
    if '--subj' in pcs: pass
    json.dump([(o[1], o[2], o[3], o[0], o[8], o[9], o[10]) for o in out],
              open(store_out, 'w'), indent=0)

store_out = '/var/tmp/pcrec-pcrec/scratch/tailcomp/population.json'
main()
