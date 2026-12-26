import sys,re
J,R=sys.argv[1:]
def rd(f):
    d={}
    for l in open(f,encoding="utf8",errors="replace"):
        c=l.rstrip("\n").split("\t")
        if l[0]==" " or len(c)<6: continue
        d[c[1]]=(float(re.search(r"worst ([\d.]+)",c[4])[1]),c[4],c[5])
    return d
for n in ("loss_byte","loss_utf8","loss_fixed_byte","loss_fixed_utf8"):
    a,b=rd(J+"/"+n+".tsv"),rd(R+"/"+n+".tsv"); w=[(b[p][0]/a[p][0],p,a[p],b[p]) for p in b if p in a]
    w.sort(key=lambda x:-x[0]); print(n,len(a),len(b),"max of the gone",max([a[p][0] for p in set(a)-set(b)] or [0]),"worse >2%:",sum(x[0]>1.02 for x in w),"better:",sum(x[0]<.98 for x in w))
    for x in w[:4]+w[-3:]: print("   %.3f"%x[0],x[1],x[2][1],"|",x[2][2],"->",x[3][1],"|",x[3][2])
