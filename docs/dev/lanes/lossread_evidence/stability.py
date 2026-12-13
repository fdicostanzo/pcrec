# R-1 support: pcrec's own set-grain median on each losing cell across the 11-24, 12-09 and 12-13 pcrec records
# (subjects restricted to those common to all three, by id+sha256); x = 12-13 / earlier.
import sys; sys.path.insert(0,'/home/pcrec/projects/pcrec/worktrees/lossread/docs/dev/lanes/lossread_evidence')
import myratio, csv, statistics
recs={'11-24':'pcrec_d6c5e71a5_auto-caps-simdna/*20261124T090806Z*','12-09':'pcrec_6a59f8296_auto-caps-simdna/*20261209T070737Z*','12-13':'pcrec_8ebbb8813_auto-caps-simdna/*20261213T102225Z*'}
L={k:myratio.load(v) for k,v in recs.items()}
cells=[(x['pattern'],x['regime']) for x in csv.DictReader(open('/home/pcrec/projects/pcrec-bench/docs/dev/measurements/2026-12-13-b156read/comp_cells.tsv'),delimiter='\t')
       if any(x[e+'_status']=='LOSS' for e in ['pcre2-jit','re2','rust','vs-som'])]
for pid,reg in cells:
    k=(pid,reg,'plain'); meds={}
    if not all(k in L[r][2] for r in L): print(pid,reg[:5],'absent in an earlier record'); continue
    subs=[s for s in L['12-13'][2][k] if all(s in L[r][2][k] and L[r][0][s]==L['12-13'][0][s] for r in L)]
    same=all(L[r][1][pid]==L['12-13'][1][pid] for r in L)
    for r in L:
        c=L[r][2][k]; tr=set.intersection(*[set(c[s]) for s in subs])
        meds[r]=statistics.median([sum(c[s][t] for s in subs) for t in tr])
    print(f"{pid:42s} {reg[:5]} n={len(subs):3d} 11-24 {meds['11-24']:13.0f} 12-09 {meds['12-09']:13.0f} 12-13 {meds['12-13']:13.0f}  x{meds['12-13']/meds['11-24']:.3f} x{meds['12-13']/meds['12-09']:.3f} pattern-same={same}")
