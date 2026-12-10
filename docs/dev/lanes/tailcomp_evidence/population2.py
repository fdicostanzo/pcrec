#!/usr/bin/env python3
"""Reads population.json (population.py's dump) and prints, per behind cell
(ratio > 2): best competitor overall, best start-of-match-returning
competitor (everything except vectorscan block-nosom), and the subject that
dominates pcrec's set sum with its per-subject ratio vs each best."""
import json, sys
d = json.load(open(sys.argv[1]))
thr = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
print("pattern\tarm\tx_best\tbest\tx_best_som\tbest_som\ttop_subject(pcrec share)\tpcrec_ns\tbest_ns\tbestsom_ns")
for pat, arm, best, ratio, allc, ps, bs in d:
    if ratio <= thr: continue
    som = {c: r for c, r in allc.items() if 'nosom' not in c}
    bsom = min(som, key=som.get)
    xsom = ratio / som[bsom]
    tot = sum(ps.values())
    top = max(ps, key=ps.get)
    print(f"{pat}\t{arm.split('auto-')[1].split('-')[0]}\tx{ratio:.1f}\t{best.split('_')[0]}\tx{xsom:.1f}\t{bsom.split('_')[0]}-{bsom.split('_')[2].split('-')[0]}\t{top}({ps[top]/tot:.0%})\t{ps[top]:.0f}\t{bs[top]:.0f}\t-")
