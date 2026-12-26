import sys,statistics as S
L=sys.argv[1]
rd=lambda f:{l.rstrip("\n").split("\t")[-1]:l.rstrip("\n").split("\t") for l in open(f,encoding="latin1") if l[0]!="#"}
f=lambda x,y:float(y)/max(1,float(x))
for e in ("byte","utf8"):
    P=rd(L+"/caretdesign3_evidence/results/price54_%s.tsv"%e); a=rd(L+"/caretua3_evidence/results/price_%s.tsv"%e); b=rd(L+"/caretua3fix_evidence/results/price_%s.tsv"%e)
    print(e,len(P),"in a",len(set(P)&set(a)),"in b",len(set(P)&set(b)))
    for n,g in (("largest8K",lambda x:float(x[1])),("256K",lambda x:float(x[3])),("ordinary",lambda x:f(x[5],x[6])),("call",lambda x:f(x[7],x[8])),("object",lambda x:f(x[9],x[10])),("match-here",lambda x:f(x[11],x[12]))):
        print("  %-10s"%n,*["%s med %.2f max %.2f"%(t,S.median(v),max(v)) for t,v in (("page",[g(P[p]) for p in P]),("ua3",[g(a[p]) for p in P if p in a]),("now",[g(b[p]) for p in P if p in b]))], "over1.21:",sum(g(b[p])>1.21 for p in P if p in b),"worse than page>2%:",[(p[:40],"%.2f->%.2f"%(g(P[p]),g(b[p]))) for p in P if p in b and g(b[p])>1.02*g(P[p])+.004][:9])
