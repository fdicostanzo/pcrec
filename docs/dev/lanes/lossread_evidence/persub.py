import sys,json,glob,statistics,csv; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/lossread')
from myratio import D
exp={}
for r in csv.DictReader(open('/home/pcrec/projects/pcrec-bench/bench/capability/expectations.tsv'),delimiter='\t'):
    exp[(r['pattern'],r['subject'],r.get('regime'))]=r
cols=None
pid=sys.argv[1]; reg=sys.argv[2] if len(sys.argv)>2 else 'large-subject-throughput'
k=(pid,reg,'plain')
pc=D['pcrec'][2][k]
print(pid,reg)
for s in sorted(pc, key=lambda s:-statistics.median(pc[s].values())):
    m=statistics.median(pc[s].values())
    line=f"  {s:24s} pcrec {m:12.0f}"
    for e in ['jit','re2','rust','vs']:
        ec=D[e][2].get(k,{}).get(s)
        if ec: line+=f" {e} {statistics.median(ec.values()):11.0f}"
    ex=[v for kk,v in exp.items() if kk[0]==pid and kk[1]==s]
    if ex: line+="  exp:"+ ' '.join(f"{c}={ex[0][c]}" for c in ex[0] if c in('expected','start','end') )[:110]
    print(line)
