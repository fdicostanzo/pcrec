# nodes.py PCREC-WITH-COUNTS: does any position change a program's counts at one unroll factor?
import sys,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
R="/home/pcrec/projects/pcrec/worktrees/sizereturn2"; sys.path[:0]=[R+"/scripts",R+"/tests/growth"]; sys.dont_write_bytecode=True
import emit_sweep as E, run_growth as G
b=sys.argv[1]
P=[(p,f) for p in E.distinct_patterns(E.enumerate_corpus(b,R,60))[::3] for f in (["--engine=vm"],["--engine=vm","-e","utf8"])]
P+=[(t.replace("N",str(n)),["-e","utf8"]) for t,ns in ((r"(?:\p{L}{1,N} ){3}",(4,20,50)),(r"(\p{L})(?:[^\p{Lu}]\1){N}",(20,120)),(r"(?:(?:(a|b)c{1,N}){N}){N}",(8,14,20)),(r"(?:(?:(?:(a|bc|d[ef])){N}x){N}y){N}\1",(5,8,12)),(r"(a)(?:\w+\d\1|[^x]y){N}",(20,140,300))) for n in ns]
P+=[(c.pattern,[]) for c in G.build_cells(0,250) if len(c.pattern)<100000 and c.family in("spine","memory")]
def one(a):
    p,f=a; by=collections.defaultdict(set)
    for t in range(-2,3):
        try: r=subprocess.run(["nice",b,"-p","rx","--features=all","--size-cap=refuse","--tune=%d"%t,"-o","-"]+f+["--pattern",p],capture_output=True,timeout=300)
        except (ValueError,subprocess.TimeoutExpired): return p,f,None
        for l in set(x for x in r.stderr.decode("latin1").splitlines() if x.startswith("NODES")):
            q=l.split(); by[q[1]].add(" ".join(q[2:]))
    return p,f,by
n=m=0; bad=[]
with ThreadPoolExecutor(3) as ex:
    for p,f,by in ex.map(one,P):
        if not by: continue
        n+=1; m+=len(by)
        if any(len(v)>1 for v in by.values()): bad.append((p[:80],f,dict(by)))
print("programs",n,"factor cells",m,"moved",len(bad)); [print(x) for x in bad[:8]]
