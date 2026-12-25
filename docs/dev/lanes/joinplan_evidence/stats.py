#!/usr/bin/env python3
"""joinplan: the numbers of the note, from paths.py's file. python3 -B stats.py FULL.jsonl"""
import json,sys,collections as C,statistics as st,itertools
R=[json.loads(l) for l in open(sys.argv[1]) if l.endswith('\n')]
A=[r for r in R if r['paths']]
def q(v):v=sorted(v);return f'median {st.median(v):g}, 90 % {v[int(.9*len(v))]}, 95 % {v[int(.95*len(v))]}, worst {v[-1]}'
print('patterns',len(R),'compile',len(A),'capped',sum('capped' in r['first'] for r in A))
ok=lambda r:[(b,x) for b,x in r['paths'] if x['rc']==0]
print('whole paths that give different C text:',q([len({x['h'] for b,x in ok(r)}) for r in A]))
print('one path only:',sum(len({x['h'] for b,x in ok(r)})==1 for r in A))
# without the rows that only serve match-here
print('the same, counting search choices only (verify-at not struck):',q([len({x['h'] for b,x in ok(r) if 'verify-at' not in b}) for r in A]))
print('paths tried',sum(len(r['paths']) for r in A),'the compiler refused',sum(x['rc']!=0 for r in A for b,x in r['paths']))
e=C.Counter()
for r in A:
    for b,x in r['paths']:
        if x['rc']:e[x.get('err','').replace('pcrec: ','')[:96]]+=1
for k,v in e.most_common(9):print('   ',v,k)
print('patterns with at least one refused path',sum(any(x['rc'] for b,x in r['paths']) for r in A))
# lexicographic test: rank of a row = its place among the slot's rows; is today's path the least, for which slot order?
import re,os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../src/gen/emit_dfa.c')).read()
t=src[src.index('static const CandRow cand_rows[] = {'):src.index('#define CAND_NROWS')]
rank={};n=0
for m in re.finditer(r'\.c = \{ (?:\.name = )?"([^"]+)"',t):rank[m.group(1)]=n;n+=1
print('rows',n)
S=['LOCATE','WINDOW','PRESENCE','WIDTH','FIRST','NEXT','RETRY','BOUND','RECOVER','FINISH']
def key(x,o):
    d=C.defaultdict(list)
    for s,w in x['p']:d[s].append(rank[w])
    return [sorted(d.get(s,[])) for s in o]
for o in (S,['LOCATE','BOUND','NEXT','WINDOW','PRESENCE','WIDTH','FIRST','RETRY','RECOVER','FINISH'],['LOCATE','BOUND','FIRST','NEXT','PRESENCE','WINDOW','WIDTH','RETRY','RECOVER','FINISH']):
    bad=[];w=C.Counter()
    for r in A:
        P=ok(r);t0=key(P[0][1],o);k=min((key(x,o) for b,x in P))
        if k!=t0:
            bad.append(r);w[next(s for s,a,b in zip(o,t0,k) if a!=b)]+=1
    print('least path by row order, slots',','.join(x[:4] for x in o),': differs from today on',len(bad),dict(w),[r['p'][:30] for r in bad[:4]])
# time
b=C.defaultdict(list);tot=[]
for r in A:
    f=r['first']
    for n,ns,s in f['b']:b[n].append(int(ns))
    tot.append(sum(int(x[1]) for x in f['b']))
print('machine builds, CPU us at default:');[print('   ',n,len(v),q([x/1000 for x in v]),'sum ms',round(sum(v)/1e6)) for n,v in sorted(b.items())]
fb=C.Counter();np=C.Counter()
for r in A:
    np[len(r['first']['fb'])]+=1
    for x in r['first']['fb']:fb[x[0]+' '+x[1].split(' ')[0]]+=1
print('retries per compile',dict(np));print('by rung',fb.most_common())
