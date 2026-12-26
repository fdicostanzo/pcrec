"""handmade_table.py -- the largest ratio of each kind and the cells past the page, review r385's run beside the lane's (both in scratch)."""
import glob,collections
F="/var/tmp/pcrec-pcrec/scratch/caretua3fix/"; S="/var/tmp/pcrec-pcrec/scratch/crit-r385/"
for e in ("byte","utf8"):
    A=[l.rstrip("\n").split("\t") for l in open(S+"price.%s.tsv"%e) if not l.startswith("VOID")]; A=[x for x in A if x[1]=="new"]
    B=[l.rstrip("\n").split("\t") for f in glob.glob(F+"hp.%s.?.tsv"%e) for l in open(f) if not l.startswith("VOID")]
    print("==",e,"review: %d patterns %d cells; now: %d, %d"%(len({x[2] for x in A}),len(A),len({x[2] for x in B}),len(B)))
    for k in ("none","one","long","short","ord"):
        g=lambda X:max([(float(x[5]),x[2],x[3],x[4],x[6]) for x in X if x[8]==k]); print("  largest",k,"review",g(A)); print("               now   ",g(B))
    for n,X in (("review",A),("now",B)):
        o=sorted({(x[2],x[3],x[8]) for x in X if "OVER" in x[0]}); print("  over the page and a quarter,",n,len({p for p,_,_ in o}),"patterns:")
        if n=="now" : [print("     ",*[ "%s %s %s"%(x[5],x[4],x[6]) for x in X if (x[2],x[3],x[8])==q],q) for q in o]
    print("  grows with the length, now:",len({x[2] for x in B if "GROWS" in x[0]}))
