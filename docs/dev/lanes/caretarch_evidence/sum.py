"""sum.py FILE... -- ratios new/old of two.py's rows by engine and class; then the rows over 1.25 on the find-all of ordinary text."""
import sys
for f in sys.argv[1:]:
    rows=[l.rstrip("\n").split("\t") for l in open(f) if l.startswith("same")]; print("==",f.split("/")[-1])
    for eng in ("dfa","vm"):
        for cls in ("one","line","some","split"):
            r=[x for x in rows if x[1]==cls and x[3].startswith(eng+"/")]
            for nm,a in (("object",4),("find-all, text",6),("one call, text",8),("worst text",10),("match-here",12)):
                v=sorted(int(x[a+1])/max(1,int(x[a])) for x in r)
                if v: print("%s %-4s %3d %-15s median %.2f min %.3f max %.1f | under 0.95: %d, over 1.05: %d, over 4: %d"%(eng,cls,len(v),nm,v[len(v)//2],v[0],v[-1],sum(q<.95 for q in v),sum(q>1.05 for q in v),sum(q>4 for q in v)))
    for x in sorted(rows,key=lambda x:-int(x[7])/max(1,int(x[6]))):
        q=int(x[7])/max(1,int(x[6]))
        if x[1]!="one" and q>1.25: print("  %.2f %s %s"%(q,x[3],x[14][:110]))
