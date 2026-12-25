"""in how many artifacts does the forward loop load its class table's address again for every byte? (a leaq of the table inside the
smallest backward-jump range that also reads the next-state table)"""
import subprocess,sys,re,os,tempfile
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; T=tempfile.mkdtemp(dir=S+"/tt")
def hot(c,k):
    f=T+"/%s.c"%k; open(f,"w",encoding="latin1").write(c)
    a=subprocess.run(["gcc","-O2","-w","-I",T,"-S","-o","-",f],capture_output=True,text=True,errors="replace").stdout
    m=re.search(r"^rx__search:(.*?)\.size\trx__search",a,re.S|re.M)
    if not m: return None
    L=m[1].split("\n"); at={l[:-1]:i for i,l in enumerate(L) if re.match(r"\.L\d+:$",l)}; best=None
    for i,l in enumerate(L):
        j=re.match(r"\tj\w+\t(\.L\d+)$",l)
        if j and at.get(j[1],i)<i:
            b=L[at[j[1]]:i+1]; t="\n".join(b)
            if re.search(r"\tmovz\w+\t\(%\w+,%\w+,?2?\), %\w+",t) and "addq\t$1" in t and (best is None or len(b)<len(best)): best=b
    return best is not None and any("rx_forward_byte_class" in x and "leaq" in x for x in best)
def one(a):
    i,(p,e)=a; r=[]
    for b in("none","new"):
        f=T+"/%d%s.c"%(i,b); q=subprocess.run([S+"/bin/"+b,"-p","rx","--features","all","-fno-comments","-e",e,"-o",f,"--pattern",p.encode("latin1")],capture_output=True)
        if q.returncode or 'DFA_START "reverse-pass"' not in open(f,encoding="latin1").read(): return None
        r.append(hot(open(f,encoding="latin1").read(),"%d%s"%(i,b)))
    return r
for name,ps in(("moved byte",[(l.rstrip("\n").split("\t")[-1],"byte") for l in open(S+"/drill_byte.tsv",encoding="latin1")]),("moved utf8",[(l.rstrip("\n").split("\t")[-1],"utf8") for l in open(S+"/drill_utf8.tsv",encoding="latin1")])):
    R=[r for r in ThreadPoolExecutor(3).map(one,enumerate(ps)) if r]
    print(name,len(R),"today",sum(bool(r[0]) for r in R),"built",sum(bool(r[1]) for r in R),"both",sum(bool(r[0] and r[1]) for r in R))
