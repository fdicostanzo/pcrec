# dom.py PCREC OUT JOBS EVERY: emitted sizes at five positions, stamps' own tokens taken out
import sys,os,subprocess,re,json,random
from concurrent.futures import ThreadPoolExecutor
R="/home/pcrec/projects/pcrec/worktrees/sizereturn2"; sys.path.insert(0,R+"/scripts"); sys.dont_write_bytecode=True
import emit_sweep as E
b,out,jobs,every=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
P=[p for p in E.distinct_patterns(E.enumerate_corpus(b,R,60))][::every]
ST=re.compile(rb'#define RX_(TUNE|ENGINE_SEL) .*\n')
def one(p,f,t):
    try: r=subprocess.run(["nice",b,"-p","rx","--features=all","--tune=%d"%t,"-o","-"]+f+["--pattern",p],capture_output=True,timeout=300)
    except (ValueError,subprocess.TimeoutExpired): return None
    if r.returncode or b"built at" in r.stderr: return None
    s=ST.sub(b"",r.stdout); k=re.search(rb'RX_VM_ENTRY_SHAPE "(\w+)"',s); pm=re.search(rb'(?:RX_DFA_TABLE|RX_DFA_PREFILTER\w*TABLE\w*) "([\w-]+)"',s)
    return [len(s),k.group(1).decode() if k else "",pm.group(1).decode() if pm else "",int((re.search(rb'RX_UNROLL_K (\d+)',s) or [0,b"0"])[1])]
F=[[],["-e","utf8"],["-e","utf8","--engine=vm"]]
def job(a):
    p,f=a; return [f,repr(p)[:200],[one(p,f,t) for t in range(-2,3)]]
with open(out,"w") as o, ThreadPoolExecutor(jobs) as ex:
    for r in ex.map(job,[(p,f) for p in P for f in F]): o.write(json.dumps(r)+"\n")
    o.write('"END"\n')
