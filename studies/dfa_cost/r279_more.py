"""TRACE=trace.tsv python3 -I r279_more.py -- review r279's re-scores (F1, F2, F5, F6). Copied from the critic's more.py; only the paths changed.
Its "default-shippable" set still holds words1200, which pcrec refuses by default: r279_ships.py corrects that."""
import os,sys
sys.argv=['x']
exec(open(os.path.dirname(os.path.abspath(__file__))+'/r279_mine.py').read().split("for V,d,n in((W")[0])
print('=====')
def ship32(n):
    c,s=int(M[n]['cells']),int(M[n]['states']); return 'P16' if c<=65535 else 'I16' if s<=32000 else 'P32'
def opt1(n): return 'P16' if int(M[n]['cells'])<=65535 else 'P32A'
S1=[k for k in ords if k[3]=='asis' and k[2]==ship32(k[0])]
O1=[k for k in ords if k[3]=='asis' and k[2]==opt1(k[0])]
rule34(W,dW,'WARM report form(P32 where refused)',S1,False)
rule34(C,dC,'COLD report form',S1,True); rule34(C,dC,'COLD report form',S1,False)
can=[k for k in S1 if int(M[k[0]]['states'])<=32000]
rule34(W,dW,'WARM only machines pcrec can build',can,False)
rule34(C,dC,'COLD only buildable',can,True)
rule34(W,dW,'WARM option-1 form',O1,False); rule34(C,dC,'COLD option-1 form',O1,True); rule34(C,dC,'COLD option-1 form',O1,False)
# as-shipped baseline: small machine in ITS shipped form
sb={}
for k in S1:
    b=(fam(k),k[1]); 
    if b not in sb or cells(k)<cells(sb[b]): sb[b]=k
for nm,P in(('as-shipped baseline, buildable',can),('as-shipped baseline, all',S1)):
    r={k:W[k]/W[sb[(fam(k),k[1])]] for k in P}; st={k:v>=1.5 for k,v in r.items()}
    w,t=cut(P,{k:cells(k) for k in P},st); ab={k[0] for k in P if cells(k)>t}; ty=[k for k in P if k[0] in ab and '.typical' in k[1]]
    print(nm,'n',len(P),'stutter',sum(st.values()),'bad',sum(v>=3 for v in r.values()),'cut',t,'wrong',w,round(100*w/len(P),1),'typ',sum(st[k] for k in ty),'of',len(ty),'worst',max((round(v,2),k[0],k[1]) for k,v in r.items()))
    print('  over65535 min/med/max',sorted(round(r[k],2) for k in P if cells(k)>65535))
    if 'all' in nm: print(' bad:',[(k[0],k[1],round(r[k],2)) for k in P if r[k]>=3])
# step
for lo in(0,20000):
  for kinds in(('hot','typical','adversarial'),('typical','adversarial')):
    v=[W[k]/W[k[:2]+('P16','asis')] for k in ords if k[2:]==('I16','asis') and k[:2]+('P16','asis') in W and cells(k)>=lo and k[1].split('.')[1] in kinds]
    print('step',lo,kinds,len(v),round(S.median(v),2),round(min(v),2),round(max(v),2))
# option1 on buildable
for V,d,n in((W,dW,'warm'),(C,dC,'cold')):
    v=[]
    for k in can:
        q=k[:2]+('P32A','asis')
        if cells(k)>65535 and '.hot' not in k[1] and (n=='warm' or(d[k]<=.05 and d[q]<=.05)): v.append(V[q]/V[k])
    print('option1 buildable',n,len(v),'pays',sum(x<=.9 for x in v),'loses',sum(x>=1.1 for x in v),round(S.median(v),2),round(min(v),2),round(max(v),2))
vs=[k for k in S1 if dC[k]>.05]; print('void cold among today-form',len(vs),'of',len(S1),[(k[0],k[1].split('.')[1]) for k in vs])
for F in ['P16','I16','P32','P32A','I32']:
    q=[k for k in keys if k[2:]==(F,'asis')]; print(F,sum(dC[k]>.05 for k in q),len(q))
for n in('json1','json3','json4','json5','json6','json8','pwS4_20','pwS3_70','words3000'):
    k=(n,M[n]['family']+'.typical.test',ship32(n),'asis'); print(n,'typ cold void' if dC[k]>.05 else 'ok',C[k],'base void',dC[base[(fam(k),k[1],k[2],k[3])]]>.05)
print('#### default-shippable: states<=32000 and cells<=190000 (forward machine alone)')
q=[k for k in can if cells(k)<=190000]
for nm,f in(('same-form',lambda k:ratio(W,k)),('as-shipped',lambda k:W[k]/W[sb[(fam(k),k[1])]])):
    r=sorted(((round(f(k),2),k[0],k[1].split('.')[1],cells(k)) for k in q),reverse=True); print(nm,len(q),'>=1.5:',sum(x[0]>=1.5 for x in r),r[:6])
print('machines over 190000 cells or 32000 states:',[(n,M[n]['cells'],M[n]['states']) for n in M if M[n]['family']!='row' and (int(M[n]['cells'])>190000 or int(M[n]['states'])>32000)])
def cutall(P,st):
    return [(t,sum((cells(k)>t)!=st[k] for k in P)) for t in(0,16384,63381,128170,307895,1678070)]
for nm,P in(('report form',S1),('option-1 form',O1)): print(nm,'wrong at each cut',cutall(P,{k:ratio(W,k)>=1.5 for k in P}))
