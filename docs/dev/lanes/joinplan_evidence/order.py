#!/usr/bin/env python3
"""joinplan: is today's choice "the least whole path, by the order of the rows"? python3 -B order.py FULL.jsonl
(1) every order of the slots: on how many patterns the least path differs from today's; (2) the rows that turn to yes only because
another row was struck (a condition that names another option), and the patterns where that happens; (3) with those rows' answers taken as
they are with nothing struck, the least path again."""
import json,sys,os,re,itertools,collections as C
D=os.path.dirname(os.path.abspath(__file__))
R=[json.loads(l) for l in open(sys.argv[1])]
src=open(D+'/../../../../src/gen/emit_dfa.c').read();t=src[src.index('static const CandRow cand_rows[] = {'):src.index('#define CAND_NROWS')]
rank={}
for m in re.finditer(r'\.c = \{ (?:\.name = )?"([^"]+)"',t):rank[m.group(1)]=len(rank)
S=['LOCATE','WINDOW','PRESENCE','WIDTH','FIRST','NEXT','RETRY','BOUND','RECOVER','FINISH']
def rows(x):
    d=[[] for _ in S]
    for s,w in x['p']:d[S.index(s)].append(rank[w])
    return tuple(tuple(sorted(v)) for v in d)
A=[]
for r in R:
    P=[(set(b),rows(x)) for b,x in r['paths'] if x['rc']==0]
    if P:A.append((r,P))
print('patterns',len(A))
def bad(o,sel=lambda r,P:P):
    n=0
    for r,P in A:
        Q=sel(r,P);k=lambda x:tuple(x[1][i] for i in o)
        n+=min(map(k,Q))!=k(P[0])
    return n
free=[S.index(x) for x in('LOCATE','PRESENCE','FIRST','NEXT','RETRY','FINISH')];rest=[i for i in range(10) if i not in free]
v=sorted((bad(list(o)+rest),[S[i] for i in o]) for o in itertools.permutations(free))
print('of',len(v),'slot orders, patterns that differ: best',v[0],'worst',v[-1])
name={v:k for k,v in rank.items()};fl=C.Counter();pats=set();by=C.Counter()
def flips(r,P):
    t0=P[0][1];out=[]
    for b,x in P:
        f=[(i,w) for i in range(10) for w in x[i] if t0[i] and w<min(t0[i])]
        out.append(f)
    return out
clean={}
for r,P in A:
    F=flips(r,P);s=set()
    for (b,x),f in zip(P,F):
        for i,w in f:s.add((S[i],name[w]))
    for q in s:fl[q]+=1
    if s:pats.add(r['i'])
    clean[r['i']]=[p for p,f in zip(P,F) if not f]
print('patterns where striking one row turns a better row to yes:',len(pats));[print('   ',n,*q) for q,n in fl.most_common()]
v2=[]

sel=lambda r,P:clean[r['i']]
b,o=min((bad(list(o)+rest,sel),o) for o in itertools.permutations(free));o=list(o)+rest
print('best order',[S[i] for i in o],b)
for r,P in A:
    k=lambda x:tuple(x[1][i] for i in o);m=min(sel(r,P),key=k)
    if k(m)!=k(P[0]):print('   ',repr(r['p']),r['enc'],'today',[(S[i],[name[w] for w in P[0][1][i]]) for i in o if P[0][1][i]!=m[1][i]],'least',[(S[i],[name[w] for w in m[1][i]]) for i in o if P[0][1][i]!=m[1][i]],'struck',m[0])
