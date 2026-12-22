"""ag.py CFG A B N : answers of B against libpcre2 on up to N movers, every start offset; growth of B against A by instructions of one search on four texts"""
import sys,collections; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from lab import *
from multiprocessing.pool import ThreadPool
src=open(D+'gate_growth.py').read(); m=re.search(r'ANSWERS *= *(r?)"""(.*?)"""',src,re.S); AN=m.group(2) if m.group(1) else eval('"""'+m.group(2)+'"""')
cq=lambda s:'"%s"'%''.join('\\%03o'%x for x in s)
def runb(s): return b''.join(bytes([int(re.match(r'\[?(..)',x).group(1),16)]) for x in re.findall(r'\[[^\]]*\]|[0-9a-f]{2}',s['run'].split('@')[0].split('/')[0])) if '@' in s['run'] else b''
def ans(arm,cfg,pat,iters=300,extra=()):
    u8=cfg in('utf8','ub'); pb=b(pat); v=comp(arm,cfg,pat,extra)
    if v[0]!=0: return 'refused'
    run=runb(st(v)); lits=sorted(set(re.findall(rb'[a-z0-9A-Z,;=:#]',pb)))[:14]; words=[w for w in re.findall(rb'[A-Za-z0-9 :=\x80-\xff]{2,16}',pb)][:6]
    pcs=[x for x in [run,run[:-1],run[1:],run+run,b' ',b'\n','é'.encode()]+words+lits+([] if u8 else [b'\xc3',b'\xff']) if x and b'\0' not in x and len(x)<18]
    t=AN.replace('PIECES',', '.join(map(cq,pcs))).replace('PATTERN',cq(pb)).replace('OPTS','(PCRE2_UTF|PCRE2_MATCH_INVALID_UTF)' if u8 else '0').replace('it < 1500','it < %d'%iters)
    with tempfile.TemporaryDirectory(dir=D+'tmp') as d:
        open(d+'/a.c','w').write(t); open(d+'/rx.c','wb').write(v[1]); open(d+'/rx.h','w').write('#include "rx.c"\n')
        g=subprocess.run(['nice','gcc','-O1','-w','-I'+d,d+'/a.c','-o',d+'/a','-lpcre2-8'],capture_output=True,text=True)
        if g.returncode: return 'no build'
        try: r=subprocess.run(['nice',d+'/a','7'],capture_output=True,timeout=90)
        except subprocess.TimeoutExpired: return 'timeout'
        return 'pcre2 refuses' if r.returncode==3 else 'rc=%d '%r.returncode+r.stdout.decode('latin1').strip()[:300]
def units(pat):
    w=[x for x in re.findall(rb'[A-Za-z0-9:=,;#\x80-\xff ]{1,12}',re.sub(rb'\(\?[a-zA-Z^-]*[:=!)]|\(\?<[=!]|\\.|\{[^}]*\}|\[[^\]]*\]|\?',b'~',b(pat))) if x.strip()][:3]
    w=[x.replace(b'~',b'') for x in w]; w=[x for x in w if x] or [b'ab']
    return [(w[0]+b' ',b''),(w[0]+w[-1]+b' ',b''),(w[0]+b'ab ',w[-1]),(w[-1]+b' ',b'!')]
def gr(arm,c,p,u,t):
    try: return [ins1(arm,c,p,u,t,n) for n in (4096,16384,65536)]
    except Exception as e: return None
if __name__=='__main__':
    c,A,B,N=sys.argv[1:4]+[int(sys.argv[4])]
    O=pickle.load(open(D+'mov.pkl','rb')); M=sorted([p for p,o in O.items() if o[(A,c)][0]==0 and o[(B,c)][0]==0 and o[(A,c)][1]!=o[(B,c)][1]],key=b); random.Random(4).shuffle(M); M=M[:N]
    with ThreadPool(4) as t:
        Q=t.map(lambda p:ans(B,c,p),M,2); ok=[q for q in Q if q.startswith('rc=0')]
        print(c,B,'answers: patterns',len(M),'ok',len(ok),'cells',sum(int(q.split()[1]) for q in ok),'hits',sum(int(q.split()[2]) for q in ok),'other',collections.Counter(q[:14] for q in Q if not q.startswith('rc=0')),[(p,q[:120]) for p,q in zip(M,Q) if q.startswith('rc=') and not q.startswith('rc=0')][:3],flush=True)
        def g(p):
            o=[]
            for u,s in units(p):
                x=gr(B,c,p,u,s)
                if x and x[2]>1 and x[2]>8*max(x[1],.01): o.append((p,u,s,x,gr(A,c,p,u,s)))
            return o
        G=[x for r in t.map(g,M,2) for x in r]; new=[x for x in G if x[4] and not x[4][2]>8*max(x[4][1],.01)]
        print('   growth: texts',4*len(M),'quadratic under',B,len(G),'of them new',len(new),new[:5],flush=True)
