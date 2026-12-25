"""charspan: a DFA over CHARACTER kinds, for study only (it never becomes product code).
A small regex parser, the ordered subset construction over kinds, and a C emitter whose THREE choices are switches:
  test = utf8 (tables indexed by the UTF-8 bytes) | cp (decode to a code point, then the VM's page table) | trial (the paused
         trial's: byte table, paged two-byte table, binary search over the segments)
  rep  = code (each state is a label) | row (a state is a row of a table)
  span = 1 (a state's self-loops are an inner loop) | 0
Written new, after reading main's proto.py; the construction differs: closures are taken per NEXT kind, so an accept or a pin is
an action of the STEP, and look-around by one character is a condition on (previous kind, next kind)."""
import sys,os
sys.setrecursionlimit(100000)
UC='/home/pcrec/projects/pcrec/third_party/ucd-16.0.0/'
gc={};low={};up={};first=None
for l in open(UC+'UnicodeData.txt'):
    f=l.rstrip('\n').split(';');c=int(f[0],16)
    if f[1].endswith('First>'):first=c;continue
    if f[1].endswith('Last>'):
        for x in range(first,c+1):gc[x]=f[2]
        continue
    gc[c]=f[2]
ALL=frozenset(c for c in range(0x110000) if not 0xD800<=c<0xE000)
_gc={}
for c,g in gc.items():
    if not 0xD800<=c<0xE000:_gc.setdefault(g,set()).add(c)
_gc['Cn']=set(ALL)-set(c for g in _gc for c in _gc[g])
_script={}
for l in open(UC+'Scripts.txt'):
    l=l.split('#')[0].strip()
    if l:
        a,b=[x.strip() for x in l.split(';')];r=a.split('..');_script.setdefault(b,set()).update(range(int(r[0],16),int(r[-1],16)+1))
_fold={}
for l in open(UC+'CaseFolding.txt'):
    l=l.split('#')[0].strip()
    if l:
        a,k,b=[x.strip() for x in l.split(';')][:3]
        if k in'CS':_fold[int(a,16)]=int(b,16)
_cls={}
for a,b in _fold.items():_cls.setdefault(b,{b}).add(a)
_eq={c:s for s in _cls.values() for c in s}
STAND=None
def prop(n,ci=False):
    if n=='Any':return ALL
    if n=='L&':r=_gc['Lu']|_gc['Ll']|_gc['Lt']
    elif n in('Lu','Ll','Lt') and ci:r=_gc['Lu']|_gc['Ll']|_gc['Lt']
    elif n in _gc:r=_gc[n]
    elif len(n)==1 and n in'LMNPSZC':r=set().union(*[_gc[g] for g in _gc if g[0]==n])
    elif n=='Xan':r=prop('L')|prop('N')
    elif n=='Xwd':r=prop('L')|prop('N')|_gc['Mn']|_gc['Pc']
    elif n in _script:r=_script[n]&ALL
    elif STAND is not None:                      # simulation of the tables only: a property this parser does not know is a set of its own
        STAND[n]=STAND.get(n,0)+1;h=0x3400+64*(sum(map(ord,n))%90);r=[*range(h,h+40),*range(0x100+n.__len__(),0x140+n.__len__())]
    else:raise ValueError('property '+n)
    return frozenset(r)
HS=frozenset([9,32,0xa0,0x1680,0x180e,*range(0x2000,0x200b),0x202f,0x205f,0x3000]);VS=frozenset([10,11,12,13,0x85,0x2028,0x2029])
def esc_set(ch,ucp):
    if ch in'dD':r=prop('Nd') if ucp else frozenset(range(48,58))
    elif ch in'wW':r=prop('Xwd') if ucp else frozenset([*range(48,58),*range(65,91),95,*range(97,123)])
    elif ch in'sS':r=(prop('Z')|HS|VS) if ucp else frozenset([9,10,11,12,13,32])
    elif ch in'hH':r=HS
    elif ch in'vV':r=VS
    else:return None
    return ALL-r if ch.isupper() else r
class No(Exception):pass          # a construct this study's parser does not take
class P:
    """nodes: ('c',set) ('cat',[..]) ('alt',[..]) ('rep',x,m,M,lazy) ('look',prevset|None,nextset|None,neg..) see cond()"""
    def __init__(s,p,ucp=False,ci=False,ml=False,ds=False):
        s.p=p;s.i=0;s.ucp=ucp;s.ci=ci;s.ml=ml;s.ds=ds;r=s.alt()
        if s.i<len(p):raise No('trailing '+p[s.i:])
        s.tree=r
    def pk(s,k=1):return s.p[s.i:s.i+k]
    def alt(s):
        sv=(s.ci,s.ml,s.ds);a=[s.cat()]
        while s.pk()=='|':s.i+=1;a.append(s.cat())
        s.ci,s.ml,s.ds=sv
        return a[0] if len(a)==1 else('alt',a)
    def cat(s):
        o=[]
        while s.i<len(s.p) and s.pk() not in'|)':
            x=s.atom()
            if x is None:continue
            o.append(s.quant(x))
        return o[0] if len(o)==1 else('cat',o)
    def quant(s,x):
        while 1:
            c=s.pk();m=None
            if c=='*':m,M=0,None;s.i+=1
            elif c=='+':m,M=1,None;s.i+=1
            elif c=='?':m,M=0,1;s.i+=1
            elif c=='{':
                j=s.p.find('}',s.i);b=s.p[s.i+1:j].split(',')
                if j<0 or not all(q.strip().isdigit() or(q.strip()=='' and len(b)==2) for q in b):return x
                m=int(b[0]or 0);M=m if len(b)==1 else(int(b[1]) if b[1].strip() else None);s.i=j+1
            else:return x
            lz=False
            if s.pk()=='?':lz=True;s.i+=1
            elif s.pk()=='+':raise No('possessive')
            x=('rep',x,m,M,lz)
    def fold(s,S):
        if not s.ci:return frozenset(S)
        o=set(S)
        for c in S:
            if c in _eq:o|=_eq[c]
        return frozenset(o)
    def esc(s,incls=False):
        s.i+=1;c=s.pk();s.i+=1
        if c in'pP':
            neg=c=='P'
            if s.pk()=='{':j=s.p.index('}',s.i);n=s.p[s.i+1:j];s.i=j+1
            else:n=s.pk();s.i+=1
            if n[0]=='^':neg=not neg;n=n[1:]
            try:r=prop(n,s.ci)
            except ValueError as e:raise No(str(e))
            return ALL-r if neg else r
        r=esc_set(c,s.ucp) if c in'dDwWsShHvV' else None
        if r is not None:return r
        if c=='x':
            if s.pk()=='{':j=s.p.index('}',s.i);v=int(s.p[s.i+1:j],16);s.i=j+1
            else:v=int(s.pk(2)or'0',16);s.i+=2
            return v
        if c in'ntrfe0a':return{'n':10,'t':9,'r':13,'f':12,'e':27,'0':0,'a':7}[c]
        if c=='N' and not incls:return ALL-{10}
        if c.isalnum():raise No('escape '+c)
        return ord(c)
    def cls(s):
        s.i+=1;neg=s.pk()=='^';s.i+=neg;S=set();f1=True
        def one():
            if s.pk()=='\\':
                if s.pk(2)=='\\b':s.i+=2;return 8
                return s.esc(True)
            c=ord(s.pk());s.i+=1;return c
        while f1 or s.pk()!=']':
            f1=False
            if s.i>=len(s.p):raise No('class')
            if s.pk(2)=='[:':
                j=s.p.index(':]',s.i);n=s.p[s.i+2:j];s.i=j+2;ng=n[0]=='^';n=n.lstrip('^')
                T={'digit':esc_set('d',s.ucp),'word':esc_set('w',s.ucp),'space':esc_set('s',s.ucp),'alpha':prop('L') if s.ucp else frozenset([*range(65,91),*range(97,123)]),
                   'alnum':prop('Xan') if s.ucp else frozenset([*range(48,58),*range(65,91),*range(97,123)]),'upper':prop('Lu',s.ci) if s.ucp else frozenset(range(65,91)),'lower':prop('Ll',s.ci) if s.ucp else frozenset(range(97,123))}.get(n)
                if T is None:raise No('posix '+n)
                S|=ALL-T if ng else T;continue
            a=one()
            if isinstance(a,int):
                if s.pk()=='-' and s.pk(2)!='-]':
                    k=s.i;s.i+=1;b=one()
                    if isinstance(b,int):S|=set(range(a,b+1))
                    else:S|={a,45}|b
                else:S.add(a)
            else:S|=a
        s.i+=1;S=s.fold(S)&ALL
        return('c',ALL-S if neg else S)
    def atom(s):
        c=s.pk()
        if c=='(':
            if s.pk(3)=='(?:':s.i+=3
            elif s.pk(4) in('(?<=','(?<!'):
                ng=s.pk(4)[3]=='!';s.i+=4;x=s.alt()
                if x[0]!='c' or s.pk()!=')':raise No('a lookbehind of more than one character')
                s.i+=1;return('k',x[1],ng,'prev')
            elif s.pk(3) in('(?=','(?!'):
                ng=s.pk(3)[2]=='!';s.i+=3;x=s.alt()
                if x[0]!='c' or s.pk()!=')':raise No('a lookahead of more than one character')
                s.i+=1;return('k',x[1],ng,'next')
            elif s.pk(2)=='(?':
                j=s.i+2;on=True
                while s.p[j] in'ims-':
                    if s.p[j]=='-':on=False
                    else:setattr(s,{'i':'ci','m':'ml','s':'ds'}[s.p[j]],on)
                    j+=1
                if s.p[j]==')':s.i=j+1;return None
                if s.p[j]!=':' :raise No('group '+s.pk(4))
                s.i=j+1
            else:s.i+=1           # a capture: grouped, not reported
            x=s.alt()
            if s.pk()!=')':raise No('group')
            s.i+=1;return x
        if c=='[':return s.cls()
        if c=='.':s.i+=1;return('c',ALL if s.ds else ALL-{10})
        if c=='$':s.i+=1;return('k',None,False,'eolm' if s.ml else'eol')
        if c=='^':
            if s.ml:s.i+=1;return('k',None,False,'bolm')
            s.i+=1;return('k',None,False,'bot')
        if c=='\\':
            if s.pk(2)=='\\b':s.i+=2;return('k',esc_set('w',s.ucp),False,'wb')
            if s.pk(2)=='\\B':s.i+=2;return('k',esc_set('w',s.ucp),True,'wb')
            if s.pk(2)=='\\z':s.i+=2;return('k',None,False,'end')
            if s.pk(2)=='\\Z':s.i+=2;return('k',None,False,'eol')
            if s.pk(2)=='\\A':s.i+=2;return('k',None,False,'bot')
            if s.pk(2) in('\\Q','\\K','\\G','\\R','\\X','\\C'):raise No('escape '+s.pk(2))
            r=s.esc()
            return('c',s.fold({r}) if isinstance(r,int) else s.fold(r) if False else r)
        s.i+=1;return('c',s.fold({ord(c)}))
def walk(t,f):
    f(t)
    if t[0] in('cat','alt'):
        for x in t[1]:walk(x,f)
    elif t[0]=='rep':walk(t[1],f)
def flip(t):
    if t[0]=='cat':return('cat',[flip(x) for x in reversed(t[1])])
    if t[0]=='alt':return('alt',[flip(x) for x in t[1]])
    if t[0]=='rep':return('rep',flip(t[1]))+t[2:]
    return t
class Kinds:
    """the partition of the characters by every set the pattern reads, and four kinds that are no character"""
    def __init__(k,tree):
        sets=[]
        def f(t):
            if t[0] in'ck' and t[1] is not None and t[1] not in sets:sets.append(t[1])
            if t[0]=='k' and t[3] in('eol','eolm','bolm') and frozenset({10}) not in sets:sets.append(frozenset({10}))
        walk(tree,f);k.sets=sets;k.nl=any(True for _ in [0] if _has(tree,('eol',)))
        # the distinct non-ASCII parts, each one bit of the class test
        k.planes=[];k.pof=[]
        HI=frozenset(range(0x80,0x110000))&ALL
        for S in sets:
            h=S&HI;neg=0x2FFFF in S and len(h)>len(HI)//2
            b=frozenset(HI-h) if neg else h
            if not b:k.pof.append((None,neg));continue
            if b not in k.planes:k.planes.append(b)
            k.pof.append((k.planes.index(b),neg))
        vec={}
        def at(v):return vec.setdefault(v,len(vec))
        k.asc=[at(tuple(c in S for S in sets)) for c in range(128)]
        live=set()
        cp=[0]*0x110000
        for j,b in enumerate(k.planes):
            for x in b:cp[x]|=1<<j
        live=set(cp[x] for x in HI);k.cpbits=cp;k.M={}
        for m in sorted(live):k.M[m]=at(tuple((bool(m>>p&1) if p is not None else False)!=n for p,n in k.pof))
        n=len(vec);k.vec=list(vec)
        k.LAST=None
        if k.nl:k.LAST=n;k.vec.append(tuple(10 in S for S in sets));n+=1     # a newline that is the last character
        k.END=n;k.BADL=n+1;k.BADC=n+2;k.n=n+3;no=tuple(False for _ in sets);k.vec+=[no,no,no]
        k.charkinds=n
def _has(tree,w):
    r=[]
    walk(tree,lambda t:r.append(1) if t[0]=='k' and t[3] in w else None)
    return bool(r)
class N:
    __slots__=('eps','on','cond','id')
    def __init__(s,ns):s.eps=[];s.on=None;s.cond=None;s.id=len(ns);ns.append(s)
def build(t,nx,ns):
    if t[0]=='c':n=N(ns);n.on=(t[1],nx);return n
    if t[0]=='k':n=N(ns);n.cond=t;n.eps=[nx];return n
    if t[0]=='cat':
        for x in reversed(t[1]):nx=build(x,nx,ns)
        return nx
    if t[0]=='alt':n=N(ns);n.eps=[build(x,nx,ns) for x in t[1]];return n
    _,x,m,M,lz=t
    if M is None:
        lp=N(ns);b=build(x,lp,ns);lp.eps=[nx,b] if lz else[b,nx];r=lp;k=m
        if m>0:r=b;k=m-1
        for _ in range(k):r=build(x,r,ns)
        return r
    r=nx
    for _ in range(M-m):
        n=N(ns);b=build(x,r,ns);n.eps=[nx,b] if lz else[b,nx];r=n
    for _ in range(m):r=build(x,r,ns)
    return r
class TooMany(Exception):pass
PLANT=False                                    # plant.py only: lets a broken byte be a member
def machine(tree,K,rev=False,anch=False,cap=60000):
    """states and steps. A step on kind a: (next or -1, acc, accfresh, pin). forward: unanchored, leftmost-first.
    'one start' holds when no state ever carries two starts. rev: from a match's end, leftwards, longest."""
    ns=[];acc=N(ns);s0=build(flip(tree) if rev else tree,acc,ns)
    vec=K.vec;si={S:i for i,S in enumerate(K.sets)};nl=si.get(frozenset({10}))
    NK=K.n;END,BC,LAST=K.END,K.BADC,K.LAST
    lim=K.charkinds if not PLANT else NK
    memb=[None if n.on is None else [vec[a][si[n.on[0]]] and a<lim for a in range(NK)] for n in ns]
    prevs=[n.cond for n in ns if n.cond and (n.cond[3] in(('prev','wb','bolm','bot') if not rev else('next','wb','eol','eolm','end')))]
    need=sorted(set(si[c[1]] for c in prevs if c[1] is not None)|({nl} if any(c[3] in('bolm','eolm','eol') for c in prevs) else set()));ends=any(c[3] in('bot','bolm','end','eol','eolm') for c in prevs)
    def ctx(a):return tuple(vec[a][i] for i in need)+((a==END,a==LAST) if ends else ())
    anyc=any(n.cond for n in ns);reps={}
    for a in range(NK):reps.setdefault(ctx(a),a)
    def holds(c,left,right):
        k=c[3]
        if k=='prev':return vec[left][si[c[1]]]!=c[2]
        if k=='next':return vec[right][si[c[1]]]!=c[2]
        if k=='wb':return (vec[left][si[c[1]]]!=vec[right][si[c[1]]])!=c[2]
        if k=='bot':return left==END
        if k=='bolm':return left==END or(vec[left][nl] and right!=END)
        if k=='end':return right==END
        if k=='eol':return right==END or right==LAST
        if k=='eolm':return right==END or vec[right][nl]
    def clos(items,pv,a):
        """ordered closure of items at a position between kinds pv and a; stops at an accept when forward"""
        out=[];seen=set();stk=[(ns[i],o) for i,o in reversed(items)];hit=None
        while stk:
            n,o=stk.pop()
            if n.id in seen:continue
            seen.add(n.id)
            if n is acc:
                hit=o
                if not rev:break
                continue
            if n.on:out.append((n.id,o));continue
            if n.cond and not(holds(n.cond,a,pv) if rev else holds(n.cond,pv,a)):continue
            for e in reversed(n.eps):stk.append((e,o))
        return out,hit
    S={};L=[];T=[];one=True;pc={}
    def prune(z,a):
        # an item that adds no node (and no accept) before any next kind is no thread of its own
        if len(z)<2:return z
        ky=(tuple(i for i,_ in z),ctx(a))
        if ky not in pc:
            use=set()
            for r in (range(NK) if anyc else(0,)):
                out,hit=clos([(i,j) for j,(i,_) in enumerate(z)],a,r);use.update(o for _,o in out)
                if hit is not None:use.add(hit)
            pc[ky]=use
        return tuple(x for j,x in enumerate(z) if j in pc[ky])
    def st(items,pv,ever):
        if rev:items=tuple(sorted(items))
        key=(tuple(items),ctx(pv),ever)
        if key not in S:
            if len(L)>=cap:raise TooMany(cap)
            S[key]=len(L);L.append((tuple(items),reps[ctx(pv)],ever))
        return S[key]
    seeds=[]
    for a in range(NK):seeds.append(st(((s0.id,0),) if (rev or anch) else (),a,False))
    k=0
    while k<len(L):
        items,pv,ever=L[k];row=[]
        for a in range(NK):
            it=list(items)
            if not rev and not anch and not ever and a!=BC:it.append((s0.id,1))
            out,hit=clos(it,pv,a)
            step=[(ns[i].on[1].id,o) for i,o in out if memb[i][a]]
            # drop doubles, first wins
            sn=set();z=[]
            for i,o in step:
                if i not in sn:sn.add(i);z.append((i,o))
            step=prune(tuple(z),a);os_=set(o for _,o in step)
            if len(os_)>1:one=False
            pin=os_=={1};ev=ever or hit is not None
            z=tuple((i,0) for i,_ in step)
            if a==END:nx=-1
            elif rev or anch:nx=st(z,a,False) if z else -1
            else:nx=-1 if(not z and ev) else st(z,a,ev)
            row.append((nx,hit is not None,hit==1,pin))
        T.append(row);k+=1
    return T,seeds,one
def minimize(T,seeds,pins,skip=()):
    cl=[0]*len(T);n=1
    cols=[i for i in range(len(T[0])) if i not in skip]
    while 1:
        sig={};nc=[]
        for r,c in zip(T,cl):
            nc.append(sig.setdefault((c,tuple((cl[x[0]] if x[0]>=0 else -1,x[1],pins and x[1] and x[2],pins and x[3]) for x in(r[i] for i in cols))),len(sig)))
        if len(sig)==n:break
        cl=nc;n=len(sig)
    R=[None]*n
    for r,c in zip(T,cl):
        if R[c] is None:R[c]=[(cl[x[0]] if x[0]>=0 else -1,)+x[1:] for x in r]
    return R,[cl[s] for s in seeds]
def J(v):return','.join(map(str,v))
def dedup(rows):
    d={};ix=[d.setdefault(tuple(r),len(d)) for r in rows];return ix,list(d)
class Test:
    """the class test: C text of  static inline int NM_k(s,n,p,&l)  (kind of the character at p, its length)"""
    def __init__(t,nm,K,how):
        w=[];np=max(1,len(K.planes));t.bytes=128
        M=[K.M.get(m,0) for m in range(1<<np)]
        w.append(f'static const unsigned char {nm}_A[128]={{{J(K.asc)}}};')
        BL,BC=K.BADL,K.BADC
        bits=K.cpbits
        blk=[tuple(bits[b*64+i] for i in range(64)) for b in range(0x110000//64)]
        lfix,leaves=dedup(blk)
        lt='unsigned short' if len(leaves)>255 else'unsigned char';lw=2 if len(leaves)>255 else 1
        def lf():
            t.bytes+=8*np*len(leaves)+(1<<np)
            w.append(f'static const unsigned long long {nm}_lf[{len(leaves)}][{np}]={{'+','.join('{'+','.join(f'{sum((x>>k&1)<<i for i,x in enumerate(L))}ull' for k in range(np))+'}' for L in leaves)+'};')
            w.append(f'static const unsigned char {nm}_M[{1<<np}]={{{J(M)}}};')
        def rd(i,x):return f'{nm}_M['+'|'.join(f'(unsigned)({nm}_lf[{i}][{k}]>>({x})&1)<<{k}' for k in range(np))+']'
        bad=f'(c<0xC0?{BC}:{BL})'
        DEC=f'''static inline size_t {nm}_dec(const unsigned char *s,size_t end,size_t p,unsigned *cp){{
 unsigned char b=s[p];size_t len,i;unsigned v,floor;
 if(b<0x80u){{*cp=b;return 1;}} else if((b&0xE0u)==0xC0u){{len=2;v=b&0x1Fu;floor=0x80u;}} else if((b&0xF0u)==0xE0u){{len=3;v=b&0x0Fu;floor=0x800u;}} else if((b&0xF8u)==0xF0u){{len=4;v=b&0x07u;floor=0x10000u;}} else return 0;
 if(p+len>end)return 0;
 for(i=1;i<len;i++){{if((s[p+i]&0xC0u)!=0x80u)return 0;v=(v<<6)|(unsigned)(s[p+i]&0x3Fu);}}
 if(v<floor||v>0x10FFFFu||(v>=0xD800u&&v<=0xDFFFu))return 0;*cp=v;return len;}}'''
        H=f'static inline __attribute__((always_inline)) int {nm}_k(const unsigned char*s,size_t n,size_t p,size_t*l){{\n unsigned c=s[p];*l=1;\n if(c<0x80)return {nm}_A[c];\n'
        if how=='utf8':
            t2=[lfix[i] for i in range(32)];t3=[lfix[i] for i in range(1024)]
            hx,hb=dedup([lfix[(h<<6):(h<<6)+64] for h in range(272)])
            t.bytes+=lw*(32+1024+64*len(hb))+272
            w.append(f'static const {lt} {nm}_t2[32]={{{J(t2)}}},{nm}_t3[1024]={{{J(t3)}}},{nm}_b4[{64*len(hb)}]={{{J(sum(map(list,hb),[]))}}};static const unsigned char {nm}_t4[272]={{{J(hx)}}};');lf()
            w.append(H+f''' unsigned i,x;
 if(c<0xC2)return {bad};
 if(c<0xE0){{ if(n-p<2||(s[p+1]&0xC0)!=0x80)return {BL}; i={nm}_t2[c&31];x=s[p+1]&63;*l=2; }}
 else if(c<0xF0){{ unsigned h; if(n-p<3||(s[p+1]&0xC0)!=0x80||(s[p+2]&0xC0)!=0x80)return {BL}; h=(c&15)<<6|(s[p+1]&63); if(h<32||(h>>5)==27)return {BL}; i={nm}_t3[h];x=s[p+2]&63;*l=3; }}
 else {{ unsigned h; if(c>0xF4||n-p<4||(s[p+1]&0xC0)!=0x80||(s[p+2]&0xC0)!=0x80||(s[p+3]&0xC0)!=0x80)return {BL}; h=(c&7)<<6|(s[p+1]&63); if(h<16||h>=272)return {BL}; i={nm}_b4[{nm}_t4[h]<<6|(s[p+2]&63)];x=s[p+3]&63;*l=4; }}
 return {rd('i','x')};
}}''')
        elif how=='cp':
            mx,mb=dedup([lfix[h*16:h*16+16] for h in range(0x110000>>10)]);t.bytes+=lw*16*len(mb)+1088
            w.append(DEC);w.append(f'static const {lt} {nm}_m[{16*len(mb)}]={{{J(sum(map(list,mb),[]))}}};static const unsigned char {nm}_t[1088]={{{J(mx)}}};');lf()
            w.append(H+f' unsigned cp;size_t q={nm}_dec(s,n,p,&cp); if(!q)return {bad}; *l=q;\n '+f'{{unsigned i={nm}_m[({nm}_t[cp>>10]<<4)|((cp>>6)&15u)];return {rd("i","cp&63")};}}\n}}')
        else:
            lo=[];at=[];pv=None
            for c in range(0x80,0x110000):
                a=K.M.get(bits[c],0) if not 0xD800<=c<0xE000 else pv
                if a!=pv:lo.append(c if lo else 0);at.append(a);pv=a
            ix=[];j=0
            import bisect
            for h in range(512):ix.append(bisect.bisect_right(lo,h<<8)-1)
            ix.append(ix[-1] if False else bisect.bisect_right(lo,512<<8)-1)
            px,pb=dedup([tuple(K.M.get(bits[(b<<6)|i],0) if b>=2 else 0 for i in range(64)) for b in range(32)])
            t.bytes+=5*len(lo)+1026+32+64*len(pb)
            w.append(DEC);w.append(f'static const unsigned {nm}_lo[{len(lo)}]={{{J(lo)}}};static const unsigned char {nm}_at[{len(at)}]={{{J(at)}}};static const unsigned short {nm}_ix[513]={{{J(ix)}}};static const unsigned char {nm}_tw[{64*len(pb)}]={{{J(sum(map(list,pb),[]))}}},{nm}_tx[32]={{{J(px)}}};')
            w.append(f'static inline unsigned {nm}_seg(unsigned cp){{ unsigned h=cp>>8; int a={nm}_ix[h<512?h:512],b=h<512?{nm}_ix[h+1]:{len(lo)-1}; while(a<b){{int m=(a+b+1)/2; if({nm}_lo[m]<=cp)a=m; else b=m-1;}} return (unsigned)a; }}')
            w.append(H+f''' unsigned cp;size_t q;
 if(c>=0xC2u&&c<0xE0u&&p+1<n&&(s[p+1]&0xC0u)==0x80u){{*l=2;return {nm}_tw[(unsigned){nm}_tx[c&0x1Fu]<<6|(s[p+1]&0x3Fu)];}}
 if(c>=0xE1u&&c<0xEDu&&p+2<n&&(s[p+1]&0xC0u)==0x80u&&(s[p+2]&0xC0u)==0x80u)cp=(c&0x0Fu)<<12|(s[p+1]&0x3Fu)<<6|(s[p+2]&0x3Fu),q=3; else q={nm}_dec(s,n,p,&cp);
 if(!q)return {bad}; *l=q; return {nm}_at[{nm}_seg(cp)];
}}''')
        w.append(f'''static inline __attribute__((always_inline)) int {nm}_kb(const unsigned char*s,size_t n,size_t p,size_t*l){{ /* the character ending at p>0 */
 size_t j=1;int a; if(s[p-1]<0x80){{*l=1;return {nm}_A[s[p-1]];}} while(j<4&&j<p&&(s[p-j]&0xC0)==0x80)j++; a={nm}_k(s,p,p-j,l); if(*l!=j||a>={BL}){{*l=1;return s[p-1]<0xC0?{BC}:{BL};}} return a; }}''')
        t.c='\n'.join(w)
def firstbytes(K,kinds):
    F=[0]*256
    for c in range(128):F[c]=int(K.asc[c] in kinds)
    ok=[K.M.get(m,-1) in kinds for m in range(1<<max(1,len(K.planes)))]
    bits=K.cpbits
    for c in range(0x80,0x110000):
        if c>=0x800 and c%64 and False:continue
        if ok[bits[c]] and not 0xD800<=c<0xE000:
            b=(0xC0|c>>6) if c<0x800 else (0xE0|c>>12) if c<0x10000 else(0xF0|c>>18);F[b]=1
    for b in range(0x80,0xC0):F[b]=int(K.BADC in kinds)
    if K.BADL in kinds:
        for b in range(0xC0,256):F[b]=1
    return F
def needbyte(t):
    """a one-byte literal every match holds, at the top level (a stand-in for the compiler's own needed-byte fact)"""
    if t[0]=='c' and len(t[1])==1 and min(t[1])<128:return min(t[1])
    if t[0]=='cat':
        for x in reversed(t[1]):
            b=needbyte(x)
            if b is not None:return b
    if t[0]=='rep' and t[2]>0:return needbyte(t[1])
def needrun(t):
    """a literal at the end behind a class whose members share one 2-byte lead: the byte run the compiler's own fact states"""
    if t[0]=='cat' and len(t[1])>1 and t[1][-1][0]=='c' and len(t[1][-1][1])==1 and min(t[1][-1][1])<128:
        x=t[1][-2]
        while x[0]=='rep' and x[2]>0:x=x[1]
        if x[0]=='c' and len(x[1])<65 and all(0x80<=c<0x800 for c in x[1]) and len(set(c>>6 for c in x[1]))==1:
            m=sorted(c&63 for c in x[1])
            if m[-1]-m[0]==len(m)-1:return 0xC0|min(x[1])>>6,0x80|m[0],0x80|m[-1],min(t[1][-1][1])
def runs(t):
    """(the bytes every match starts with, the longest byte run every match holds): what today's offset-set / memchr start rows and `emitted` search for"""
    xs=t[1] if t[0]=='cat' else [t];L=[];cur=b'';pre=None
    def flat(xs):
        for x in xs:
            if x[0]=='cat':yield from flat(x[1])
            elif x[0]=='rep' and x[2]==x[3] and x[2]<9:
                for _ in range(x[2]):yield from flat([x[1]])
            else:yield x
    for x in flat(xs):
        if x[0]=='k':continue
        if x[0]=='c' and len(x[1])==1:cur+=chr(min(x[1])).encode();continue
        if pre is None:pre=cur
        L.append(cur);cur=b''
        if x[0]=='rep' and x[2]>0 and x[1][0]=='c' and len(x[1][1])==1:L.append(chr(min(x[1][1])).encode())
    if pre is None:pre=cur
    L.append(cur);return pre,max(L,key=len)
def width(t):
    """the least number of bytes of a match"""
    if t[0]=='c':m=min(t[1],default=0);return 1 if m<128 else 2 if m<0x800 else 3 if m<0x10000 else 4
    if t[0]=='cat':return sum(width(x) for x in t[1])
    if t[0]=='alt':return min(width(x) for x in t[1])
    if t[0]=='rep':return t[2]*width(t[1])
    return 0
def landmark(t):
    """a last one-byte literal no character before it can be: every match ends at one, and between two of them there is at most one match"""
    if t[0]!='cat' or t[1][-1][0]!='c' or len(t[1][-1][1])!=1 or min(t[1][-1][1])>127:return None
    b=min(t[1][-1][1]);bad=[]
    walk(('cat',t[1][:-1]),lambda x:bad.append(1) if(x[0]=='c' and b in x[1]) or x[0]=='k' else None)
    return None if bad else b
def emit(pat,nm,test='utf8',rep='code',span=1,front=1,cap=60000,ucp=False,min_=True,info=None):
    tree=P(pat,ucp).tree;K=Kinds(tree)
    if len(K.planes)>8:raise No('more than 8 large sets')
    F,sd,one=machine(tree,K,cap=cap);nf0=len(F)
    F,sd=minimize(F,sd,one)
    R=rs=None
    lm=landmark(tree) if front=='lm' else None;en=front=='end'
    if front=='lm' and lm is None:raise No('no landmark')
    if en and not(tree[0]=='cat' and tree[1][-1]==('k',None,False,'end')):raise No('no end')
    if not one or lm is not None or en:R,rs,_=machine(tree,K,rev=True,cap=cap);R,rs=minimize(R,rs,False)
    if info is not None:info.update(kinds=K.n,charkinds=K.charkinds,planes=len(K.planes),fwd=len(F),raw=nf0,rev=len(R) if R else 0,one=one)
    T=Test(nm,K,test);nb=needbyte(tree) if front else None
    w=[f'/* {pat} : {K.n} kinds, {len(F)} forward states, {len(R) if R else 0} reverse; test={test} rep={rep} span={span} front={front} */','#include <stddef.h>\n#include <string.h>\nstatic inline const unsigned char*fnd(const unsigned char*s,size_t n,const char*t,size_t k){size_t i=k-1;for(;i<n;i++){const unsigned char*z=memchr(s+i,(unsigned char)t[k-1],n-i);if(!z)return 0;i=(size_t)(z-s);if(!memcmp(z-(k-1),t,k))return z-(k-1);}return 0;}',T.c]
    pre,run=runs(tree);seek=pre if front=='seek' else b'';hexs=lambda b:''.join('\\x%02x'%c for c in b)
    B=lambda ks:sum(1<<a for a in ks)
    # the state a skip may stand in: its self loop, with no action, on every kind it does not leave by
    def quiet(r,i,ks):return [a for a in ks if r[a][0]==i and not r[a][1] and not(one and r[a][3])]
    chars=[a for a in range(K.n) if a!=K.END]
    def body(tag,X,rev,o):
        spans=0;tb=0
        pinned=one and not rev
        def acts(x):
            s=''
            if x[1]:s+=('m=p;' if rev else('e=p;'+(f'b={"p" if x[2] else "q"};' if one else'')))
            if pinned and x[3]:s+='q=p;'
            return s
        kind=(f'a=p?{nm}_kb(s,n,p,&l):{K.END};' if rev else f'a=p<n?{nm}_k(s,n,p,&l):{K.END};')
        if K.LAST is not None:kind+=(f'if(a=={K.asc[10]}&&p==n)a={K.LAST};' if rev else f'if(a=={K.asc[10]}&&p+1==n)a={K.LAST};')
        go='p-=l;' if rev else'p+=l;'
        stop='if(p<=lo)goto %send;'%tag if rev else''
        if rep=='code':
            for i,r in enumerate(X):
                o.append(f' {tag}{i}:;')
                if front and not rev and any(i==z for z in sd):
                    qs=quiet(r,i,chars);lv=[a for a in chars if a not in qs]
                    if len(qs)>0 and not r[K.END][1] and seek:
                        o.append(f'  if(p<n){{const unsigned char*z=fnd(s+p,n-p,"{hexs(seek)}",{len(seek)});size_t y=z?(size_t)(z-s):n;if(y!=p){{p=y;'+(f'a={nm}_kb(s,n,p,&l);switch(a){{'+' '.join(' '.join(f'case {a}:' for a in range(K.n) if sd[a]==v)+f' goto S{v};' for v in sorted(set(sd)))+' default:__builtin_unreachable();}' if len(set(sd))>1 else '')+'}}')
                    elif len(qs)>0 and not r[K.END][1]:
                        if (i,) not in fr:
                            fr[(i,)]=firstbytes(K,lv);o_pre.append(f'static const unsigned char {nm}_F{i}[256]={{{J(fr[(i,)])}}};')
                        one1=[b for b in range(256) if fr[(i,)][b]]
                        if len(one1)==1:o.append(f'  {{const unsigned char*z=p<n?memchr(s+p,{one1[0]},n-p):0;p=z?(size_t)(z-s):n;}}')
                        else:o.append(f'  while(p<n&&!{nm}_F{i}[s[p]])p++;')
                acs=[acts(r[a]) for a in range(K.n)];same=all(('e=p;' in x or'm=p;' in x) for x in acs) and len(set((r[a][1],r[a][2]) for a in range(K.n)))==1
                if same:
                    x=(r[0][0],r[0][1],r[0][2],False);o.append('  '+acts(x));acs=[acts((0,False,False,r[a][3])) for a in range(K.n)]
                sl=[a for a in chars if r[a][0]==i and not(pinned and r[a][3])]
                selfacc=''
                if span and sl and len(set(acs[a] for a in sl))==1:
                    spans+=1;ac=acs[sl[0]];pre=acts((0,True,False,False)) if same else''
                    if same and not rev:pre='e=p;'                                # b cannot move inside the loop
                    if rev:o.append(f'  for(;;){{ {kind} if(!({B(sl)}u>>a&1))break; {ac}{stop}{go}{pre} }}')
                    else:o.append(f'  for(;;){{ {kind} if(!({B(sl)}u>>a&1))break; {ac}{go}{pre} }}')
                else:sl=[];o.append('  '+kind)
                g={}
                for a in range(K.n):
                    if a in sl:continue
                    x=r[a];g.setdefault(acs[a]+(f'goto {tag}end;' if x[0]<0 or a==K.END else stop+go+f'goto {tag}{x[0]};'),[]).append(a)
                o.append('  switch(a){'+' '.join(' '.join(f'case {a}:' for a in v)+' '+k for k,v in g.items())+(' default:__builtin_unreachable();')+'}')
        else:
            # a row: next state, and three action bits
            t=[];sm=[]
            for i,r in enumerate(X):
                t+=[(x[0] if x[0]>=0 else 4095)|x[1]<<12|(x[1] and x[2])<<13|bool(pinned and x[3])<<14 for x in r]
                sl=[a for a in chars if r[a][0]==i and not r[a][1] and not(pinned and r[a][3])];sm.append(B(sl));spans+=bool(sl)
            if len(X)>4095:raise No('rows')
            tb=2*len(t)
            o_pre.append(f'static const unsigned short {nm}_{tag}T[{len(t)}]={{{J(t)}}};')
            sa=[]
            for i,r in enumerate(X):sa.append(B([a for a in chars if r[a][0]==i and r[a][1] and not r[a][2] and not(pinned and r[a][3])]) )
            if span:o_pre.append(f'static const unsigned {nm}_{tag}S[{len(X)}]={{{J(sm)}}},{nm}_{tag}C[{len(X)}]={{{J(sa)}}};')
            o.append('  for(;;){ unsigned x;')
            if front and not rev:
                i=sd[K.END];r=X[i];qs=quiet(r,i,chars)
                if qs and not r[K.END][1]:
                    fr[(i,)]=firstbytes(K,[a for a in chars if a not in qs]);o_pre.append(f'static const unsigned char {nm}_F{i}[256]={{{J(fr[(i,)])}}};')
                    o.append(f'  if(st=={i})while(p<n&&!{nm}_F{i}[s[p]])p++;')
            o.append('  '+kind)
            if span:
                o.append(f'  {{unsigned z={nm}_{tag}S[st]; while(z>>a&1){{ {stop}{go}{kind} }} z={nm}_{tag}C[st]; if(z>>a&1){{ do{{ {"m=p;" if rev else "e=p;"+("b=q;" if one else "")}{stop}{go}{kind} }}while(z>>a&1); }} }}')
            o.append(f'  x={nm}_{tag}T[st*{K.n}u+(unsigned)a];')
            if rev:o.append(f'  if(x&4096)m=p; if((x&4095)==4095||a=={K.END})goto {tag}end; {stop}{go} st=x&4095; }}')
            else:o.append('  if(x&4096){e=p;'+('b=x&8192?p:q;' if one else'')+'}'+(' if(x&16384)q=p;' if one else'')+f' if((x&4095)==4095||a=={K.END})goto {tag}end; {go} st=x&4095; }}')
        return spans,tb
    fr={};o_pre=[];o=[]
    vs=sorted(set(sd))
    if lm is not None or en:           # the two walks back: no forward machine at all
        one=False;s1=b1=0;rv=[rs[K.END]] if en else sorted(set(rs));o.append(' m=(size_t)-1;')
        if len(rv)>1:raise No('the walk back needs the character after the end')
        if en:o.append(f' p=e=n; goto R{rv[0]};')
        else:o.append(f' next: {{const unsigned char*z=q<n?memchr(s+q,{lm},n-q):0;if(!z)return 0;p=e=(size_t)(z-s)+1;lo=q;q=e;}} goto R{rv[0]};')
        s2,b2=body('R',R,True,o)
        o.append(' Rend: if(m==(size_t)-1)'+('return 0;' if en else'goto next;')+' o[0][0]=(ptrdiff_t)m;o[0][1]=(ptrdiff_t)e;return 1;')
    else:
        start=(f' goto S{sd[0]};' if rep=='code' else f' st={sd[0]};') if len(vs)==1 else None
        if start is None:
            o.append(f' if(from==0)a={K.END}; else a={nm}_kb(s,n,from,&l);')
            if rep=='code':o.append(' switch(a){'+' '.join(' '.join(f'case {a}:' for a in range(K.n) if sd[a]==v)+f' goto S{v};' for v in vs)+' default:__builtin_unreachable();}')
            else:o.append(f' {{static const unsigned short sd[]={{{J(sd)}}};st=sd[a];}}')
        else:o.append(start)
        s1,b1=body('S',F,False,o);o.append(' Send: if(e==(size_t)-1)return 0;')
        s2=b2=0
        if one:o.append(' o[0][0]=(ptrdiff_t)b;o[0][1]=(ptrdiff_t)e;return 1;')
        else:
            o.append(' p=e;m=e;')
            rv=sorted(set(rs));seed=list(rs)
            o.append(f' a=p<n?{nm}_k(s,n,p,&l):{K.END};'+(f'if(a=={K.asc[10]}&&p+1==n)a={K.LAST};' if K.LAST is not None else'') if len(rv)>1 else'')
            if rep=='code':o.append(' switch(a){'+' '.join(' '.join(f'case {a}:' for a in range(K.n) if seed[a]==v)+f' goto R{v};' for v in rv)+' default:__builtin_unreachable();}' if len(rv)>1 else f' goto R{rv[0]};')
            else:o.append(f' {{static const unsigned short sd[]={{{J(seed)}}};st=sd[a];}}' if len(rv)>1 else f' st={rv[0]};')
            s2,b2=body('R',R,True,o);o.append(' Rend: o[0][0]=(ptrdiff_t)m;o[0][1]=(ptrdiff_t)e;return 1;')
    w+=o_pre
    ft=''
    if front and width(tree):ft+=f' if(from>n||n-from<{width(tree)})return 0;\n'
    nr=needrun(tree) if front else None
    if lm is not None or en:nb=nr=None
    if front=='seek' and len(run)>1:ft+=f' if(n<=from||!fnd(s+from,n-from,"{hexs(run)}",{len(run)}))return 0;\n'
    elif nr:ft+=f' {{size_t z=from+2;for(;;z++){{const unsigned char*y=z<n?memchr(s+z,{nr[3]},n-z):0;if(!y)return 0;z=(size_t)(y-s);if(s[z-2]=={nr[0]}&&s[z-1]>={nr[1]}&&s[z-1]<={nr[2]})break;}}}}\n'
    elif nb is not None:ft+=f' {{const unsigned char*z=n>from?memchr(s+from,{nb},n-from):0;if(!z)return 0;}}\n'
    w.append(f'int {nm}_s(const unsigned char*s,size_t n,size_t from,ptrdiff_t o[1][2]){{ size_t p=from,l=1,q=from,b=0,e=(size_t)-1,lo=from,m=0;int a=0;unsigned st=0;(void)q;(void)b;(void)lo;(void)st;(void)m;\n'
      +ft)
    w+=o;w.append('}');src='\n'.join(w)+'\n'
    if info is not None:info.update(spans=s1+s2,tables=T.bytes+b1+b2+256*len(fr),src=len(src),need=nb)
    return src
SEVEN={'a':r'\p{L}+','b':r'\p{L}+@','c':r'(?:\p{L}+[ ,.]*){3,8}\?','d':r'\p{L}+[é.]','e':r'[à-ö]+@','f':r'\p{L}{2,30}@','g':r'\p{Lu}\p{L}+'}
if __name__=='__main__':
    for k,p in SEVEN.items():
        i={};emit(p,k,info=i);print(k,p,i)
