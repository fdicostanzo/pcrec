"""cnt.py A_SPEC B_SPEC ENC PATTERNFILE [FILES] -- counters (user mode, one core, interleaved, medians of 5) of one find-all pass. SPEC = binary[+opt...]. PATTERNFILE: unicode_escape lines."""
import sys, os, subprocess, hashlib, statistics
sys.dont_write_bytecode=True
W="/home/pcrec/projects/pcrec/worktrees/pairfix"; S="/var/tmp/pcrec-pcrec/scratch/pairland"; FD="/var/tmp/pcrec-pcrec/scratch/pairwhy/work/files/"
sys.path.insert(0,W+"/docs/dev/lanes/keepbyte_evidence")
import keep_timing as K
TAB=True
EV="cycles:u,instructions:u,branch-misses:u"
def build(spec,pat,enc):
    b,*o=spec.split("+"); a=[S+"/"+b if "/" not in b else b,"-p","rx","--features","all","-e",enc]+(["-I",S,"--analysis","u8flat"] if enc=="utf8" and TAB else [])+o
    r=subprocess.run(a+["-o","-",b"--pattern",pat],capture_output=True)
    if r.returncode: return None
    d=S+"/b/"+hashlib.sha256(r.stdout+K.DRV.encode()).hexdigest()[:20]
    if not os.path.exists(d+"/x"):
        os.makedirs(d,exist_ok=True); open(d+"/m.c","w").write(K.DRV); subprocess.run(a+["-o",d+"/rx.c",b"--pattern",pat],check=True)
        subprocess.run(["gcc","-O2","-w","-I"+d,d+"/m.c","-o",d+"/x"],check=True)
    return d+"/x"
def run(x,f,n):
    r=subprocess.run(["taskset","-c","7","perf","stat","-x,","-e",EV,x,f,str(n)],capture_output=True,text=True,check=True)
    v=[float(l.split(",")[0])/(n+1) for l in r.stderr.split("\n") if l.count(",")>4]; return v, r.stdout.split()[1]
def read(X,f,k=5):
    ns=[max(3,min(400,int(8/max(K.one(x,f,3)[0],1e-4)))) for x in X]; G=[[] for _ in X]; an=set()
    for i in range(k):
        for j in (range(len(X)) if i%2==0 else reversed(range(len(X)))): v,a=run(X[j],f,ns[j]); G[j].append(v); an.add(a)
    return [[statistics.median(q) for q in zip(*g)] for g in G], len(an)==1
if __name__=="__main__":
    A,B,enc,pf=sys.argv[1:5]; fs=sys.argv[5:] or ["english","csource","apache"]
    for l in open(pf):
        l=l.rstrip("\n"); p=l.encode().decode("unicode_escape").encode("latin-1"); X=[build(s,p,enc) for s in (A,B)]
        if None in X: print(l,"REFUSED"); continue
        if X[0]==X[1]: print(l,"same C"); continue
        for f in fs:
            (a,b),eq=read(X,FD+f); print("%-34s %-8s cyc %10.0f x%.3f  ins x%.3f  miss %6.0f -> %6.0f %s"%(l[:34],f,a[0],b[0]/a[0],b[1]/a[1],a[2],b[2],"" if eq else "ANSWERS DIFFER"),flush=True)
