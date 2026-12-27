"""r62cause: place.sh's result as a table. Per text and placement: the median over launches of instructions, taken jumps and misses a
unit for each arm, and of ns relative to K in the same launch round. python3 -I ptab.py RESULT.tsv"""
import sys,collections,statistics as st
d=collections.defaultdict(dict);arms=[]
for l in open(sys.argv[1]):
    f=l.rstrip('\n').split('\t');p,i,a,t=int(f[0]),int(f[1]),f[2],f[3]
    if a not in arms:arms.append(a)
    d[t,p][i,a]=[float(x) for x in f[9:14]]+[f[8],f[6]]
arms.sort(key='K K2 R RC RT'.split().index)
for t in dict.fromkeys(k[0] for k in d):
    print('text',t,'| misses a unit, median [min max] over launches | ns over K, median | instructions, taken jumps')
    allr=collections.defaultdict(list);allm=collections.defaultdict(list)
    for p in sorted(k[1] for k in d if k[0]==t):
        x=d[t,p];I=sorted({i for i,_ in x});o=[]
        for a in arms:
            m=[x[i,a][3] for i in I];r=[x[i,a][4]/x[i,'K'][4] for i in I];allr[a]+=r;allm[a]+=m
            o.append(f"{a} {st.median(m):.4f} [{min(m):.4f} {max(m):.4f}] x{st.median(r):.3f}")
        print(f' pad {p:3}  '+'  '.join(o))
    for a in arms:
        y=[v[z] for (tt,_),e in d.items() if tt==t for (i,b),v in e.items() if b==a for z in [slice(0,5)]]
        q=st.quantiles(allr[a],n=20)if len(allr[a])>1 else [1]*19
        print(f' all  {a:2} misses {st.median(allm[a]):.4f}  ns/K median {st.median(allr[a]):.3f} q05 {q[0]:.3f} q95 {q[-1]:.3f}  ns {st.median(v[4] for v in y):.4f}  instr {st.median(v[1] for v in y):.2f}  taken {st.median(v[2] for v in y):.2f}')
bad={(k,i,a) for k,e in d.items() for (i,a),v in e.items() if v[5]!='0'};h=collections.defaultdict(set)
for (t,_),e in d.items():
    for v in e.values():h[t].add(v[6])
print('flagged lines',len(bad),'| answers differ on',[t for t in h if len(h[t])>1])
