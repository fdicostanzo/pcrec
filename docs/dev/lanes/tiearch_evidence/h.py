"""The answer harness of r370's soundness critic (libpcre2 through ctypes, today's artifact and an
opened one side by side), with a callout shim. TIE_PCREC: a compiler built with open.diff;
TIE_SCRATCH: a writable directory. Used by open.py and grow1.py."""
import ctypes as C, os, subprocess, sys, tempfile, itertools, random, re
S=os.environ['TIE_SCRATCH']
B=os.environ['TIE_PCREC']
os.makedirs(S+'/w',exist_ok=True)
P=C.CDLL('libpcre2-8.so.0')
P.pcre2_compile_8.restype=C.c_void_p; P.pcre2_match_data_create_from_pattern_8.restype=C.c_void_p
P.pcre2_get_ovector_pointer_8.restype=C.POINTER(C.c_size_t)
UNSET=C.c_size_t(-1).value
VETO=0
class Pc:
    def __init__(s,p,utf):
        e=C.c_int();o=C.c_size_t()
        c=P.pcre2_compile_8(p,C.c_size_t(len(p)),C.c_uint32((0x80000|0x20000) if utf else 0),C.byref(e),C.byref(o),None)
        if not c: raise ValueError('pcre2 %d'%e.value)
        s.c=C.c_void_p(c)
        s.m=C.c_void_p(P.pcre2_match_data_create_from_pattern_8(s.c,None))
        s.v=P.pcre2_get_ovector_pointer_8(s.m)
        n=C.c_uint32();P.pcre2_pattern_info_8(s.c,C.c_uint32(4),C.byref(n));s.n=n.value+1
    def find(s,t,f,opt=0):
        r=P.pcre2_match_8(s.c,t,C.c_size_t(len(t)),C.c_size_t(f),C.c_uint32(opt),s.m,None)
        if r==-1: return None
        if r<0: return ('ERR',r)
        return tuple((-1,-1) if (i>=r or s.v[2*i]==UNSET) else (s.v[2*i],s.v[2*i+1]) for i in range(s.n))
    def all(s,t,utf):
        out=[];pos=0;opt=0
        while pos<=len(t):
            m=s.find(t,pos,opt)
            if m and m[0]=='ERR': return out+[m]
            if m is None:
                if not opt: break
                pos+=1
                while utf and pos<len(t) and t[pos]&0xc0==0x80: pos+=1
                opt=0; continue
            out.append(m); opt=0
            if m[0][1]<=m[0][0]: opt=0x80000000|0x8   # ANCHORED | NOTEMPTY_ATSTART
            pos=max(pos,m[0][1])
            if len(out)>300: return out+['LOOP']
        return out
class It(C.Structure):
    _fields_=[('hdr',C.c_uint32),('rc',C.c_int32),('flags',C.c_uint32),('s',C.c_char_p),('n',C.c_size_t),('lo',C.c_size_t),('vars',C.c_void_p),('nv',C.c_size_t),('b',C.c_void_p)]
STAMP=re.compile(r'#define RX_(ENGINE|DFA_SCAN|DFA_START|VM_PREFILTER|VM_PREFILTER_LANG|VM_RESEED|DFA_PREFILTER|REQ_WHY|REQ_HANDOFF|VM_START|NCAPS) +(\S+)')
class Rx:
    def __init__(s,p,lift='',opts=()):
        s.d=tempfile.mkdtemp(dir=S+'/w'); e=dict(os.environ); e.pop('PCREC_LIFT',None)
        if lift: e['PCREC_LIFT']=lift
        r=subprocess.run([B,'-p','rx','--features','all','-o',s.d+'/o.c',*opts,'--pattern',os.fsdecode(p)],env=e,capture_output=True)
        s.err=r.stderr.decode(errors='replace').strip()[:230]
        if r.returncode: s.ok=False; s.st={}; s.txt=''; return
        t=open(s.d+'/o.c',encoding='latin1').read(); s.txt=t; h=open(s.d+'/o.h',encoding='latin1').read()
        s.st={a:b.strip('"') for a,b in STAMP.findall(t+h)}
        if 'rx_callout_pass' in t:
            open(s.d+'/o.c','a').write('\nstatic ptrdiff_t cpf(const rx_ctx *c) { return VETO && (c->pos & 1) ? -1 : 0; }\nconst rx_callout_ref rx_callout_pass = { cpf, 0 };\n'.replace('VETO',str(VETO)))
        r=subprocess.run(['gcc','-O1','-w','-shared','-fPIC','-o',s.d+'/o.so',s.d+'/o.c'],capture_output=True)
        s.ok=r.returncode==0
        if not s.ok: s.err='GCC '+r.stderr.decode()[:300]; return
        s.l=C.CDLL(s.d+'/o.so'); s.n=int(s.st['NCAPS']); s.sp=(C.c_ssize_t*(2*s.n))()
        s.l.rx_search.argtypes=[C.c_char_p,C.c_size_t,C.c_size_t,C.c_void_p]
        s.nx=hasattr(s.l,'rx_next')
    def _g(s): return tuple((s.sp[2*i],s.sp[2*i+1]) for i in range(s.n))
    def find(s,t,f):
        r=s.l.rx_search(t,len(t),f,s.sp)
        return None if r==0 else ('ERR',r) if r<0 else s._g()
    def all(s,t):
        i=It(0x49540000|(3<<8)|1,1,0,t,len(t),0,None,0,None); out=[]
        while len(out)<300:
            r=s.l.rx_next(C.byref(i),s.sp)
            if r==0: return out
            if r<0: return out+[('ERR',r)]
            out.append(s._g())
        return out+['LOOP']
def subjects(alpha,n=5,extra=(),cap=700):
    L=[b''.join(x) for k in range(n+1) for x in itertools.product(alpha,repeat=k)]
    r=random.Random(1)
    if len(L)>cap: L=L[:cap//2]+r.sample(L[cap//2:],cap//2)
    L+=[b''.join(r.choice(alpha) for _ in range(r.randint(12,70))) for _ in range(60)]
    return L+list(extra)
K=('ENGINE','DFA_SCAN','VM_PREFILTER','VM_PREFILTER_LANG','VM_RESEED','REQ_WHY','REQ_HANDOFF','VM_START')
def st(x): return '/'.join(x.st.get(i,'-') for i in K)
def run(p,alpha,lifts,opts=(),utf=False,n=5,pc=True,pcp=None):
    p=p if isinstance(p,bytes) else p.encode()
    o=tuple(opts)+(('-e','utf8') if utf else ())
    base=Rx(p,'',o)
    pcx=Pc(pcp or p,utf) if pc else None
    print('##',p,' '.join(o),'\n   base',st(base) if base.ok else 'NOT-OK '+base.err)
    sub=subjects(alpha,n)
    def chk(x,name):
        nb=np=c=0;fb=fp=None
        for t in sub:
            fr=[i for i in range(len(t)+1) if not(utf and i<len(t) and t[i]&0xc0==0x80)]
            if len(fr)>8: fr=fr[:4]+fr[-4:]
            q=[('S',i) for i in fr]+([('A',0)] if x.nx else [])
            for w,i in q:
                a=x.find(t,i) if w=='S' else x.all(t)
                c+=1
                if x is not base and base.ok:
                    b=base.find(t,i) if w=='S' else (base.all(t) if base.nx else a)
                    if a!=b: nb+=1; fb=fb or (w,t,i,'got',a,'today',b)
                if pcx:
                    b=pcx.find(t,i) if w=='S' else pcx.all(t,utf)
                    if a!=b: np+=1; fp=fp or (w,t,i,'got',a,'pcre2',b)
        print('   %-18s %s checks=%d diff_today=%d diff_pcre2=%d'%(name,st(x),c,nb,np), fb or '', fp or '')
    if base.ok: chk(base,'today')
    for l in lifts:
        x=Rx(p,l,o)
        if not x.ok: print('   %-18s NOT-OK %s'%(l,x.err)); continue
        if base.ok and x.txt==base.txt: print('   %-18s unmoved'%l); continue
        chk(x,l)
    sys.stdout.flush()
    return base
