#!/usr/bin/env python3
"""joinplan2: what a slot-by-slot choice needs to know (review r375 F1; the model is the critic's, run again). python3 -B prices.py PRICE.jsonl..
Three rules over price.py's files, each scored by its loss against the best whole path: the finished cost of every path known; today's
first row; one average price per row, learned from the OTHER patterns (where at least three show it, else no effect)."""
import json,sys,math,collections as C
S=['LOCATE','WINDOW','PRESENCE','WIDTH','FIRST','NEXT','RETRY','BOUND','RECOVER','FINISH']
R=[json.loads(l) for f in sys.argv[1:] for l in open(f) if l.endswith('\n')]
def rows(x):
    d=[[] for _ in S]
    for s,w in x['p']:d[S.index(s)].append(w)
    return tuple(tuple(sorted(v)) for v in d)
T=[]
for r in R:
    P=[(b,x) for b,x in r['out'] if x.get('rc')==0]
    if len(P)<2 or P[0][0] or any(int(a[2])<0 for b,x in P for a in x['r']):continue
    t0=[int(a[1]) for a in P[0][1]['r'][:3]]
    T.append([(rows(x),math.exp(sum(math.log(int(a[1])/z) for a,z in zip(x['r'],t0))/3)) for b,x in P])
def slots(Q,cost):
    L=list(Q)
    for i in range(10):
        f={}
        for q in L:f.setdefault(q[0][i],q)
        w=min(f.values(),key=cost)[0][i];L=[q for q in L if q[0][i]==w]
    return min(L,key=cost)
E=C.defaultdict(list)
for j,Q in enumerate(T):
    for q in Q[1:]:
        d=[(i,Q[0][0][i],q[0][i]) for i in range(10) if q[0][i]!=Q[0][0][i]]
        if len(d)==1:E[d[0]].append((j,math.log(q[1])))
def price(j,k):
    v=[x for jj,x in E.get(k,[]) if jj!=j];return sum(v)/len(v) if len(v)>=3 else 0.0
best=[min(q[1] for q in Q) for Q in T]
def say(n,v):print('%-55s over 10 %% behind the best: %3d of %d | than today, over 10 %% worse %d, better %d'%(n,sum(a/b>1.1 for a,b in zip(v,best)),len(T),sum(a>1.1 for a in v),sum(a<1/1.1 for a in v)))
say('slot by slot, the finished costs known',[slots(Q,lambda q:q[1])[1] for Q in T])
say("today's order",[1.0]*len(T))
say('slot by slot, one average price per row',[min(Q,key=lambda q:sum(price(j,(i,Q[0][0][i],q[0][i])) for i in range(10) if q[0][i]!=Q[0][0][i]))[1] for j,Q in enumerate(T)])
print('costs the first rule reads:',sum(len(Q) for Q in T))
