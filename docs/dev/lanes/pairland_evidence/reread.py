import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"/var/tmp/pcrec-pcrec/scratch/pairland/bin")
import cnt as c
S=c.S; T=[l.rstrip("\n").split("\t") for l in open("/home/pcrec/projects/pcrec/worktrees/pairfix/docs/dev/lanes/pairland_evidence/movers_counted.tsv") if l[0]!="#"]
seen=set()
for who,arm,l,f,_,cy,ins,*_ in T:
    if arm in("byte","utf8") and float(cy)>1.05 and float(ins)<1.05 and (arm,l,f) not in seen:
        seen.add((arm,l,f)); c.TAB=False; p=l.encode().decode("unicode_escape").encode("latin-1")
        X=[c.build(b,p,arm) for b in ("pcrec_new+--memfn=no-text-first","pcrec_new")]
        if X[0]==X[1]: continue
        R=[]
        for _ in range(3):
            (a,b,a2),eq=c.read([X[0],X[1],X[0]],c.FD+f,9); R.append((b[0]/a[0],a2[0]/a[0],a[2],b[2]))
        print("%-5s %-32s %-9s first %s | %s"%(arm,l[:32],f,cy,"  ".join("x%.3f (null %.3f) miss %.0f->%.0f"%r for r in R)),flush=True)
# crafted: the text holds the run at every hit and the front refuses
import os
os.makedirs(S+"/craft",exist_ok=True)
for p,u in ((rb"(?<![a-z])cat",b"xcat "),(rb"\bfoo",b"xfoo "),(rb"(?:(?<=b)|(?<=x))cd",b"cd "),(rb"[ab]/user",b"c/user "),(rb"[ab]/user/home/directory",b"c/user/home/directory "),(rb"(?<!x)abcdefghijklmnopqrstuvwxyz0123456789",b"xabcdefghijklmnopqrstuvwxyz0123456789 "),
            (rb"\bfoo",b"xfab "),(rb"[ab]/user",b"b/usex ")):
    f=S+"/craft/"+u.strip().decode().replace("/","_"); open(f,"wb").write(u*((1<<18)//len(u)))
    X=[c.build(b,p,"byte") for b in ("pcrec_new+--memfn=no-text-first","pcrec_new")]
    if X[0]==X[1]: print("crafted",p,"does not move"); continue
    (a,b,a2),eq=c.read([X[0],X[1],X[0]],f,9); print("crafted %-42s on %-22s cyc x%.3f (null %.3f) ins x%.3f"%(p.decode(),u.decode(),b[0]/a[0],a2[0]/a[0],b[1]/a[1]),flush=True)
