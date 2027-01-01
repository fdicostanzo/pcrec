"""My own definition of `&`: a small backtracking matcher over code points/bytes, spec 7.13 semantics, sharing nothing with mixed_set/libpcre2.
Node = function(ctx, i, caps, k) -> result or None; k(i,caps)."""
import sys,re
sys.setrecursionlimit(100000)
class P:
    def __init__(s,p,ci=False,utf=False,ucp=False,andops=True):
        s.p=p;s.i=0;s.ci=ci;s.utf=utf;s.ucp=ucp;s.andops=andops;s.n=0;s.dot=False;s.m=False
        if p.startswith('(*UCP)'): s.i=6; s.ucp=True
        s.root=None
        s.root=s.alt()
        assert s.i==len(p),(p,s.i)
    def pk(s,t): return s.p.startswith(t,s.i)
    def alt(s):
        bs=[s.chain()]
        while s.pk('|'): s.i+=1; bs.append(s.chain())
        return ('alt',bs) if len(bs)>1 else bs[0]
    def chain(s):
        ops=[]
        while True:
            neg=False
            if s.andops and s.pk('~'): neg=True;s.i+=1
            ops.append((neg,s.seq()))
            if s.andops and s.pk('&'): s.i+=1; continue
            break
        if len(ops)==1: assert not ops[0][0]; return ops[0][1]
        k=next(i for i,o in enumerate(ops) if not o[0])
        return ('and',ops[k][1],ops[:k]+ops[k+1:])
    def seq(s):
        out=[]
        while s.i<len(s.p) and s.p[s.i] not in '|)' and not (s.andops and s.p[s.i]=='&'):
            a=s.atom(); a=s.quant(a); out.append(a)
        return ('seq',out)
    def quant(s,a):
        m=re.compile(r'\{(\d+)(,?)(\d*)\}').match(s.p,s.i)
        if m: lo=int(m[1]); hi=lo if not m[2] else (int(m[3]) if m[3] else None); s.i=m.end()
        elif s.i<len(s.p) and s.p[s.i] in '*+?': lo,hi={'*':(0,None),'+':(1,None),'?':(0,1)}[s.p[s.i]]; s.i+=1
        else: return a
        mode='g'
        if s.pk('?'): mode='l'; s.i+=1
        elif s.pk('+'): mode='p'; s.i+=1
        r=('rep',a,lo,hi,mode!='l')
        return ('atom',r) if mode=='p' else r
    def cls_esc(s,c):
        ucp=s.ucp
        def d(x): return (x.isdecimal() if ucp else x in '0123456789')
        def w(x): return (x.isalnum() or x=='_' if ucp else x.isascii() and (x.isalnum() or x=='_'))
        def sp(x): return x in ' \t\n\r\f\v' or (ucp and x in '\x85\xa0')
        f={'d':d,'w':w,'s':sp}[c.lower()]
        return (lambda x:not f(x)) if c.isupper() else f
    def atom(s):
        p=s.p;c=p[s.i]
        if c=='(':
            for t,kind in (('(?=','la'),('(?!','nla'),('(?<=','lb'),('(?<!','nlb'),('(?>','atom')):
                if s.pk(t):
                    s.i+=len(t); b=s.alt(); assert s.pk(')'); s.i+=1; return (kind,b)
            if s.pk('(?R)'): s.i+=4; return ('rec',)
            m=re.compile(r'\(\?([a-z]*):').match(p,s.i)
            if m:
                sv=(s.ci,s.dot,s.m)
                s.ci|='i' in m[1]; s.dot|='s' in m[1]; s.m|='m' in m[1]
                s.i=m.end(); b=s.alt(); s.i+=1; s.ci,s.dot,s.m=sv; return b
            assert p[s.i+1]!='?',p
            s.i+=1; s.n+=1; n=s.n; b=s.alt(); s.i+=1; return ('cap',n,b)
        s.i+=1
        if c=='[':
            neg=s.pk('^'); s.i+=neg; its=[]; first=True
            while first or p[s.i]!=']':
                first=False
                x=p[s.i]; s.i+=1
                if x=='\\':
                    x=p[s.i]; s.i+=1
                    if x in 'dwsDWS': its.append(s.cls_esc(x)); continue
                    x={'n':'\n','t':'\t'}.get(x,x)
                if p[s.i]=='-' and p[s.i+1]!=']':
                    y=p[s.i+1]; s.i+=2; its.append(lambda q,x=x,y=y:x<=q<=y)
                else: its.append(lambda q,x=x:q==x)
            s.i+=1; ci=s.ci
            f=lambda q:any(g(z) for g in its for z in ({q,q.lower(),q.upper()} if ci else (q,)) if len(z)==1)
            return ('ch',(lambda q:not f(q)) if neg else f)
        if c=='.': d=s.dot; return ('ch',(lambda q:True) if d else (lambda q:q!='\n'))
        if c=='^': return ('bol',s.m)
        if c=='$': return ('eol',s.m)
        if c=='\\':
            c=p[s.i]; s.i+=1
            if c in 'dwsDWS': return ('ch',s.cls_esc(c))
            if c=='b': return ('wb',s.cls_esc('w'))
            if c=='G': return ('G',)
            if c=='z': return ('z',)
            if c=='1': return ('br',1)
            assert not c.isalnum() or c in 'nt',c
            c={'n':'\n','t':'\t'}.get(c,c)
        if s.ci: S={c.lower(),c.upper()}; return ('ch',lambda q:q in S)
        return ('ch',lambda q,c=c:q==c)
def m(P_,nd,t,i,caps,k,G):
    K=nd[0]; R=lambda n,i,c,k:m(P_,n,t,i,c,k,G)
    if K=='ch': return k(i+1,caps) if i<len(t) and nd[1](t[i]) else None
    if K=='seq':
        def go(j,i,c): return k(i,c) if j==len(nd[1]) else R(nd[1][j],i,c,lambda i,c:go(j+1,i,c))
        return go(0,i,caps)
    if K=='alt':
        for b in nd[1]:
            r=R(b,i,caps,k)
            if r: return r
        return None
    if K=='cap': return R(nd[2],i,caps,lambda e,c:k(e,{**c,nd[1]:(i,e)}))
    if K=='rep':
        _,a,lo,hi,gr=nd
        def go(n,i,c):
            more=lambda:R(a,i,c,lambda e,c2:None if e==i and n>=lo else go(n+1,e,c2)) if hi is None or n<hi else None
            if n<lo: return more()
            return (more() or k(i,c)) if gr else (k(i,c) or more())
        return go(0,i,caps)
    if K=='atom':
        r=R(nd[1],i,caps,lambda e,c:(e,c)); return k(*r) if r else None
    if K=='la': r=R(nd[1],i,caps,lambda e,c:(e,c)); return k(i,r[1]) if r else None
    if K=='nla': return None if R(nd[1],i,caps,lambda e,c:(e,c)) else k(i,caps)
    if K in('lb','nlb'):
        ok=any(R(nd[1],j,caps,lambda e,c:(e,c) if e==i else None) for j in range(i,-1,-1))
        return k(i,caps) if ok==(K=='lb') else None
    if K=='bol': return k(i,caps) if i==0 or (nd[1] and t[i-1]=='\n' and i<len(t)) else None
    if K=='eol': return k(i,caps) if i==len(t) or (i==len(t)-1 and t[i]=='\n') or (nd[1] and t[i]=='\n') else None
    if K=='z': return k(i,caps) if i==len(t) else None
    if K=='G': return k(i,caps) if i==G else None
    if K=='wb':
        a=i>0 and nd[1](t[i-1]); b=i<len(t) and nd[1](t[i]); return k(i,caps) if a!=b else None
    if K=='br':
        if nd[1] not in caps: return None
        a,b=caps[nd[1]]; return k(i+b-a,caps) if t[i:i+b-a]==t[a:b] else None
    if K=='rec': r=R(P_.root,i,{},lambda e,c:(e,c)); return k(r[0],caps) if r else None   # PCRE2 10.30+: not atomic; see note
    if K=='and':
        # stretch semantic: candidate ends e of the left operand in preference order, each tested ON ITS OWN STRETCH
        seen=[]
        for e,c in ends(P_,nd[1],t,i,caps):
            u=t[i:e]
            if all((m(P_,f,u,0,{},lambda z,c:(z,c) if z==len(u) else None,0) is not None)!=neg for neg,f in nd[2]):
                r=k(e,c)
                if r: return r
        return None
    raise SystemExit(K)
def ends(P_,left,t,i,caps):
    """every (end,caps) in preference order. `^` `$` in the left operand hold at the stretch's own ends: per end, match on t[i:e]."""
    out=[]
    hasanch=has(left)
    if not hasanch:
        m(P_,left,t,i,caps,lambda e,c:out.append((e,c)),0); return out
    # an anchored left operand: order = preference with the anchors free, then filtered on the stretch
    free=strip(left)
    m(P_,free,t,i,caps,lambda e,c:out.append((e,c)),0)
    return [(e,c) for e,c in out if m(P_,left,t[i:e],0,{},lambda z,q:(z,q) if z==e-i else None,0)]
def has(n): return n[0] in('bol','eol','z') or any(has(x) for x in kids(n))
def kids(n): return n[1] if n[0] in('seq','alt') else [n[2]] if n[0]=='cap' else [n[1]] if n[0] in('rep','atom') else []
def strip(n):
    if n[0] in('bol','eol','z'): return('seq',[])
    if n[0] in('seq','alt'): return(n[0],[strip(x) for x in n[1]])
    if n[0]=='cap': return('cap',n[1],strip(n[2]))
    if n[0]=='rep': return('rep',strip(n[1]),*n[2:])
    if n[0]=='atom': return('atom',strip(n[1]))
    return n
def search(pat,t,at=0,**o):
    p=pat if isinstance(pat,P) else P(pat,**o)
    for i in range(at,len(t)+1):
        r=m(p,p.root,t,i,{},lambda e,c:(e,c),at)
        if r: return [(i,r[0])]+[r[1].get(g) for g in range(1,p.n+1)]
def count(p,t):
    n=at=0
    while at<=len(t):
        r=search(p,t,at)
        if not r: break
        n+=1; s,e=r[0]; at=e if e>s else e+1
    return n
