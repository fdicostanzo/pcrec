import random,sys,time
import my; from my import *
sys.argv=['x','ascii',sys.argv[1],'0']; exec(open('fuzz.py').read().split('import signal')[0])
def er(n):
    t=n[0]
    if t in('cat','alt'): return (t,tuple(er(x) for x in n[1]))
    if t=='rep': return ('rep',er(n[1]))+n[2:]
    if t=='and': return er(n[1])
    if t=='la': return n[:3]+(er(n[3]),)
    return n
INF=99
def rng(n):   # the text's width rule: host range cut by each & operand; ~ nothing; empty -> never (None)
    t=n[0]
    if t=='c': return (1,1) if n[1] else None
    if t in('e','as','la'): return (0,0)
    if t=='cat':
        w=[rng(x) for x in n[1]]
        return None if None in w else (sum(a for a,_ in w),min(INF,sum(b for _,b in w)))
    if t=='alt':
        w=[x for x in map(rng,n[1]) if x]; return (min(a for a,_ in w),max(b for _,b in w)) if w else None
    if t=='rep':
        w=rng(n[1])
        if w is None: return (0,0) if n[2]==0 else None
        return (w[0]*n[2],min(INF,w[1]*(INF if n[3] is None else n[3])))
    w=rng(n[1])
    for p,b in n[2]:
        if p and w:
            v=rng(b); w=v and (max(w[0],v[0]),min(w[1],v[1]))
            if w and w[0]>w[1]: w=None
    return w
def req(n,op):  # letters required in every match (set of letters); op: add & operands'
    t=n[0]
    if t=='c': return set(n[1]) if len(n[1])==1 else set() if n[1] else set(SIG)
    if t in('e','as','la'): return set()
    if t=='cat': return set().union(*[req(x,op) for x in n[1]])
    if t=='alt': return set.intersection(*[req(x,op) for x in n[1]])
    if t=='rep': return req(n[1],op) if n[2]>0 else set()
    r=req(n[1],op)
    for p,b in n[2]:
        if p and op: r|=req(b,op)
    return r
import signal
class TO(Exception): pass
def al(*_): raise TO()
signal.signal(signal.SIGALRM,al)
t0=time.time();np=nc=0;v={}
subs=[''.join(rnd.choice(SIG) for _ in range(k)) for k in range(7) for _ in range(5)]
while time.time()-t0<25:
  P=prog();FC.clear();H=er(P);w=rng(P);r=req(P,True);np+=1
  try:
    signal.setitimer(signal.ITIMER_REAL,1)
    for s in rnd.sample(subs,8):
        for i in range(len(s)+1):
            a={e for e,_ in ends(P,s,i,None,None)}; b={e for e,_ in ends(H,s,i,None,None)}; nc+=1
            if not a<=b: v.setdefault('superset',[]).append((pp(P),s,i))
            for e in a:
                if w is None or not w[0]<=e-i<=w[1]: v.setdefault('width',[]).append((pp(P),s,i,e,w))
                if not r<=set(s[i:e]): v.setdefault('req',[]).append((pp(P),s,i,e,r))
  except TO: pass
  finally: signal.setitimer(signal.ITIMER_REAL,0)
print(np,nc,{k:len(x) for k,x in v.items()}); [print(k,*sorted(x,key=lambda y:len(y[0]))[:3]) for k,x in v.items()]
