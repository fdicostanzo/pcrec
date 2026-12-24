# pool.py OUT NEW REF JOBS: generated families stepped over the size limits + growth's emitted-size, node and product cells; flag sets x positions
import sys,subprocess,time,json,os
sys.dont_write_bytecode=True
R=os.path.abspath(__file__+"/../../../../.."); sys.path.insert(0,R+"/tests/growth")
from concurrent.futures import ThreadPoolExecutor
out,new,ref=sys.argv[1:4]
U=["-e","utf8"]; P=[]
def fam(name,tmpl,ns,enc=()):
    for n in ns: P.append((name+"@%d"%n,tmpl.replace("N",str(n)),list(enc)))
import itertools
fam("words",r"(?:\p{L}{1,N} ){3}",(20,30,40,50,60,80,120),U)
fam("words2",r"(?:\p{L}{1,N} ){2}\p{Lu}",(20,40,60,80,120),U)
fam("run",r"\p{L}{1,N}@",(50,100,150,200,250,300,400),U)
fam("neg",r"[^\p{L}\p{N}]{1,N}x",(50,100,200,300),U)
fam("bnd",r"\b\p{L}{1,N}\b\p{P}",(20,40,80,160),U)
fam("cap",r"(\p{L}{1,N}) \p{Lu}",(20,40,80,160,300),U)
fam("multi",r"(?:\p{L}\p{N}\p{P}){1,N}",(20,40,60,80,120),U)
fam("scripts",r"(?:\p{Greek}|\p{Cyrillic}x|\p{Han}{2}){1,N}",(5,10,20,40),U)
fam("look",r"(?=\p{L}{1,N}x)\p{Lu}",(20,60,120,200),U)
fam("vmcls",r"(\p{L})(?:[^\p{Lu}]\1){N}",(20,60,120,240,480),U)
fam("vmcls2",r"(\p{L}|\p{N}+)(?:\p{Lu}\p{Ll}\1){N}",(20,60,120,240),U)
fam("bynest",r"(?:(?:(a|b)c{1,N}){N}){N}",(8,10,12,14,16,20,24,30))
fam("byalt",r"(?:(?:(foo|ba[rz])\d{2,N}x){N}\1){3}",(8,12,16,20,28,40))
fam("cnt3",r"(?:(?:(?:(a|bc|d[ef])){N}x){N}y){N}\1",(5,6,7,8,9,10,12))
fam("cnt5",r"(?:(?:(?:(?:(?:(ab|c)){N}){N}){N}){N}){N}",(2,3,4,5,6,7))
fam("dfaalt",r"(?:[a-z]+\d|x[^ ]y){N}z",(10,40,100,200,400,800))
fam("dfawin",r"a.{N}b",(6,8,10,11,12,13))
fam("dfawin2",r"[ab][^\n]{N}[cd]\d",(6,8,10,11,12))
fam("chain",r"(a)(?:\w+\d\1|[^x]y){N}",(20,60,100,140,200,300))
fam("lazy",r"(\w+?)(?:-\d{2,N}\1){N}",(8,16,24,32,48))
import run_growth as G
SZ={"PCREC_MAX_VM_EMIT_CODE_BYTES","PCREC_MAX_VM_NODES","PCREC_MAX_EMIT_BYTES","PCREC_MAX_VM_REPLICATION_PRODUCT"}
g=[c for c in G.build_cells(0,250) if c.limit in SZ and c.family!="depth"]
P+= [("G:"+c.id,c.pattern,[]) for c in g if len(c.pattern)<120000]
print("patterns",len(P),"growth",len(g),"growth kept",sum(p[0][:2]=="G:" for p in P),flush=True)
F=[[],["--engine=dfa"],["--engine=vm"],["-fprefilter"],["--unroll=8"],["-fno-size-term"],["-fno-prefilter"],["--size-cap=refuse"],["--no-captures"]]
import re
STAMPS=re.compile(rb'#define RX_(TUNE|ENGINE_SEL) .*\n')
def one(b,p,a,t):
    t0=time.time()
    try: r=subprocess.run([b,"-p","rx","--features=all","--tune=%d"%t,"-o","-"]+a+["--pattern",p],capture_output=True,timeout=300)
    except subprocess.TimeoutExpired: return ("timeout",300,"")
    dt=time.time()-t0
    if r.returncode: return ("R%d"%r.returncode,dt,r.stderr.decode("latin1").strip().split("\n")[-1][:260])
    import hashlib; return (hashlib.sha256(r.stdout).hexdigest()[:16],dt,"",hashlib.sha256(STAMPS.sub(b"",r.stdout)).hexdigest()[:16])
def cell(a):
    (n,p,e),f=a; return a,[[one(b,p,e+f,t) for t in (-2,-1,0,1,2)] for b in (new,ref)]
J=[(p,f) for p in P for f in (F if p[0][:2]!="G:" else F[:1]+F[7:8])]
n=0;t0=time.time()
with open(out,"w") as fo, ThreadPoolExecutor(int(sys.argv[4])) as ex:
    for ((nm,p,e),f),r in ex.map(cell,J):
        fo.write(json.dumps([nm,p[:200],e+f,r])+"\n"); fo.flush(); n+=1
        if n%100==0: print(n,int(time.time()-t0),flush=True)
print("DONE",n,int(time.time()-t0))
