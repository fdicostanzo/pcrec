"""movers.py OUT.tsv -- every corpus pattern whose C differs from A's, counted: A arm lists come from the census files"""
import sys, math
sys.dont_write_bytecode=True; sys.path.insert(0,"/var/tmp/pcrec-pcrec/scratch/pairland/bin")
import cnt as c
S=c.S; FILES="english csource apache synthlog json keyvalue randprint".split()
def lst(*fs):
    d={}
    for f in fs:
        for l in open(S+"/"+f):
            a,p,*_=l.split("\t"); d.setdefault(a.split("+")[0],set()).add(p)
    return d
MAIN=lst("m_order.tsv","m_price.tsv"); PAIR=lst("m_pair.tsv","m_order.tsv"); PAIR.setdefault("byte",set())
o=open(sys.argv[1],"w"); o.write("# against\tarm\tpattern\ttext\tcycles before\tcycles after/before\tinstructions after/before\twrong guesses before\tafter\n")
for who,base,L in (("main","pcrec_main",MAIN),("pair","pcrec_pair",PAIR)):
    for arm,ps in sorted(L.items()):
        R=[]; vm=["--engine=vm"]*arm.endswith("vm")
        enc="utf8" if arm.startswith("u") else "byte"; tab=arm.startswith("u8flat")
        if enc=="utf8" and not tab: c.TAB=False
        else: c.TAB=True
        for l in sorted(ps):
            p=l.encode().decode("unicode_escape").encode("latin-1"); X=[c.build("+".join([b]+vm),p,enc) for b in (base,"pcrec_new")]
            if X[0]==X[1] or None in X: continue
            for f in FILES:
                (a,b),eq=c.read(X,c.FD+f); assert eq,(l,f)
                R.append((l,f,b[0]/a[0],b[1]/a[1])); o.write("%s\t%s\t%s\t%s\t%.0f\t%.3f\t%.3f\t%.0f\t%.0f\n"%(who,arm,l,f,a[0],b[0]/a[0],b[1]/a[1],a[2],b[2])); o.flush()
        g=lambda i:math.exp(sum(math.log(r[i]) for r in R)/len(R)) if R else 1
        print("%s %-9s patterns %d cells %d cycles mean x%.3f, over 1.05 %d, under %d; instructions mean x%.3f, over 1.05 %d"%(who,arm,len({r[0] for r in R}),len(R),g(2),sum(r[2]>1.05 for r in R),sum(r[2]<1/1.05 for r in R),g(3),sum(r[3]>1.05 for r in R)),flush=True)
        for r in sorted(R,key=lambda r:-r[2])[:6]:
            if max(r[2:])>1.05: print("     %s %s cyc x%.2f ins x%.2f"%r)
