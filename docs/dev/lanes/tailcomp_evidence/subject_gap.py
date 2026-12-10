#!/usr/bin/env python3
"""tailcomp: per (pattern, large subject): pcrec 6a59f8296 caps/nocaps medians
vs the best start-returning competitor and Vectorscan no-SOM (ryzen7700x,
capability@0.2 competitor records of 2026-10-19/20). Prints the subjects
carrying pcrec's gap, largest first. Usage: subject_gap.py PATTERN.."""
import json, sys, glob, statistics, collections
R = '/home/pcrec/projects/pcrec-bench/store/records/'
files = (glob.glob(R + 'capability@0.2/*/*ryzen7700x__20261019T*.jsonl') + glob.glob(R + 'capability@0.2/*/*ryzen7700x__20261020T*.jsonl')
         + glob.glob(R + 'capability@0.4/pcrec_6a59f8296*/*.jsonl'))
files = [f for f in files if 'pcrec_6b2dbd3e' not in f]
pats = set(sys.argv[1:])
med = collections.defaultdict(dict)  # (pat, subj) -> testee -> ns
size = {}
for f in files:
    rows = collections.defaultdict(list); bad = set()
    with open(f) as fh:
        h = json.loads(fh.readline()); tid = h['testee']['testee_id']
        for s in h['subjects']: size[s['subject_id']] = s['bytes_offered']
        for l in fh:
            r = json.loads(l)
            if r['kind'] != 'match' or r['pattern_id'] not in pats or r['regime'] != 'large-subject-throughput': continue
            k = (r['pattern_id'], r['subject_id'])
            if 'timing' not in r or r['match_outcome'] not in ('matched-as-expected', 'did-not-match-as-expected'): bad.add(k); continue
            rows[k].append(r['timing']['elapsed_ns'] / r['timing']['iterations'])
    short = tid.split('_')[0] + '-' + tid.split('_')[2].split('-')[0] if not tid.startswith('pcrec') else 'pcrec-' + tid.split('auto-')[1].split('-')[0]
    for k, v in rows.items():
        if k not in bad: med[k][short] = statistics.median(v)
for pat in sys.argv[1:]:
    out = []
    for (p, s), d in med.items():
        if p != pat or 'pcrec-caps' not in d: continue
        som = {t: v for t, v in d.items() if not t.startswith('pcrec') and t != 'vectorscan-block'}
        if not som: continue
        b = min(som, key=som.get)
        out.append((d['pcrec-caps'] - som[b], s, d.get('pcrec-caps'), d.get('pcrec-nocaps', float('nan')), b, som[b], d.get('vectorscan-block', float('nan'))))
    out.sort(reverse=True)
    print(f"== {pat}")
    for g, s, pc, pn, b, bn, vs in out[:4]:
        print(f"   {s:20} {size.get(s,0):>8}B  pcrec caps {pc:11.1f} nocaps {pn:11.1f}  best-SOM {b:16} {bn:11.1f}  VS-nosom {vs:10.1f}  pcrec/bestSOM x{pc/bn:.2f}")
