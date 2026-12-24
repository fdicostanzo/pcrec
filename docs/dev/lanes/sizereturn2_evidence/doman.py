import json,sys,collections
rows=[json.loads(l) for l in open(sys.argv[1]) if l!='"END"\n']
c=collections.Counter(); ex=collections.defaultdict(list)
for f,p,r in rows:
    if any(x is None for x in r): c["skip"]+=1; continue
    m,s,b,v,x=[q[0] for q in r]
    c["n"]+=1
    for nm,cond,d in (("size<min(m,b,x)",s<min(m,b,x),min(m,b,x)-s),("size<min-size",s<m,m-s),("speed<balanced",v<b,b-v),("max<all others",x<min(m,s,b,v),min(m,s,b,v)-x),("bal<min",b<m,m-b),("speed<min(m,b,x)",v<min(m,b,x),min(m,b,x)-v)):
        if cond: c[nm]+=1; ex[nm].append((d,f,p[:90],r))
print(c)
for k,v in ex.items():
    v.sort(key=lambda t:-t[0]); print(k,"max diff",v[0][0]); [print("   ",t) for t in v[:4]]
