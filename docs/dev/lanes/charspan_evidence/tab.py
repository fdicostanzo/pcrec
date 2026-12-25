"""counts.tsv -> per form: instructions a byte and branch misses a KB over today's, median and range over the texts; answers checked."""
import sys,collections,statistics as st
R=collections.defaultdict(dict)
for l in open(sys.argv[1]):
    k,t,f,m,h,i,b,d=l.rstrip('\n').split('\t');R[k,t][f.replace('_search','').removesuffix('_s')]=(m,h,float(i),float(b),float(d))
bad=[(k,f) for k,v in R.items() for f in v if v[f][:2]!=v['today'][:2] and int(v['today'][0])>=0];print('cells',len(R),'forms with another answer:',bad[:10])
skip=set(sys.argv[2].split(',')) if len(sys.argv)>2 else {'nolett','onerun'}
fs=list(next(iter(R.values())))
for ks in ['abcdefg']+list('abcdefg'):
    print('--',ks);print('%-18s %s'%('form','instructions/byte over today: median (min..max) | branch misses/KB median, today | L1 misses'))
    for f in fs:
        c=[v for (k,t),v in R.items() if k in ks and t not in skip and f in v and v['today'][2]<200]
        if not c:continue
        q=[v[f][2]/v['today'][2] for v in c];print('%-18s %5.2f (%4.2f..%5.2f) | %6.1f %6.1f | %5.1f %5.1f'%(f,st.median(q),min(q),max(q),st.median(v[f][3] for v in c),st.median(v['today'][3] for v in c),st.median(v[f][4] for v in c),st.median(v['today'][4] for v in c)))
