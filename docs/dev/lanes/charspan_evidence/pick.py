"""measure.tsv -> the table's pick against the best measured form. columns: pop pattern ucp cost todayform fwd rev one pick stamps text matches osz(today,code,row) instr(3) brmiss(3)"""
import sys,collections,statistics as st
P=collections.OrderedDict();bad=[]
for l in open(sys.argv[1]):
    f=l.rstrip('\n').split('\t')
    if f[3]=='FAILED' or len(f)<21:continue
    k=(f[1],f[2]);e=P.setdefault(k,dict(pop=f[0],cost=int(f[3]),form=f[4].split('/')[0],n=int(f[5])+int(f[6]),one=f[7],pick=f[8],st=f[9],z=list(map(int,f[12:15])),t={}))
    if any('!' in x for x in f[15:18]):bad.append((k,f[10],f[15:18]))
    e['t'][f[10]]=([float(x.strip('!')) for x in f[15:18]],[float(x) for x in f[18:21]])
print(len(P),'patterns; answers unlike today\'s:',len(bad),bad[:6])
for k in set(b[0] for b in bad):P.pop(k,None)        # counted wrongly (parser) or today gives up: out of every number below
print(len(P),'left')
def rat(e,i,j):return {t:max(v[0][i],.05)/max(v[0][j],.05) for t,v in e['t'].items()}
def show(nm,S,i,j):
    if not S:return
    m=[st.median(rat(e,i,j).values()) for e in S];w=sorted(((max(rat(e,i,j).values()),max(rat(e,i,j),key=rat(e,i,j).get),k) for k,e in P.items() if e in S),reverse=True)
    print('%-44s n=%3d  median %.2f  over 1.5: %d  over 4 on some text: %d'%(nm,len(S),st.median(m),sum(x>1.5 for x in m),sum(x[0]>4 for x in w)))
    for x in w[:5]:print('      worst %.1f on %s: %s%s'%(x[0],x[1],x[2][0][:70],' --ucp' if x[2][1]=='ucp' else''),'|',P[x[2]]['st'][:110])
V=list(P.values());C=[e for e in V if e['pick'] in('wide-class','forced')];B=[e for e in V if e['pick']=='byte-step']
show('table says character: code over today',C,1,0);show('table says byte: code over today',B,1,0);show('code over rows, all',V,1,2)
print('\nby today\'s locate form or front (code over today)')
g=collections.defaultdict(list)
for e in V:
    s=e['st'].split(';');k='landmark-walk' if'landmark-walk' in s else'rev-end' if'rev-end' in s else'cover' if'cover' in s else'empty' if'empty' in s else'VM engine' if s.count('vm') else 'char-step' if 'char-step' in s else 'scan'
    g[k].append(e)
for k,S in g.items():show('  '+k,S,1,0)
print('\nbytes of object, code against rows, by states')
for lo,hi in((0,4),(5,16),(17,64),(65,256),(257,9999)):
    S=[e for e in V if lo<=e['n']<=hi]
    if S:print('  states %d..%d n=%d: object bytes today %d, code %d, rows %d (medians); instructions code/rows %.2f; branch misses/KB code %.0f rows %.0f; code larger than rows in %d'%(lo,hi,len(S),*[st.median(e['z'][i] for e in S) for i in range(3)],st.median(st.median(rat(e,1,2).values()) for e in S),*[st.median(st.median(v[1][i] for v in e['t'].values()) for e in S) for i in(1,2)],sum(e['z'][1]>e['z'][2] for e in S)))
TZ=lambda e:e['z'][1] if e['n']<=16 else e['z'][2]
print('\nobject bytes with the table\'s own code-or-rows pick, over today: picked character median %.2f, larger than today %d of %d; worst %s'%(st.median(TZ(e)/e['z'][0] for e in C),sum(TZ(e)>e['z'][0] for e in C),len(C),sorted(((round(TZ(e)/e['z'][0],2),e['z'],k[0]) for k,e in P.items() if e in C),reverse=True)[:4]))
print('\nobject bytes, character code over today: picked character %.2f, picked byte %.2f; larger than today: %d of %d and %d of %d'%(st.median(e['z'][1]/e['z'][0] for e in C),st.median(e['z'][1]/e['z'][0] for e in B),sum(e['z'][1]>e['z'][0] for e in C),len(C),sum(e['z'][1]>e['z'][0] for e in B),len(B)))
for lo,hi in((0,5),(6,12),(13,30),(31,68),(69,227),(228,9999)):
    S=[e for e in V if lo<=e['cost']<=hi]
    if S:print('  cost %d..%d n=%d: code/today instructions %.2f, object bytes %.2f'%(lo,hi,len(S),st.median(st.median(rat(e,1,0).values()) for e in S),st.median(e['z'][1]/e['z'][0] for e in S)))
print('\n--- patterns whose answers differ');print(sorted(set(b[0] for b in bad)))
print('\n--- only texts where BOTH forms really walk (today and code over 2 instructions a byte)')
def wr(e,i,j):
    q=[v[0][i]/v[0][j] for v in e['t'].values() if v[0][0]>2 and v[0][1]>2];return st.median(q) if q else None
for nm,S in(('character',C),('byte',B)):
    m=[(wr(e,1,0),k) for k,e in P.items() if e in S and wr(e,1,0)];v=sorted(x[0] for x in m)
    print('picked %-9s n=%d median %.2f quartiles %.2f %.2f; code cheaper in %d, over 1.25 in %d'%(nm,len(v),st.median(v),v[len(v)//4],v[3*len(v)//4],sum(x<1 for x in v),sum(x>1.25 for x in v)))
    for x in sorted(m,reverse=True)[:10]:print('    %.2f %s%s | %s'%(x[0],x[1][0][:60],' --ucp' if x[1][1]=='ucp' else'',P[x[1]]['st'][:90]))
print('code over rows where both walk, by states:')
for lo,hi in((0,4),(5,16),(17,64),(65,9999)):
    q=[st.median(z) for e in V if lo<=e['n']<=hi for z in [[v[0][1]/v[0][2] for v in e['t'].values() if v[0][1]>5]] if z]
    b=[st.median(z) for e in V if lo<=e['n']<=hi for z in [[v[1][1]-v[1][2] for v in e['t'].values() if v[0][1]>5]] if z]
    if q:print('  %d..%d n=%d instructions %.2f, extra branch misses/KB %.1f'%(lo,hi,len(q),st.median(q),st.median(b)))
print('--- texts where today skips (under 2) and the code form walks (over 2): by today\'s mechanism')
c=collections.Counter()
for k,e in P.items():
    if any(v[0][0]<2<v[0][1] for v in e['t'].values()):c[e['pick'],e['st']]+=1
for x,n in c.most_common(40):print('  ',n,x)
print('\n--- every pattern over 1.25 where both walk, by today\'s front')
c=collections.defaultdict(list)
for k,e in P.items():
    q=wr(e,1,0)
    if q and q>1.25:c[e['st']].append((round(q,2),k[0],e['pick'],e['n']))
for s,v in sorted(c.items(),key=lambda x:-len(x[1])):print(len(v),s,sorted(v,reverse=True)[:6])
print('\n--- where both walk, by the class cost (states of one character\'s byte machine, summed)')
for lo,hi in((0,12),(13,30),(31,68),(69,227),(228,9999)):
    q=[(wr(e,1,0),st.median(v[1][1]-v[1][0] for v in e['t'].values())) for e in V if lo<=e['cost']<=hi and wr(e,1,0) and e['st'] in('byte-class;dfa;none;unanchored','byte-class-bounded;dfa;none;unanchored','char-step;dfa;none','char-step;dfa;dominated;none','byte-class;dfa;dominated;none;unanchored','byte-class;dfa;emitted;none;unanchored')]
    if q:print('  cost %d..%d, DFA with the same front n=%d: instructions %.2f, extra branch misses/KB %.1f'%(lo,hi,len(q),st.median(x[0] for x in q),st.median(x[1] for x in q)))
print('\n--- the pick against the best measured form (instructions where both walk; the same front only)')
SAME=lambda e:e['st'].split(';')[0] in('byte-class','byte-class-bounded','char-step') and 'emitted' not in e['st'] and 'vm' not in e['st'] and 'landmark-walk' not in e['st']
for nm,S in(('character',C),('byte',B)):
    q=[(wr(e,1,0),k[0]) for k,e in P.items() if e in S and wr(e,1,0) and SAME(e)]
    print(nm,'n',len(q),'median %.2f'%st.median(x[0] for x in q),'within 1/1.25..1.25:',sum(.8<=x[0]<=1.25 for x in q),'| character better:',len([x for x in q if x[0]<.8]),sorted(x for x in q if x[0]<.8)[:5],'| byte better:',len([x for x in q if x[0]>1.25]),sorted((x for x in q if x[0]>1.25),reverse=True)[:12])
print('\n--- the same, by row: forced (today steps by character already) apart from wide-class')
for nm in('forced','wide-class','byte-step'):
    for lo,hi in((0,68),(69,227),(228,9999)):
        q=sorted((wr(e,1,0),k[0]) for k,e in P.items() if e['pick']==nm and lo<=e['cost']<=hi and wr(e,1,0) and SAME(e))
        if q:print('  %-10s cost %d..%d n=%d median %.2f; under 0.8 %d, over 1.25 %d; e.g. %s'%(nm,lo,hi,len(q),st.median(x[0] for x in q),sum(x[0]<.8 for x in q),sum(x[0]>1.25 for x in q),[(round(a,2),b[:30]) for a,b in q[::max(1,len(q)//6)]]))
q=[wr(e,1,0) for e in V if e['pick']=='wide-class' and wr(e,1,0) and SAME(e)];print('  wide-class, all',len(q),'median %.2f'%st.median(q))
q=[wr(e,1,0) for k,e in P.items() if e['pick']=='forced' and wr(e,1,0) and SAME(e)];print('  forced, all',len(q),'median %.2f'%st.median(q),'over 1.25',sum(x>1.25 for x in q))
