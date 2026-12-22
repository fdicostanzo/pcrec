"""TRACE=trace.tsv python3 -I r279_ships.py -- the timed figures of the machines pcrec's default limits let through (r279 F1-F3, lane dfacost3).
Refused by default, so left out: past 32,000 states; past the source cap (json7, json8, words3000, and words1200: results/caps.out); and logS80,
whose construction passes 32,000 states in span_row.md's model (results/r279_model.txt). `searched`: also not a whole-line machine."""
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/r279_more.py').read().split("rule34(W,dW,'WARM report")[0])
sb={}
for k in S1:
    b=(fam(k),k[1])
    if b not in sb or cells(k)<cells(sb[b]): sb[b]=k
OVER={'json7','json8','words3000','words1200','logS80'}
fits=lambda n:int(M[n]['states'])<=32000 and n not in OVER
srchd=lambda n:M[n]['family'] in('words','nth','pwS','logS')
ship=lambda k:W[k]/W[sb[(fam(k),k[1])]]
sets=(('all timed',lambda n:True),('within limits',fits),('within limits, searched',lambda n:fits(n) and srchd(n)))
for nm,f in sets:
    q=[k for k in S1 if f(k[0])]; print('##',nm,len({k[0] for k in q}),'machines',len(q),'points')
    for lab,g in(('same loop form',lambda k:ratio(W,k)),('as shipped',ship)):
        r=sorted(((round(g(k),2),k[0],k[1].split('.')[1],round(W[k],2)) for k in q),reverse=True)
        print('  ',lab,'>=1.5:',sum(x[0]>=1.5 for x in r),'>=3:',sum(x[0]>=3 for x in r),r[:4],'typical:',[x for x in r if x[2]=='typical'][:3])
    st={k:ship(k)>=1.5 for k in q}; w,t=cut(q,{k:cells(k) for k in q},st); print('   as shipped, best cut on cells',t,'wrong',w)
    v=[W[k[:2]+('P32A','asis')]/W[k] for k in q if cells(k)>65535 and '.hot' not in k[1]]
    print('   32-bit folded offsets above 65,535 cells:',len(v),'points, pays',sum(x<=.9 for x in v),'loses',sum(x>=1.1 for x in v),'median',round(S.median(v),2),'range',round(min(v),2),round(max(v),2))
print('## each machine: cells, form, ns per byte typical / adversarial, as shipped typical / adversarial')
for n in M:
    if M[n]['family']=='row': continue
    kt,ka=[(n,f"{M[n]['family']}.{x}.test",ship32(n),'asis') for x in('typical','adversarial')]
    print(n,M[n]['cells'],ship32(n),round(W[kt],2),round(W[ka],2),round(ship(kt),2),round(ship(ka),2),'' if fits(n) else 'REFUSED','' if srchd(n) else 'whole-line',sep='\t')
print('## loop change, 16-bit indexed over premultiplied')
for n in('nth11','nth12','json5'): print(n,*(round(W[(n,M[n]['family']+f'.{x}.test','I16','asis')]/W[(n,M[n]['family']+f'.{x}.test','P16','asis')],2) for x in('typical','adversarial')))
o=[k for k in S1 if dC[k]>.05]; b=[k for k in S1 if dC[k]<=.05 and dC[base[(fam(k),k[1],k[2],k[3])]]>.05]
print('## cold: noisy themselves',len(o),'dropped for a noisy baseline',len(b))
print('## option-1 form, typical, above 128,170 cells:',[(k[0],round(ratio(W,k),2)) for k in O1 if cells(k)>128170 and '.typical' in k[1]])
