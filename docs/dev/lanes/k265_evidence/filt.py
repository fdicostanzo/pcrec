import re,glob,warnings,json
import re._parser as P, re._constants as C
warnings.simplefilter('ignore')
src=open('/var/tmp/pcrec-pcrec/scratch/k265/corp.py').read().split('def m(')[0]
exec(src)
def walk(t,under,caps,refs):
    """returns (nullable, holds cut)"""
    nul,cut=True,False
    for op,av in t:
        n,c=False,False
        if op in(C.MAX_REPEAT,C.MIN_REPEAT,C.POSSESSIVE_REPEAT):
            lo,hi,b=av; poss=op is C.POSSESSIVE_REPEAT
            n,c=walk(b,under or poss or lo!=hi,caps,refs); n=n or lo==0; c=c or poss
        elif op is C.SUBPATTERN:
            g,_,_,b=av; n,c=walk(b,under,caps,refs)
            if g: caps[g]=(n,under or c)
        elif op is C.ATOMIC_GROUP: n,_=walk(av,True,caps,refs); c=True
        elif op is C.BRANCH:
            r=[walk(b,under,caps,refs) for b in av[1]]; n=any(x[0] for x in r); c=any(x[1] for x in r)
        elif op in(C.ASSERT,C.ASSERT_NOT): walk(av[1],under,caps,refs); n=True
        elif op is C.GROUPREF: refs.add(av); n=True
        elif op in(C.AT,): n=True
        nul=nul and n; cut=cut or c
    return nul,cut
risk=[];bad=[]
for p in seen:
    try: t=P.parse(p)
    except Exception: bad.append(p); continue
    caps,refs={},set(); walk(t,False,caps,refs)
    if any(caps.get(g,(0,0))==(True,True) or (caps.get(g,(0,0))[0] and caps[g][1]) for g in refs): risk.append(p)
print(len(seen),'at risk',len(risk),'python cannot parse',len(bad))
json.dump([risk,bad,seen],open('/var/tmp/pcrec-pcrec/scratch/k265/risk.json','w'))
for p in risk: print(seen[p],p,sep='\t')
print('----'); 
for p in bad:
    if re.search(r'[*?]|\{0|\||\(\)',p): print(seen[p],p,sep='\t')
