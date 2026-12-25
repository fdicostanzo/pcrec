"""sim.tsv -> which row takes each pattern: counts by table, corpus and generated, with the shortest example"""
import sys,collections
R=[l.rstrip('\n').split('\t') for l in open(sys.argv[1])]
N=['min-size','size','balanced','speed','max-speed'];C={k:11+i for i,k in enumerate(N)}
def tab(t,col,rows):
    print('\n##',t);c=collections.Counter((r[0]=='generated',r[col]) for r in rows if len(r)>col);names=[]
    for r in rows:
        if len(r)>col and r[col] not in names:names.append(r[col])
    for n in names:
        ex=min((r for r in rows if len(r)>col and r[col]==n),key=lambda r:(r[0]=='generated',len(r[1])));print('  %-16s corpus %4d  generated %4d   e.g. %s%s'%(n,c[False,n],c[True,n],ex[1][:70],' --ucp' if ex[2]=='ucp' else''))
print(len(R),'patterns:',collections.Counter(r[0] for r in R))
for d in N:tab('byte or character, at '+d,C[d],R)
st=[r for r in R if r[C['balanced']] in('wide-class','forced') and len(r)>16]
print('\nof the',len(st),'that step by character at balanced:')
for i,t in enumerate(('start','state as code or table','a state\'s own loop','class test')):tab(t,16+i,st)
al=[r for r in R if len(r)>16];print('\nall',len(al),'whose character machine builds:')
for i,t in enumerate(('start','state as code or table','a state\'s own loop','class test')):tab(t+' (all)',16+i,al)
q=sorted(int(r[7])+int(r[8] or 0) for r in st);print('\nstates (forward+reverse) of those that step: median %d, 90%% %d, 95%% %d, largest %d'%(q[len(q)//2],q[len(q)*9//10],q[len(q)*19//20],q[-1]))
print('over the limit:',[(r[0],r[1][:60],r[10]) for r in R if r[10]!='-'][:12],sum(r[10]!='-' for r in R))
print('today, of the corpus patterns that step:',collections.Counter(r[4].split('/')[0] for r in st if r[0]!='generated'))
b=collections.Counter();[b.update([r[4].split('/')[0]]) for r in R if r[0]!='generated' and r[C['balanced']]=='byte-step'];print('today, of those that stay:',b)
