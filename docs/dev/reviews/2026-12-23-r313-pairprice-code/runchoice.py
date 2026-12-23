# two runs of equal information apart by .* : SUBJECT (run choice priced) vs X4 (run choice at the summed rate, all else priced)
import subprocess,random,re,os,hashlib,math,sys
R="/var/tmp/pcrec-pcrec/scratch/crit-pairprice"; S=R+"/subject/build/pcrec"; X=R+"/plants/X4-run-choice-unpriced/pcrec"
src=open(R+"/pk").read(); DRV=re.search(r"DRV = r'''(.*?)'''",src,re.S)[1]
words=sorted({w for w in re.findall(r"[a-z]{3,6}",open(R+"/files/english").read())})
q=random.Random(313); W=R+"/verify/rc"; os.makedirs(W,exist_ok=True)
def c(b,p): r=subprocess.run([b,"-p","rx","--features","all","-o","-","--pattern",p],capture_output=True); return r.stdout if r.returncode==0 else None
def ex(b,p,s):
    d=W+"/"+hashlib.sha256(s).hexdigest()[:16]
    if not os.path.exists(d+"/x"):
        os.makedirs(d,exist_ok=True); subprocess.run([b,"-p","rx","--features","all","-o",d+"/rx.c","--pattern",p],check=True); open(d+"/m.c","w").write(DRV); subprocess.run(["gcc","-O2","-w","-I"+d,d+"/m.c","-o",d+"/x"],check=True)
    return d+"/x"
def ins(x,f): 
    k=[int(subprocess.run(["perf","stat","-e","instructions:u","-x,","taskset","-c","7",x,"c",f,str(z)],capture_output=True,text=True).stderr.split(",")[0]) for z in (1,3)]; return (k[1]-k[0])/2
def ci(w,k): return "(?i:%s)%s"%(w[:k],w[k:]) if q.random()<.5 else "%s(?i:%s)"%(w[:-k],w[-k:])
drawn=moved=0; L=[]; ho=0
while drawn<600 and moved<30:
    n=q.randrange(3,6); a,b=[q.choice([w for w in words if len(w)==n]) for _ in 2*[0]]; k=q.randrange(1,n)
    p=ci(a,k)+q.choice([".*","[^\\n]*"," +"])+ci(b,k); drawn+=1; s,x=c(S,p),c(X,p)
    if s is None or x is None or s==x: continue
    moved+=1; h=[re.search(rb'REQ_HANDOFF "(.*?)"',z)[1].decode() for z in (s,x)]; ho+= h[0]!=h[1]
    r=[ins(ex(S,p,s),R+"/files/"+f)/ins(ex(X,p,x),R+"/files/"+f) for f in ("english","csource","apache","json","synthlog","keyvalue")]; L+=r
    print(p,h,["%.2f"%z for z in r],flush=True)
if L: print("drawn",drawn,"moved",moved,"handoff differs",ho,"cells",len(L),"priced/unpriced mean x%.3f"%math.exp(sum(map(math.log,L))/len(L)),"slower",sum(z>1.05 for z in L),"faster",sum(z<.95 for z in L),"worst x%.2f best x%.2f"%(max(L),min(L)))
