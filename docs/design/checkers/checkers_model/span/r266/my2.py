"""Independent implementation from span_row.md's text (written before opening spanmodel.py)."""
import ctypes, ctypes.util, random, re
from functools import lru_cache
WORD=lambda ch: ch.isascii() and (ch.isalnum() or ch=='_')
SIGMA='ab\n\u00e9'
def cat(*x): return ('cat',x)
def alt(*x): return ('alt',x)
def R(x,lo,hi=None,g=True): return ('rep',x,lo,hi,g)
def C(s): return ('c',frozenset(s))
def AND(h,*ops): return ('and',h,ops)
def IN(b): return (True,b)
def OUT(b): return (False,b)
def A(n): return ('as',n)
def LA(b,pos=True): return ('la',pos,False,b)
def LB(b,pos=True): return ('la',pos,True,b)
EPS=('e',)
NEVER=('c',frozenset())
SCOPED='^A$Zz'
# ---------- printing to PCRE
def esc(c): return {'\n':r'\n'}.get(c,c)
def pp(n,amp=True):
    t=n[0]
    if t=='c':
        s=sorted(n[1])
        if not s: return '(?!)'
        return esc(s[0]) if len(s)==1 else '['+''.join(map(esc,s))+']'
    if t=='e': return '(?:)'
    if t=='cat': return ''.join('(?:%s)'%pp(x) if x[0]=='alt' else pp(x) for x in n[1])
    if t=='alt': return '(?:'+'|'.join(pp(x) for x in n[1])+')'
    if t=='rep':
        q={(0,None):'*',(1,None):'+',(0,1):'?'}.get((n[2],n[3]),'{%d,%s}'%(n[2],'' if n[3] is None else n[3]))
        return '(?:%s)%s%s'%(pp(n[1]),q,'' if n[4] else '?')
    if t=='as': return {'^':'^','$':'$'}.get(n[1],'\\'+n[1])
    if t=='la': return '(?%s%s%s)'%('<' if n[2] else '','=' if n[1] else '!',pp(n[3]))
    if t=='and': return '${'+pp(n[1])+''.join(' & '+('' if p else '~')+'/'+pp(b)+'/' for p,b in n[2])+'}'
# ---------- definition: backtracking, `$` in a host is a pin checked at the host's end
def holds(name,s,p,start=0):
    n=len(s)
    if name in '^A': return p==0
    if name=='z': return p==n
    if name in '$Z': return p==n or (p==n-1 and s[p]=='\n')
    w=(p>0 and WORD(s[p-1]))!=(p<n and WORD(s[p]))
    if name=='G': return p==start
    return w if name=='b' else not w
# scope: None outside any &, else (i, j|None): j None = host, end not known yet
def ends(n,s,p,sc,pin):
    t=n[0]
    if t=='e': yield p,pin
    elif t=='c':
        if p<len(s) and s[p] in n[1] and (sc is None or sc[1] is None or p<sc[1]): yield p+1,pin
    elif t=='cat': yield from seq(n[1],0,s,p,sc,pin)
    elif t=='alt':
        for x in n[1]: yield from ends(x,s,p,sc,pin)
    elif t=='rep': yield from rep(n,0,s,p,sc,pin)
    elif t=='as':
        if sc is None or n[1] not in SCOPED:
            if holds(n[1],s,p): yield p,pin
        elif n[1] in '^A':
            if p==sc[0]: yield p,pin
        elif sc[1] is not None:
            if p==sc[1]: yield p,pin
        else:
            if pin is None or pin==p: yield p,p
    elif t=='la':
        if n[2]: ok=any(e==p for q in range(p+1) for e,_ in ends(n[3],s,q,None,None))
        else: ok=any(True for _ in ends(n[3],s,p,None,None))
        if ok==n[1]: yield p,pin
    elif t=='and':
        for e,pn in ends(n[1],s,p,(p,None),None):
            if pn is not None and pn!=e: continue
            if sc is not None and sc[1] is not None and e>sc[1]: continue
            if all(full(b,s[p:e])==pol for pol,b in n[2]): yield e,pin
def seq(xs,i,s,p,sc,pin):
    if i==len(xs): yield p,pin; return
    for e,pn in ends(xs[i],s,p,sc,pin): yield from seq(xs,i+1,s,e,sc,pn)
def rep(n,k,s,p,sc,pin):
    _,x,lo,hi,g=n
    if k<lo:
        for e,pn in ends(x,s,p,sc,pin): yield from rep(n,k+1,s,e,sc,pn)
        return
    def more():
        if hi is not None and k>=hi: return
        for e,pn in ends(x,s,p,sc,pin):
            if e==p and hi is None: yield e,pn   # only an UNBOUNDED loop; an empty iteration ends the loop
            else: yield from rep(n,k+1,s,e,sc,pn)
    if g:
        yield from more(); yield p,pin
    else:
        yield p,pin; yield from more()
FC={}
def full(b,t):
    k=(b,t)
    if k not in FC: FC[k]=any(e==len(t) for e,_ in ends(b,t,0,(0,len(t)),None))
    return FC[k]
class D:
    @staticmethod
    def whole(P,s): return any(e==len(s) for e,_ in ends(P,s,0,None,None))
    @staticmethod
    def here(P,s,p,ne=False):
        for e,_ in ends(P,s,p,None,None):
            if not(ne and e==p): return e
        return None
    @staticmethod
    def search(P,s,o):
        for p in range(o,len(s)+1):
            e=D.here(P,s,p)
            if e is not None: return p,e
        return None
def findall(E,P,s):
    out=[];p=0;ne=False
    while p<=len(s):
        if ne:
            e=E.here(P,s,p,True)
            if e is None: p+=1; ne=False; continue
            m=(p,e)
        else:
            m=E.search(P,s,p)
            if m is None: break
        out.append(m); p=m[1]; ne=m[0]==m[1]
    return out
# ---------- the anchor rule
class Mixed(Exception): pass
def wid(n):   # (can be empty, can be non-empty), host alone for an &
    t=n[0]
    if t=='c': return (False,bool(n[1]))
    if t in('e','as','la'): return (True,False)
    if t=='cat':
        E,N=True,False
        for x in n[1]:
            e,m=wid(x); E,N=(E and e),((N and (e or m)) or (E and m))
            if not(E or N): return (False,False)
        return E,N
    if t=='alt':
        w=[wid(x) for x in n[1]]; return any(a for a,_ in w),any(b for _,b in w)
    if t=='rep':
        e,m=wid(n[1])
        if n[2]==0: return True,m and n[3]!=0
        return e,m
    if t=='and': return wid(n[1])
def adv(f,n):
    e,m=wid(n); return (f[0] and e, (f[1] and (e or m)) or (f[0] and m))
def res(n,fl,fr):  # fl = (empty,nonempty) text possible on the left within the scope; fr likewise right
    t=n[0]
    if t=='as' and n[1] in SCOPED:
        f=fl if n[1] in '^A' else fr
        if f==(True,False): return EPS
        if not f[0]: return NEVER
        raise Mixed(pp(n))
    if t=='cat':
        xs=n[1]; L=[fl]
        for x in xs: L.append(adv(L[-1],x))
        Rr=[fr]
        for x in reversed(xs): Rr.append(adv(Rr[-1],x))
        Rr=Rr[::-1]
        return ('cat',tuple(res(x,L[i],Rr[i+1]) for i,x in enumerate(xs)))
    if t=='alt': return ('alt',tuple(res(x,fl,fr) for x in n[1]))
    if t=='rep':
        if n[3]==0: return EPS
        if n[3]!=1:
            o=adv(fl,n[1]); 
            for _ in range(3): fl=(fl[0] or o[0],fl[1] or o[1]); o=adv(fl,n[1])
            o=adv(fr,n[1])
            for _ in range(3): fr=(fr[0] or o[0],fr[1] or o[1]); o=adv(fr,n[1])
        return ('rep',res(n[1],fl,fr))+n[2:]
    if t=='and': return resand(n)
    return n
Z=(True,False)
def resand(n): return ('and',res(n[1],Z,Z),tuple((p,res(b,Z,Z)) for p,b in n[2]))
def resolve(n):   # outside any &
    t=n[0]
    if t in('cat','alt'): return (t,tuple(resolve(x) for x in n[1]))
    if t=='rep': return ('rep',resolve(n[1]))+n[2:]
    if t=='and': return resand(n)
    if t=='la': return n[:3]+(resolve(n[3]),)
    return n
def rev(n):
    t=n[0]
    if t=='cat': return ('cat',tuple(rev(x) for x in reversed(n[1])))
    if t=='alt': return ('alt',tuple(rev(x) for x in n[1]))
    if t=='rep': return ('rep',rev(n[1]))+n[2:]
    if t=='and': return ('and',rev(n[1]),tuple((p,rev(b)) for p,b in n[2]))
    return n
# ---------- machine
class M:
    cache={}
    @staticmethod
    def of(P,rv=False,top=False):
        k=(P,rv,top)
        if k not in M.cache: M.cache[k]=M(P,rv,top)
        return M.cache[k]
    REV=False
    def __init__(s,P,rv=False,top=False):   # no resolver: anchors are members
        s.N=[]; s.chk=[]; s.rv=rv; s.sc=[]
        s.acc=s.add(('ACC',)); s.dead_={}
        if top: s.go=s.comp(('and',P,()),s.acc)     # an operand: its whole text is the scope
        else: s.go=s.comp(P,s.acc)
    def add(s,x): s.N.append(x); return len(s.N)-1
    def comp(s,n,nx):
        t=n[0]
        if t=='c': return s.add(('C',n[1],nx))
        if t=='e': return nx
        if t=='cat':
            for x in reversed(n[1]): nx=s.comp(x,nx)
            return nx
        if t=='alt': return s.add(('S',tuple(s.comp(x,nx) for x in n[1])))
        if t=='as' and n[1] in SCOPED and s.sc: return s.add(('HL' if (n[1] in '^A')!=s.rv else 'HR',s.sc[-1],nx))
        if t in('as','la'): return s.add(('A',n,nx))
        if t=='rep':
            _,x,lo,hi,g=n
            if hi is None:
                L=s.add(None); b=s.comp(x,s.add(('LE',L,nx)))
                s.N[L]=('L',b,nx,g); nx=L
            else:
                out=nx
                for _ in range(hi-lo):
                    L=s.add(None); b=s.comp(x,s.add(('LE1',L,nx,out)))
                    s.N[L]=('L',b,out,g); nx=L
            for _ in range(lo): nx=s.comp(x,nx)
            return nx
        if t=='and':
            ks=[]
            for pol,b in n[2]:
                key=(n,len(ks))      # all copies of one & node share the entry
                if key not in s.chk: s.chk.append(key)
                ks.append((s.chk.index(key),pol,b))
            for k,pol,b in ks: nx=s.add(('T',k,pol,b,nx))
            nx=s.add(('T0',n,nx)); s.sc.append(n); nx=s.comp(n[1],nx); s.sc.pop(); nx=s.add(('ST0',n,nx))
            for k,pol,b in ks: nx=s.add(('ST',k,pol,b,nx))
            return nx
    # closure in priority order.  mem: frozenset of (k, checker state)
    def clo(s,seeds,ctx):
        out=[];seen=set()
        def go(i,mem,ent):
            if (i,mem,ent) in seen: return
            seen.add((i,mem,ent)); x=s.N[i]; t=x[0]
            if t in('C','ACC'):
                if t=='ACC': assert not mem
                if (i,mem) not in out: out.append((i,mem))
            elif t=='S':
                for j in x[1]: go(j,mem,ent)
            elif t=='A':
                if ctx(x[1]): go(x[2],mem,ent)
            elif t=='L':
                e2=ent|{i}
                if x[3]: go(x[1],mem,e2); go(x[2],mem,ent)
                else: go(x[2],mem,ent); go(x[1],mem,e2)
            elif t=='LE': go(x[2] if x[1] in ent else x[1],mem,ent-{x[1]})
            elif t=='LE1': go(x[2],mem,ent-{x[1]})
            elif t=='ST0': go(x[2],mem|{(('E',x[1]),0)},ent)
            elif t=='T0': go(x[2],frozenset(m for m in mem if m[0] not in(('E',x[1]),('F',x[1]))),ent)
            elif t=='HL':
                if (('E',x[1]),0) in mem: go(x[2],mem,ent)
            elif t=='HR': go(x[2],mem|{(('F',x[1]),0)},ent)
            elif t=='ST':
                K=M.of(x[3],s.rv,True); q=K.start(); assert not any(k==x[1] for k,_ in mem)
                if K.dead(q):
                    if x[2]: return
                    go(x[4],mem,ent)
                else: go(x[4],mem|{(x[1],q)},ent)
            elif t=='T':
                m=[q for k,q in mem if k==x[1]]
                if not m: assert not x[2]; go(x[4],mem,ent); return
                if (M.of(x[3],s.rv,True).accepting(m[0]))==x[2]: go(x[4],mem-{(x[1],m[0])},ent)
        for i,mem in seeds: go(i,mem,frozenset())
        return out
    def step(s,th,ch):
        r=[]
        for i,mem in th:
            x=s.N[i]
            if x[0]!='C' or ch not in x[1]: continue
            mm=set();ok=True
            for k,q in mem:
                if type(k) is tuple:
                    if k[0]=='F': ok=False;break
                    continue
                pol,b=s.info(k); K=M.of(b,s.rv,True); q2=K.next(q,ch)
                if K.dead(q2):
                    if pol: ok=False;break
                else: mm.add((k,q2))
            if ok: r.append((x[2],frozenset(mm)))
        return r
    def info(s,k): n,j=s.chk[k]; return n[2][j]
    # as a checker: language only, no priority, no context
    def start(s):
        if not hasattr(s,'q0'): s.q0=frozenset(s.clo([(s.go,frozenset())],lambda a:1/0)); s.nx={}
        return s.q0
    def next(s,q,ch):
        if (q,ch) not in s.nx: s.nx[q,ch]=frozenset(s.clo(s.step(q,ch),lambda a:1/0))
        return s.nx[q,ch]
    def accepting(s,q): return any(i==s.acc for i,_ in q)
    def dead(s,q):
        if q in s.dead_: return s.dead_[q]
        seen={q};w=[q];r=True
        while w:
            x=w.pop()
            if s.accepting(x): r=False;break
            for c in SIGMA:
                y=s.next(x,c)
                if y not in seen: seen.add(y);w.append(y)
        s.dead_[q]=r; return r
def ctxat(s,p): 
    def f(n):
        if n[0]=='as': return holds(n[1],s,p)
        if n[2]: return any(e==p for q in range(p+1) for e,_ in ends(n[3],s,q,None,None))==n[1]
        return any(True for _ in ends(n[3],s,p,None,None))==n[1]
    return f
class Mach:
    @staticmethod
    def run(m,s,p,whole=False,ne=False,search=False):
        th=[];best=None;q=p
        z=frozenset(); seeds=[(m.go,z)]
        while True:
            th=m.clo(seeds,ctxat(s,q))
            for i,t in enumerate(th):
                if t[0]==m.acc:
                    if whole and q!=len(s): continue
                    if ne and q==p: continue
                    best=q; th=th[:i]; break
            if q==len(s) : break
            seeds=m.step([t for t in th if t[0]!=m.acc],s[q]); q+=1
            if search and best is None: seeds=seeds+[(m.go,z)]
            if not seeds: break
        return best
    @staticmethod
    def back(m,s,e,lo):
        seeds=[(m.go,frozenset())];q=e;best=None
        while True:
            th=m.clo(seeds,ctxat(s,q))
            if any(t[0]==m.acc for t in th): best=q
            if q==lo: break
            seeds=m.step(th,s[q-1]); q-=1
            if not seeds: break
        return best
    @staticmethod
    def whole(P,s): return Mach.run(M.of(P),s,0,whole=True) is not None
    @staticmethod
    def here(P,s,p,ne=False): return Mach.run(M.of(P),s,p,ne=ne)
    @staticmethod
    def search(P,s,o):
        e=Mach.run(M.of(P),s,o,search=True)
        if e is None: return None
        return Mach.back(M.of(rev(P),True),s,e,o),e
# ---------- libpcre2
L=ctypes.CDLL('libpcre2-8.so.0'); vp=ctypes.c_void_p; sz=ctypes.c_size_t; u32=ctypes.c_uint32
class CB(ctypes.Structure):
    _fields_=[('version',u32),('num',u32),('ctop',u32),('clast',u32),('ov',ctypes.POINTER(sz)),('mark',vp),('subj',vp),('slen',sz),('sm',sz),('cur',sz),('pp',sz),('nil',sz),('coff',sz),('clen',sz),('cstr',vp),('flags',u32)]
for f,r,a in [('compile',vp,[ctypes.c_char_p,sz,u32,ctypes.POINTER(ctypes.c_int),ctypes.POINTER(sz),vp]),('match_data_create_from_pattern',vp,[vp,vp]),('match_context_create',vp,[vp]),('get_ovector_pointer',ctypes.POINTER(sz),[vp]),('match',ctypes.c_int,[vp,ctypes.c_char_p,sz,sz,u32,vp,vp]),('set_callout',ctypes.c_int,[vp,vp,vp]),('code_free',None,[vp]),('match_data_free',None,[vp])]:
    g=getattr(L,'pcre2_%s_8'%f); g.restype=r; g.argtypes=a
FT=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.POINTER(CB),vp)
ANCH=0x80000000; ENDA=0x20000000; UTF=0x80000; DEO=0x10; NAP=0x4000; NDA=0x8000; NSO=0x10000; NEAS=0x8
class PC:
    cache={}
    @staticmethod
    def of(P,raw=None):
        k=P if raw is None else raw
        if k not in PC.cache: PC.cache[k]=PC(P,raw)
        return PC.cache[k]
    def __init__(s,P,raw=None):
        s.ops=[]; s.g=0
        s.src=raw or s.pr(P); s.isop=False
        e=ctypes.c_int();o=sz();b=s.src.encode()
        s.code=L.pcre2_compile_8(b,len(b),UTF|NAP|NDA|NSO,e,o,None)
        if not s.code: raise Exception(('compile',e.value,s.src))
        s.md=L.pcre2_match_data_create_from_pattern_8(s.code,None); s.mc=L.pcre2_match_context_create_8(None)
        s.fn=FT(s.cb); L.pcre2_set_callout_8(s.mc,ctypes.cast(s.fn,vp),None); s.memo={}
    def pr(s,n):
        t=n[0]
        if t=='cat': return ''.join(s.pr(x) for x in n[1])
        if t=='alt': return '(?:'+'|'.join(s.pr(x) for x in n[1])+')'
        if t=='rep': return '(?:%s){%d,%s}%s'%(s.pr(n[1]),n[2],'' if n[3] is None else n[3],'' if n[4] else '?')
        if t=='la': return '(?%s%s%s)'%('<' if n[2] else '','=' if n[1] else '!',s.pr(n[3]))
        if t=='and':
            s.g+=1; k=s.g; s.ops.append(n[2]); assert k<250
            return '(?:()%s(?C%d))'%(s.pr(n[1]),k)   # group k is the host's start
        return pp(n)
    def cb(s,p,_):
        c=p.contents; a=c.ov[2*c.num]; b=c.cur
        t=ctypes.string_at(c.subj,c.slen)[a:b]
        return 0 if all(PC.of(o).full(t)==pol for pol,o in s.ops[c.num-1]) else 1
    def m(s,b,o,opt):
        r=L.pcre2_match_8(s.code,b,len(b),o,opt,s.md,s.mc)
        if r<-1: raise Exception((r,s.src))
        if r<0: return None
        v=L.pcre2_get_ovector_pointer_8(s.md); return v[0],v[1]
    def full(s,t):
        if t not in s.memo: s.memo[t]=s.m(t,0,ANCH|ENDA) is not None
        return s.memo[t]
class P2:
    @staticmethod
    def off(s,p): return len(s[:p].encode())
    @staticmethod
    def ch(s,b): return len(s.encode()[:b].decode())
    @staticmethod
    def whole(P,s): return PC.of(P).full(s.encode())
    @staticmethod
    def here(P,s,p,ne=False):
        r=PC.of(P).m(s.encode(),P2.off(s,p),ANCH|(NEAS if ne else 0)); return r and P2.ch(s,r[1])
    @staticmethod
    def search(P,s,o):
        r=PC.of(P).m(s.encode(),P2.off(s,o),0); return r and (P2.ch(s,r[0]),P2.ch(s,r[1]))
def allmodes(E,P,s):
    return (E.whole(P,s),tuple(E.search(P,s,o) for o in range(len(s)+1)),tuple(E.here(P,s,o) for o in range(len(s)+1)),tuple(E.here(P,s,o,True) for o in range(len(s)+1)),tuple(findall(E,P,s)))
