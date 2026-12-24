import json,collections,sys
S="/var/tmp/pcrec-pcrec/scratch/sizereturn2/"
src=open(S+"sweep2.py").read().split("part,parts=")[0].replace("P=sys.argv[1]; out=open(sys.argv[2],'w'); seed=int(sys.argv[3]) if len(sys.argv)>3 else 1","seed=1;P='x'")
g={}; exec(src,g); J=g["jobs"]
def n(i): return sum(json.loads(l)["kind"] in("thr","skip") for l in open(S+"sw%d.out"%i))
a,b,c=n(0),n(1),n(2); cov={2*i for i in range(a)}|{2*i+1 for i in range(b)}|{len(J)-1-i for i in range(c)}
print("covered",len(cov&set(range(len(J)))),"of",len(J))
k=collections.Counter(); seen={}; sec=collections.Counter()
for i in (0,1,2):
    for l in open(S+"sw%d.out"%i):
        x=json.loads(l)
        if x["kind"]=="END": continue
        key=(x.get("t",x.get("p")),x.get("n"),tuple(x["f"]),x["kind"])
        if key in seen: continue
        seen[key]=1; k[x["kind"]]+=1
        for s in x.get("second",[]): sec[s]+=1
        if x["kind"] in("UNEVEN","odd"): print(str(x)[:500])
        if x.get("acc") and any(x["second"]): k["rows a later run saved"]+=1
print(k,sec)
