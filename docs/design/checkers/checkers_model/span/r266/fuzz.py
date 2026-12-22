import sys,random,time
from my import *
import my
fam,seed,secs=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); rnd=random.Random(seed); MUT=sys.argv[4] if len(sys.argv)>4 else ''
if MUT: exec(open('mut.py').read())
SIG={'ascii':'ab','utf':'ab\n\u00e9','anch':'ab\n','deep':'ab','host':'ab\n'}[fam]; my.SIGMA=SIG
def cls(): return C(rnd.sample(SIG,rnd.choice([1,1,1,2,min(3,len(SIG))])))
CNT=[(0,None),(1,None),(0,1),(2,None),(2,3),(0,2),(2,2),(1,2),(3,None)]
def rx(d,anch):
    r=rnd.random()
    if HC and rnd.random()<.2: return side()
    if d==0 or r<.25:
        if anch and rnd.random()<.35: return A(rnd.choice(SCOPED))
        return cls() if rnd.random()<.85 else EPS
    if r<.5: return ('cat',tuple(rx(d-1,anch) for _ in range(rnd.choice([2,2,3]))))
    if r<.7: return ('alt',tuple(rx(d-1,anch) for _ in range(2)))
    if r<.95 or d<2: return ('rep',rx(d-1,anch))+rnd.choice(CNT)+(rnd.random()<.6,)
    return amp(d-1,anch)
HC=False; OP=False
def amp(d,anch):
    global HC
    global OP
    HC=fam=='host' and not OP; h=rx(d,anch); HC=False
    o=OP; OP=True
    ops=tuple((rnd.random()<.5,rx(rnd.choice([1,2,2,3]),anch) if rnd.random()<.8 else amp(1,anch)) for _ in range(rnd.choice([1,1,2,3])))
    OP=o
    return ('and',h,ops)
def side():
    r=rnd.random()
    if r<.35: return EPS
    if r<.6: return cls()
    if r<.8: return A(rnd.choice('^$AZzbB'))
    if r<.9: return LA(rx(1,False),rnd.random()<.5)
    return LB(cls(),rnd.random()<.5)
def prog():
    anch=fam=='anch'
    if fam=='deep': return amp(3,rnd.random()<.3)
    x=amp(2,anch)
    r=rnd.random()
    if r<.6: x=cat(side(),x,side())
    if rnd.random()<.6: x=('rep',x)+rnd.choice(CNT)+(rnd.random()<.6,)
    if rnd.random()<.4: x=cat(side(),x,side())
    if rnd.random()<.3: x=alt(x,cls())
    return x
import signal
class TO(Exception): pass
def al(*_): raise TO()
signal.signal(signal.SIGALRM,al)
t0=time.time(); np=nc=mix=to=0; bad={}; maxs=0; second=0; mx=0
while time.time()-t0<secs:
    P=prog(); FC.clear(); M.cache.clear(); PC.cache.clear()
    try: q=resolve(P)
    except Mixed: mix+=1; continue
    np+=1
    for _ in range(10):
        s=''.join(rnd.choice(SIG) for _ in range(rnd.choice([0,1,2,3,4,5,6])))
        signal.setitimer(signal.ITIMER_REAL,3.0)
        try:
            d=allmodes(D,P,s); m=allmodes(Mach,q,s); p=allmodes(P2,q,s)
        except TO: to+=1; break
        except AssertionError as e: bad.setdefault('assert',[]).append((P,s)); break
        finally: signal.setitimer(signal.ITIMER_REAL,0)
        nc+=2+3*(len(s)+1)
        if d[1][0]: mx=max(mx,d[1][0][1]-d[1][0][0])
        if m!=d: bad.setdefault('mach',[]).append((P,s,[i for i in range(5) if d[i]!=m[i]]))
        if p!=d: p=allmodes(P2,q,s) # retry once: the timer can fire inside a callback
        if p!=d: bad.setdefault('p2',[]).append((P,s,[i for i in range(5) if d[i]!=p[i]]))
print(fam,seed,'programs',np,'mixed',mix,'answers',nc,'timeouts',to,'longest match',mx,{k:len(v) for k,v in bad.items()})
for k,v in bad.items():
    v.sort(key=lambda x:len(pp(x[0])))
    for x in v[:6]: print('  ',k,pp(x[0]),repr(x[1]),x[2:]); r=resolve(x[0]); 
