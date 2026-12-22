"""lab5: arms over one binary S (N + corrected KEEP + PAIR and SPAN rev 5 by lever). Set by environment only.
N today; K +KEEP; P +PAIR; PK +KEEP+PAIR; SK +KEEP+PAIR+SPAN (rev 5: row 8 asks the kit); S4 = SK with rev 4's row 8; SN = SPAN without KEEP; OLD = rev 4's prototype PG, SPANG"""
import os,re,sys,hashlib,subprocess,pickle,tempfile,random,math,collections,threading
from multiprocessing.pool import ThreadPool
D='/var/tmp/pcrec-pcrec/scratch/looklocdes5/'; R='/var/tmp/pcrec-pcrec/scratch/crit-keep-design/'; K=D+'kit/'; T=R+'texts/'
AB=['-I',K+'an','--analysis','u8flat']; NL=['--memfn=no-lone-byte']
CFG={'byte':['-e','byte'],'utf8':['-e','utf8'],'ub':['-e','utf8']+AB,'vm':['-e','byte','--engine=vm'],'fpf':['-e','byte','--engine=vm','-fprefilter'],'nohand':['-e','byte','-fno-req-handoff'],'ubfpf':['-e','utf8','--engine=vm','-fprefilter']+AB,'ubvm':['-e','utf8','--engine=vm']+AB}
S=D+'S/build/pcrec'
ARM={'N':(S,{'PROTO_DENY':'1'},NL),'K':(S,{'PROTO_DENY':'1'},[]),'P':(S,{'PROTO_DENY':'1','PROTO_PAIR':'2'},NL),'PK':(S,{'PROTO_DENY':'1','PROTO_PAIR':'2'},[]),
 'SK':(S,{'PROTO_PAIR':'2'},[]),'S4':(S,{'PROTO_PAIR':'2','PROTO_R8':'1'},[]),'SN':(S,{'PROTO_PAIR':'2'},NL),'OLD':(R+'bin/PG',{'PROTO_PAIR':'2','PROTO_R8':'2','CURE':'G'},[])}
def b(p): return p if isinstance(p,bytes) else p.encode('utf-8','surrogateescape')
def tmp(f): return f+'.%d.%d.%d'%(os.getpid(),threading.get_ident(),random.getrandbits(40))
def put(k,v): q=tmp(k); pickle.dump(v,open(q,'wb')); os.rename(q,k); return v
def comp(a,c,p,extra=()):
    k=K+'cache/'+hashlib.sha256(repr((a,c,tuple(extra),b(p))).encode()).hexdigest()
    if os.path.exists(k): return pickle.load(open(k,'rb'))
    bn,env,x=ARM[a]
    try:
        r=subprocess.run(['nice','prlimit','--as=4294967296',bn,'--features','all','-p','rx']+CFG[c]+x+list(extra)+['-o','-','--pattern',b(p)],capture_output=True,timeout=60,env=dict(os.environ,PROTO_ROW='1',**env)); v=(r.returncode,r.stdout,r.stderr)
    except subprocess.TimeoutExpired: v=('TIMEOUT',b'',b'')
    return put(k,v)
def st(v):
    t=v[1].decode('latin1'); g=lambda k:(re.findall(r'#define RX_'+k+r' +(.*)',t) or [''])[0].strip('"'); m=re.findall(rb'PROTO row (\S+)',v[2])
    return dict(row=m[-1].decode() if m else '-',run=g('REQ_RUN'),byte=g('REQ_BYTE'),why=g('REQ_WHY'),hand=g('REQ_HANDOFF'),pf=g('DFA_PREFILTER'),scan=g('DFA_SCAN'),eng=g('ENGINE'),mc=re.findall(r'memchr\([^;]*?, *(\d+),',t))
def exe(c,drv='fa.c'):
    e=K+'cache/x_'+drv[:2]+hashlib.sha256(c).hexdigest()[:24]
    if not os.path.exists(e):
        with tempfile.TemporaryDirectory(dir=K+'tmp') as d:
            open(d+'/rx.c','wb').write(c); open(d+'/rx.h','w').write('#include "rx.c"\n')
            g=subprocess.run(['nice','gcc','-O2','-w','-I'+d,'-o',d+'/x',K+drv],capture_output=True,text=True)
            if g.returncode: raise RuntimeError(g.stderr[:300])
            os.rename(d+'/x',e)
    return e
def perf(a,to=120):
    q=subprocess.run(['nice','perf','stat','-e','instructions:u','-x,']+a,capture_output=True,text=True,timeout=to)
    if q.returncode: raise RuntimeError(q.stdout[:80]+q.stderr[:200])
    return int(q.stderr.split(',')[0]),q.stdout.strip()
def cost(a,c,p,f,drv='fa.c',passes=2):
    v=comp(a,c,p)
    if v[0]!=0: raise RuntimeError('rc %s'%v[0])
    k=K+'cache/c_'+hashlib.sha256(v[1]+(f+drv).encode()).hexdigest()
    if os.path.exists(k): return pickle.load(open(k,'rb'))
    e=exe(v[1],drv); z,_=perf([e,f,'0']); w,m=perf([e,f,str(passes)]); return put(k,((w-z)/passes/os.path.getsize(f),m))
def ins(a,c,p,unit,tail=b'',n=1<<20,reps=20):
    e=exe(comp(a,c,p)[1],'reg.c'); z=perf([e,str(n),unit.hex(),tail.hex(),'0'])[0]; r,o=perf([e,str(n),unit.hex(),tail.hex(),str(reps)]); return (r-z)/reps/n,o
sys.path.insert(0,R+'tree/tests/litscan')
def loads(a,c,p,texts,sizes=(2048,4096,8192)):
    import gate_growth as g
    v=comp(a,c,p)
    with tempfile.TemporaryDirectory(dir=K+'tmp') as d:
        subprocess.run(['nice',ARM[a][0],'--features','all','-p','rx']+CFG[c]+ARM[a][2]+['-o',d+'/rx.c','--pattern',b(p)],capture_output=True,timeout=60,env=dict(os.environ,**ARM[a][1]))
        g.counter(R+'tree',d); return [[g.loads(d,q,u,n,s)[1] for n in sizes] for q,u,s in texts]
_src=open(K+'gate_growth.py').read(); _m=re.search(r'ANSWERS *= *(r?)"""(.*?)"""',_src,re.S); AN=_m.group(2) if _m.group(1) else eval('"""'+_m.group(2)+'"""')
cq=lambda s:'"%s"'%''.join('\\%03o'%x for x in s)
def ans(a,c,p,iters=300):
    u8=c.startswith('u'); v=comp(a,c,p); pb=b(p)
    if v[0]!=0: return 'pcrec refuses'
    s=st(v); run=b''.join(bytes([int(re.match(r'\[?(..)',x).group(1),16)]) for x in re.findall(r'\[[^\]]*\]|[0-9a-f]{2}',s['run'].split('@')[0].split('/')[0])) if '@' in s['run'] else b''
    lits=sorted(set(re.findall(rb'[a-z0-9A-Z,;=:#"]',pb)))[:14]; words=[w for w in re.findall(rb'[A-Za-z0-9 :="\x80-\xff]{2,16}',pb)][:6]
    pcs=[x for x in [run,run[:-1],run[1:],run+run,b' ',b'\n','é'.encode()]+words+lits+([] if u8 else [b'\xc3',b'\xff']) if x and b'\0' not in x and len(x)<18]
    t=AN.replace('PIECES',', '.join(map(cq,pcs))).replace('PATTERN',cq(pb)).replace('OPTS','(PCRE2_UTF|PCRE2_MATCH_INVALID_UTF)' if u8 else '0').replace('it < 1500','it < %d'%iters)
    with tempfile.TemporaryDirectory(dir=K+'tmp') as d:
        open(d+'/a.c','w').write(t); open(d+'/rx.c','wb').write(v[1]); open(d+'/rx.h','w').write('#include "rx.c"\n')
        g=subprocess.run(['nice','gcc','-O1','-w','-I'+d,d+'/a.c','-o',d+'/a','-lpcre2-8'],capture_output=True,text=True)
        if g.returncode: return 'no build'
        try: r=subprocess.run(['nice',d+'/a','7'],capture_output=True,timeout=90)
        except subprocess.TimeoutExpired: return 'timeout'
        return 'pcre2 refuses' if r.returncode==3 else 'rc=%d '%r.returncode+r.stdout.decode('latin1').strip()[:300]
C=[p for p in pickle.load(open(K+'corpus.pkl','rb')) if b'\0' not in b(p)]
gm=lambda r: math.exp(sum(map(math.log,r))/len(r)) if r else 0
rat=lambda y,x: max(y,.02)/max(x,.02)
def movers(A,B,c,L):
    with ThreadPool(4) as t: return [p for p in t.map(lambda p:p if (lambda x,y:x[0]==0 and x[1]!=y[1])(comp(A,c,p),comp(B,c,p)) else None,L,8) if p is not None]
