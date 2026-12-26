import sys,collections,statistics as st
sys.path.insert(0,'/home/pcrec/projects/pcrec/worktrees/tagcensus/docs/dev/lanes/tagcensus_evidence')
import ana
S=ana.S
P,D,M,red,sh=ana.load(S+'/time.tsv',S+'/b.build.tsv',0)
X=collections.defaultdict(list);By={}
for l in open(S+'/time.tsv'):
    k,q,t,a,by,m,fl,*y=l.rstrip('\n').split('\t');t='record' if t=='t.record' else t
    X[k,t,a].append([float(v) for v in y]);By[k,t]=(by,m)
g=lambda k,t,a,c:st.median(v[c] for v in X[k,t,a])
print('red',red,'shared',len(sh))
sp=sorted(max(v[0] for v in x)/min(v[0] for v in x)-1 for x in X.values());n=len(sp)
print('spread of 3 rounds: median %.4f p95 %.4f max %.3f'%(sp[n//2],sp[int(.95*n)],sp[-1]))
lose=set()
for (k,t,a) in X:
    if a in('table','code') and k in P and P[k]['src']!='brief':
        if all(X[k,t,a][q][0]/X[k,t,'today'][q][0]>1.044 for q in range(3)):lose.add(k)
lose|={k for k in P if P[k]['pat']=='(a|ab)(c|bcd)'}
for k in sorted(lose,key=lambda k:P[k]['pat']):
    print('\n',k,P[k]['klass'],P[k]['src'],P[k]['states'],P[k]['pat'][:150])
    for t in ana.KINDS:
        if (k,t,'today') in X:
            print('  %-7s by,m %s'%(t,By[k,t]),' | '.join('%s cyc %.0f ins %.0f miss %.1f'%(a,*[g(k,t,a,c) for c in(0,1,2)]) for a in('today','today2','stub','table','code')))
