import sys,os,subprocess,concurrent.futures as cf,collections
W="/home/pcrec/projects/pcrec/worktrees/onecause";S="/var/tmp/pcrec-pcrec/scratch/onecause"
sys.path.insert(0,W+"/scripts")
import emit_sweep
r=emit_sweep.enumerate_corpus(W+"/build/pcrec",W,30)
pats=r[0] if isinstance(r,tuple) else r
print(type(pats),len(pats),file=sys.stderr)
arms={"byte":[],"utf8":["-e","utf8"],"dfa":["--engine=dfa"],"refuse":["--size-cap=refuse"],"min":["--tune=min-size"],"nocap":["--no-captures"]}
def one(t):
    a,i,p=t
    log=f"{S}/logs/{a}.{i%16}"
    e=dict(os.environ,PART_LOG=log)
    try: q=subprocess.run([S+"/pcrec-w","-p","rx","--features","all",*arms[a],"-o","-","--pattern",p],env=e,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=60)
    except Exception as x: return a,"EXC "+type(x).__name__
    return a,q.returncode
os.makedirs(S+"/logs",exist_ok=True)
ps=[p if isinstance(p,(str,bytes)) else p[-1] for p in pats]
c=collections.Counter()
with cf.ThreadPoolExecutor(3) as ex:
    for x in ex.map(one,[(a,i,p) for a in arms for i,p in enumerate(ps)]): c[x]+=1
print(c)
