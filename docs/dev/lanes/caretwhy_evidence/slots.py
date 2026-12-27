"""the null arm's lean by the slot the two copies had: slots.py DIR"""
import sys,os,collections,statistics as st
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../carettime_evidence');import ana
C=ana.cells();O=sys.argv[1];R=collections.defaultdict(lambda:collections.defaultdict(list))
for f in os.listdir(O):
    if f[0]=='r':
        for l in open(f'{O}/{f}'):k,q,c,t,a,fl,cy,*_=l.split('\t');R[k,c,t][a].append((int(f[1:]),float(cy)))
g=lambda i,a,s:st.mean(v for j,v in R[i][a] if s is None or j%6==s)
for i in sorted(R,key=lambda i:-abs(g(i,'twin',None)/g(i,'today',None)-1))[:9]:
    m=min(v for _,v in R[i]['today']);p=max(j for j,_ in R[i]['today'])>=5 and range(6)
    print(i[0],i[1],i[2],C[i].kind,C[i].pat[:36],'| twin over today %.2f'%(g(i,'twin',None)/g(i,'today',None)),'| by layout%6:',' '.join('%.2f/%.2f'%(g(i,'today',s)/m,g(i,'twin',s)/m) for s in p))
