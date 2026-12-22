"""arms: BASE[:CURE]; BASE in U (main+unit4), N-based P with levers"""
import os,re,sys,hashlib,subprocess,pickle,tempfile,random
D='/var/tmp/pcrec-pcrec/scratch/looklocdes4/'; R='/var/tmp/pcrec-pcrec/scratch/crit-looklocdes3-design/'
AB=['-I',D+'an','--analysis','u8flat']
CFG={'byte':['-e','byte'],'utf8':['-e','utf8'],'ub':['-e','utf8']+AB,'vm':['-e','byte','--engine=vm'],'fpf':['-e','byte','--engine=vm','-fprefilter']}
BASE={'U':('U',{}),'N':('P',{'PROTO_DENY':'1'}),'PAIR':('P',{'PROTO_DENY':'1','PROTO_PAIR':'2'}),'SPANNK':('P',{'PROTO_PAIR':'2','PROTO_R8':'2'}),
 'FIX':('P',{'PROTO_PAIR':'2','PROTO_R8':'2','PROTO_KEEP':'1'}),'UK':('U',{'PROTO_K199':'1'})}
def b(p): return p if isinstance(p,bytes) else p.encode('utf-8','surrogateescape')
def comp(arm,cfg,pat,extra=()):
    ba,_,cu=arm.partition(':'); t,env=BASE[ba]; env=dict(env,CURE=cu)
    k=D+'cache/'+hashlib.sha256(repr((arm+('#2' if arm.endswith(':G') else ''),cfg,tuple(extra),b(pat))).encode()).hexdigest()
    if os.path.exists(k): return pickle.load(open(k,'rb'))
    try:
        r=subprocess.run(['nice','prlimit','--as=4294967296',D+t+'/build/pcrec','--features','all','-p','rx']+CFG[cfg]+list(extra)+['-o','-','--pattern',b(pat)],capture_output=True,timeout=60,env=dict(os.environ,**env)); v=(r.returncode,r.stdout,r.stderr)
    except subprocess.TimeoutExpired: v=('TIMEOUT',b'',b'')
    q=k+'.%d'%random.getrandbits(48); pickle.dump(v,open(q,'wb')); os.rename(q,k); return v
def st(v):
    t=v[1].decode('latin1'); g=lambda k:(re.findall(r'#define RX_'+k+r' +(.*)',t) or [''])[0].strip('"')
    return dict(run=g('REQ_RUN'),byte=g('REQ_BYTE'),why=g('REQ_WHY'),handoff=g('REQ_HANDOFF'),pf=g('DFA_PREFILTER'),scan=g('DFA_SCAN'),eng=g('ENGINE'),mc=re.findall(r'memchr\([^;]*?, *(\d+),',t))
def exe(c,src,o='-O2',libs=()):
    h=hashlib.sha256(c+src.encode()+o.encode()).hexdigest()[:24]; e=D+'cache/x_'+h
    if not os.path.exists(e):
        with tempfile.TemporaryDirectory(dir=D+'tmp') as d:
            open(d+'/rx.c','wb').write(c); open(d+'/rx.h','w').write('#include "rx.c"\n')
            g=subprocess.run(['nice','gcc',o,'-w','-I'+d,'-o',d+'/x',src]+list(libs),capture_output=True,text=True)
            if g.returncode: raise RuntimeError(g.stderr[:400])
            os.rename(d+'/x',e)
    return e
def perf(a,to=100):
    q=subprocess.run(['nice','perf','stat','-e','instructions:u','-x,']+a,capture_output=True,text=True,timeout=to)
    if q.returncode: raise RuntimeError(q.stderr[:200])
    return int(q.stderr.split(',')[0]),q.stdout.strip()
def cost(arm,cfg,pat,f,passes=2):
    v=comp(arm,cfg,pat)
    if v[0]!=0: raise RuntimeError('rc')
    k=D+'cache/c_'+hashlib.sha256(v[1]+f.encode()).hexdigest()
    if os.path.exists(k): return pickle.load(open(k,'rb'))
    e=exe(v[1],D+'fa.c'); a,_=perf([e,f,'0']); c,m=perf([e,f,str(passes)])
    r=((c-a)/passes/os.path.getsize(f),m); pickle.dump(r,open(k,'wb')); return r
def ins(arm,cfg,pat,unit,tail,n=1<<20,reps=20):
    e=exe(comp(arm,cfg,pat)[1],D+'reg.c'); return round(perf([e,str(n),unit.hex(),tail.hex(),str(reps)])[0]/1e6-8.5*n/(1<<20),1)
def ins1(arm,cfg,pat,unit,tail,n):
    e=exe(comp(arm,cfg,pat)[1],D+'reg.c'); u=perf([e,str(n),unit.hex(),tail.hex(),'0'])[0]; return round((perf([e,str(n),unit.hex(),tail.hex(),'1'])[0]-u)/1e6,2)
