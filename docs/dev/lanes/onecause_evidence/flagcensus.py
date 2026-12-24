# every on/off axis spelling x every corpus pattern whose walk compiles a part
import sys,os,subprocess,glob,re,collections,concurrent.futures as cf
W="/home/pcrec/projects/pcrec/worktrees/onecause";S="/var/tmp/pcrec-pcrec/scratch/onecause"
BIN,OUT=sys.argv[1:3]
sys.path.insert(0,W+"/scripts")
import emit_sweep
ps=[p[-1] for p in emit_sweep.enumerate_corpus(W+"/build/pcrec",W,30)]
ps=list(dict.fromkeys(ps))
os.makedirs(OUT,exist_ok=True)
def comp(args,p,log):
    e=dict(os.environ,PART_LOG=log)
    try: return subprocess.run([BIN,"-p","rx","--features","all",*args,"-o","-","--pattern",p],env=e,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
    except Exception as x: return None
def reach(ip):
    i,p=ip; log=f"{OUT}/reach.{i}"; comp([],p,log); a=os.path.exists(log)
    if not a: comp(["-e","utf8"],p,log); a=os.path.exists(log)
    return p if a else None
with cf.ThreadPoolExecutor(3) as ex: rp=[p for p in ex.map(reach,enumerate(ps)) if p]
h=subprocess.run([W+"/build/pcrec","--list-axes"],capture_output=True,text=True).stdout
flags=sorted(set(re.findall(r"(?<![\w-])(-f[a-z][a-z0-9=-]*[a-z0-9]|--no-captures|--tune=[a-z-]+)",h)))
flags=[f for f in flags if subprocess.run([W+"/build/pcrec","-p","rx",f,"-o","-","--pattern","ab"],capture_output=True).returncode==0]
flags+=["--tune=min-size","--tune=max-speed","--no-captures","--size-cap=refuse","--engine=dfa"]
print(len(ps),"distinct;",len(rp),"reach a part;",len(flags),"flags",flags)
arms=[(e,f) for e in ([],["-e","utf8"]) for f in dict.fromkeys(flags)]
def one(t):
    n,(e,f),p=t; r=comp(e+[f],p,f"{OUT}/arm.{n}"); return r.returncode if r else "TIMEOUT"
c=collections.Counter()
with cf.ThreadPoolExecutor(3) as ex:
    for x in ex.map(one,[(n,a,p) for n,a in enumerate(arms) for p in rp]): c[x]+=1
print(c)
