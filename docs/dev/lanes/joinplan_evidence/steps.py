#!/usr/bin/env python3
"""joinplan: from price.py's file: do all paths answer alike; how often a choice made slot by slot throws away the path a comparison of
whole paths takes. Cost of a path = geometric mean over the three texts of its instructions over today's. python3 -B steps.py PRICE.jsonl"""
import json,sys,math,itertools,statistics as st,collections as C
R=[json.loads(l) for l in open(sys.argv[1]) if l.endswith('\n')]
S=['LOCATE','WINDOW','PRESENCE','WIDTH','FIRST','NEXT','RETRY','BOUND','RECOVER','FINISH']
def rows(x):
    d=[[] for _ in S]
    for s,w in x['p']:d[S.index(s)].append(w)
    return tuple(tuple(sorted(v)) for v in d)
wrong=[];gu=[];odd=0;T=[];n=0
for r in R:
    P=[(b,x) for b,x in r['out'] if x.get('rc')==0]
    odd+=len(r['out'])-len(P)
    if len(P)<2 or P[0][0]:continue
    n+=len(P)
    for b,x in P[1:]:
        for a,c in zip(P[0][1]['r'],x['r']):
            if a[2:]!=c[2:]:
                t=(r['p'],','.join(b),a[0]);(gu if a[0]=='T' and int(a[2])!=int(c[2]) and min(int(a[2]),int(c[2]))<0 else wrong).append(t)
    if any(int(a[2])<0 for b,x in P for a in x['r']):continue
    t0=[int(a[1]) for a in P[0][1]['r'][:3]]
    Q=[(rows(x),math.exp(sum(math.log(int(a[1])/z) for a,z in zip(x['r'],t0))/3),b,[int(a[1])/z for a,z in zip(x['r'],t0)]) for b,x in P]
    T.append((r,Q))
print('patterns',len(R),'with two paths or more',len(T),'paths run',n,'did not build or run',odd)
print('answers differ:',len(wrong),wrong[:3],'| a give-up on one side:',len(gu),sorted({(a,b) for a,b,c in gu})[:4])
def greedy(Q,o):
    L=list(Q)
    for i in o:
        # each row of this slot stands with the first (today's order) path that has it
        f={}
        for q in L:f.setdefault(q[0][i],q)
        w=min(f.values(),key=lambda q:q[1])[0][i];L=[q for q in L if q[0][i]==w]
    return min(L,key=lambda q:q[1])
best=[min(Q,key=lambda q:q[1])[1] for r,Q in T]
q=lambda v,p:sorted(v)[int(p*(len(v)-1))]
print('today / best whole path: median %.3f, 90 %% %.3f, worst %.1f'%(q([1/b for b in best],.5),q([1/b for b in best],.9),max(1/b for b in best)))
for m in(1.02,1.1,1.25):print('   today is worse than the best whole path by over %d %%: %d'%(round(m*100-100),sum(1/b>m for b in best)))
print('   and the best is no slower than today on any of the three texts (over 10 %% better): %d'%sum(any(1/x[1]>1.1 and max(x[3])<1.02 for x in Q) for r,Q in T))
for nm,o in(('the paths order',[0,1,2,3,4,5,6,7,8,9]),('NEXT first',[5,6,9,2,0,4,1,3,7,8]),('engine out: LOCATE,NEXT,PRESENCE',[0,5,2,4,1,3,6,7,8,9])):
    g=[greedy(Q,o)[1] for r,Q in T];x=[a/b for a,b in zip(g,best)]
    print('slot by slot, %s: misses the best whole path by over 2 %%: %d, 10 %%: %d, worst %.2f'%(nm,sum(v>1.02 for v in x),sum(v>1.1 for v in x),max(x)))
c=C.Counter();ex={}
for (r,Q),b in zip(T,best):
    if 1/b>1.1:
        m=min(Q,key=lambda q:q[1]);k=','.join(m[2]);c[k]+=1;ex.setdefault(k,(r['p'][:40],round(b,2),[round(z,2) for z in m[3]]))
for k,v in c.most_common(14):print('   ',v,k,ex[k])
print('worst five:')
for (r,Q),b in sorted(zip(T,best),key=lambda z:z[1])[:5]:
    m=min(Q,key=lambda q:q[1]);print('   ',repr(r['p'][:60]),r['enc'],'struck',m[2],[round(1/z,1) for z in m[3]])
print('where slot by slot (the paths order) misses by over 2 %:')
for r,Q in T:
    a=greedy(Q,range(10))[1];b=min(q[1] for q in Q)
    if a/b>1.02:print('   ',repr(r['p'][:60]),r['enc'],round(a,2),'against',round(b,2),greedy(Q,range(10))[2],min(Q,key=lambda q:q[1])[2])
