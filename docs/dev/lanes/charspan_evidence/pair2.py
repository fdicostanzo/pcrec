"""instructions, branch misses a KB: each form over today's, per text and pattern (first or second text set)"""
import sys,collections,statistics as st
R=collections.defaultdict(dict)
for l in open(sys.argv[1]):
    f=l.rstrip('\n').split('\t');R[f[0],f[1]][f[2].replace('_search','').removesuffix('_s')]=(float(f[5]),float(f[6]),f[3],f[4])
T=sorted({t for k,t in R});F=['utf8_code_span','utf8_code_flat','utf8_row_flat','cp_code_span','trial_code_span','trial','vm']
bad=[(k,f) for k,v in R.items() for f in v if v[f][2:]!=v['today'][2:]];print(len(R),'cells; answers unlike today:',bad[:8],len(bad))
print('%-12s'%'text'+''.join('%-17s'%f for f in F)+' (instructions over today, median of patterns; [branch misses/KB])')
for t in T+[None]:
    o='%-12s'%(t or 'ALL')
    for f in F:
        q=[(v[f][0]/v['today'][0],v[f][1]) for (k,x),v in R.items() if(t is None or x==t) and x not in('nolett','onerun') and f in v and 0<v['today'][0]<300];o+='%-17s'%('%.2f [%.0f]'%(st.median(x[0] for x in q),st.median(x[1] for x in q)) if q else'-')
    print(o,'today [%.0f]'%st.median(v['today'][1] for (k,x),v in R.items() if t is None or x==t))
