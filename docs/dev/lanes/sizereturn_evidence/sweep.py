# sweep.py OUT NEWBIN REFBIN: every distinct corpus pattern, byte and utf8, five positions, both binaries
import sys,os,subprocess,hashlib,time,json
from concurrent.futures import ThreadPoolExecutor
R=os.path.abspath(__file__+"/../../../../.."); sys.path.insert(0,R+"/scripts"); sys.dont_write_bytecode=True
import emit_sweep as E
out,new,ref=sys.argv[1:4]
P=E.distinct_patterns(E.enumerate_corpus(new,R,60))
P=[p for p in P]
print("patterns",len(P),flush=True)
import re
STAMPS=re.compile(rb'#define RX_(TUNE|ENGINE_SEL) .*\n')
def one(b,p,enc,t):
    a=[b,"-p","rx","--features=all","--tune=%d"%t,"-o","-"]+(["-e","utf8"] if enc=="utf8" else [])+["--pattern",p]
    t0=time.time()
    try: r=subprocess.run(a,capture_output=True,timeout=300)
    except ValueError: return ("nul",0,"")
    except subprocess.TimeoutExpired: return ("timeout",300,"")
    dt=time.time()-t0
    if r.returncode: return ("R",dt,r.stderr.decode("latin1").strip().split("\n")[-1][:200])
    return (hashlib.sha256(r.stdout).hexdigest()[:16],dt,"",hashlib.sha256(STAMPS.sub(b"",r.stdout)).hexdigest()[:16])
def cell(a):
    p,enc=a; return a,[[one(b,p,enc,t) for t in (-2,-1,0,1,2)] for b in (new,ref)]
n=0; t0=time.time()
with open(out,"w") as f, ThreadPoolExecutor(3) as ex:
    for (p,enc),r in ex.map(cell,[(p,e) for p in P for e in ("byte","utf8")]):
        f.write(json.dumps([enc,repr(p),r])+"\n"); n+=1
        if n%1000==0: print(n,int(time.time()-t0),flush=True)
print("DONE",n,int(time.time()-t0))
