"""findwhy: findwhy_rule.md carried out.  python3 ana.py MAN RESULT [ROUNDS]     --selftest: made-up figures with known verdicts"""
import collections,hashlib,math,random,statistics as st,sys
NAT=('prose','log','csrc','csv');REG=('none','late','dense','near','natural')
gm=lambda x:math.exp(sum(map(math.log,x))/len(x)) if x else float('nan')
def load(man,res):
    M={l.split('\t')[0]:l.rstrip('\n').split('\t') for l in open(man)};V=collections.defaultdict(list);H=collections.defaultdict(set);red=[]
    for l in open(res):
        f=l.rstrip('\n').split('\t');V[f[1],f[3],f[2]].append(float(f[9]));H[f[1],f[3]].add((f[5],f[6]))
        if f[8]!='0':red.append('flag %s %s %s %s'%(f[8],f[1],f[2],f[3]))
    red+=['answers differ %s %s'%k for k,h in H.items() if len(h)>1]
    return M,V,red
def judge(M,V,red,rounds):
    out=[];p=out.append;ids=sorted({k[0] for k in V});walk=[i for i in ids if M[i][1]=='walk'];rest=[i for i in ids if M[i][1]!='walk']
    short=[k for k,v in V.items() if len(v)!=rounds]
    if red or short:p('RED: no verdict: %d red, %d cells short: %s'%(len(red),len(short),(red+[str(s) for s in short])[:5]));return out
    c={k:st.median(v) for k,v in V.items()};has=lambda i,t:(i,t,'K') in c
    def rat(i,g,a,b):                       # one figure a pattern and regime; the natural texts' geometric mean
        x=[c[i,t,a]/c[i,t,b] for t in (NAT if g=='natural' else (g,)) if has(i,t)];return gm(x) if x else None
    def col(I,g,a,b):return [r for r in (rat(i,g,a,b) for i in I) if r]
    band={}
    for g in REG:
        x=sorted(abs(math.log(c[i,t,'K2']/c[i,t,'K'])) for i in ids for t in(NAT if g=='natural' else(g,)) if has(i,t))
        band[g]=max(.03,math.exp(x[min(len(x)-1,int(.95*len(x)))])-1) if x else 9
        p('null %s cells %d band %.1f%%%s'%(g,len(x),100*band[g],'' if band[g]<=.10 else ' NO VERDICT in this regime'))
    ok=[g for g in REG if band[g]<=.10]
    if not ok:p('NO VERDICT in any regime: the run was too noisy');return out
    # V1 the cause
    los=[i for i in walk if 'none' in ok and has(i,'none') and rat(i,'none','K','D')>1.10];fx=[i for i in los if rat(i,'none','M','D')<=1+band['none']]
    p('VERDICT 1 cause: '+('no verdict' if len(los)<10 else 'the two text changes account for it' if len(fx)>=.8*len(los) else 'NOT accounted for')+' (%d of %d losing walk patterns come level)'%(len(fx),len(los)))
    for a in 'TS':p('   alone, %s brings level %d of %d'%({'T':'the table','S':'the own cursor'}[a],sum(rat(i,'none',a,'D')<=1+band['none'] for i in los),len(los)))
    # V2 the mend
    half=lambda i:int(hashlib.sha256(M[i][8].encode()).hexdigest(),16)%2;ch=[i for i in walk if not half(i)];ju=[i for i in walk if half(i)]
    cand=[('own cursor, never a table',99)]+[('own cursor, a table over %d compares'%t,t) for t in(6,4,3,2,1)]+[('own cursor, always a table',0)]
    arm=lambda i,t:'S' if int(M[i][2])<=t else 'M'
    def score(I,t):return gm([gm(x) for x in ([rat(i,g,arm(i,t),'K') for i in I if rat(i,g,arm(i,t),'K')] for g in ok) if x])
    sc=[(score(ch,t),n,t) for n,t in cand];best=min(s for s,_,_ in sc);pick=next(x for x in sc if x[0]<=best*1.01)
    for s,n,t in sc:p('   choosing half %-40s %.3f'%(n,s))
    s,n,t=pick;A={g:gm([rat(i,g,arm(i,t),'K') for i in ju if rat(i,g,arm(i,t),'K')]) for g in ok};a=all(v<=1.01 for v in A.values() if v==v)
    bad=[(c[i,x,arm(i,t)]/c[i,x,'K'],M[i][8][:30],x) for i in ju for x in NAT if has(i,x) and c[i,x,arm(i,t)]/c[i,x,'K']>1.10];nn=sum(has(i,x) for i in ju for x in NAT);b=len(bad)<=.02*nn
    lj=[i for i in ju if i in los];r=[i for i in lj if rat(i,'none',arm(i,t),'D')<=1.05+band['none']];cc=bool(lj) and len(r)>=.8*len(lj)
    p('VERDICT 2 mend: %s: %s (a %s, b %s, c %s)'%(n,'HOLDS'+(' with named losses' if bad else '') if a and b and cc else 'does not hold',a,b,cc))
    p('   judging half, against today: '+' '.join('%s %.3f'%x for x in A.items())+'; natural cells over 1.10: %d of %d; repaired %d of %d'%(len(bad),nn,len(r),len(lj)))
    for x in sorted(bad)[::-1][:8]:p('   named loss %.2f %s on %s'%x)
    # V3 which search
    if 'natural' in ok:
        l=[(rat(i,'natural',arm(i,t),'D'),M[i][8][:30]) for i in walk];l=[x for x in l if x[0]>1.10]
        p('VERDICT 3 after the mend: '+('the window search keeps these patterns, no price between the two searches is needed' if len(l)<=.05*len(walk) else 'a choice between the two searches is still needed')+' (%d of %d walk patterns over 1.10 on natural text)'%(len(l),len(walk)))
        for x in sorted(l)[::-1][:8]:p('   still slower %.2f %s'%x)
    if 'near' in ok:
        l=sorted(((rat(i,'near',arm(i,t),'D'),M[i][8][:30],M[i][3]) for i in walk if has(i,'near')),reverse=True);p('   near misses after the mend: over 1.10 %d of %d; worst %s'%(sum(x[0]>1.1 for x in l),len(l),['%.1f %s width %s'%x for x in l[:4]]))
    for s in('memchr','pair','horspool','other'):
        I=[i for i in rest if M[i][1]==s]
        for g in ok:
            x=col(I,g,'K','D')
            if x:p('   today, stop by %s, %s: median %.2f, slower than the walk in %d of %d, worst %.2f'%(s,g,st.median(x),sum(v>1.10 for v in x),len(x),max(x)))
    for a,bb in(('K','D'),('M','D'),('T','K'),('S','K'),('M','K')):p('   walk %s/%s '%(a,bb)+' '.join('%s %.2f (%d over 1.10, %d under .91, of %d)'%(g,gm(x),sum(v>1.1 for v in x),sum(v<.91 for v in x),len(x)) for g in ok if (x:=col(walk,g,a,bb))))
    return out
def fake(kind):
    r=random.Random(5);M={};V={}
    for n in range(120):
        i=str(n);w=n<100;k=r.choice((1,2,3,4,7));M[i]=[i,'walk' if w else 'memchr',str(k),'2','0','3','','',f'p{n}']
        for t in('none','late','dense','near')+NAT:
            D=1.0;K={'none':2.,'late':2.}.get(t,1.);T=S=K;Mm=1.0
            if kind=='needs2' and k<=2:Mm,S=1.3,1.0       # a table hurts where the test is short
            if kind=='nocause':Mm=K
            if kind=='choice' and t in NAT:D=.7
            b=dict(K=K,K2=K,D=D,T=T,S=S,M=Mm)
            for a,v in b.items():
                if not w and a in'TSM':continue
                V[i,t,a]=[v*r.gauss(1,.25 if kind=='noisy' else .004) for _ in range(7)]
    red=['answers differ x'] if kind=='red' else []
    return M,V,red
if __name__=='__main__':
    if '--selftest' in sys.argv:
        want={'plain':('account for it','always a table: HOLDS','is needed'),'needs2':('','over 2 compares: HOLDS',''),'nocause':('NOT accounted','does not hold',''),'choice':('','','still needed'),'noisy':('NO VERDICT','',''),'red':('RED','','')};n=0
        for k,w in want.items():
            o='\n'.join(judge(*fake(k),7));g=all(x in o for x in w);n+=g;print(k,'ok' if g else 'WRONG\n'+o)
        print(n,'of',len(want));sys.exit(n<len(want))
    print('\n'.join(judge(*load(sys.argv[1],sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 7)))
