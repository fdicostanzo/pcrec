# an.py FILE N: reads the JSON lines of sweep.py or pool.py; N uneven rows are listed
import sys,json,collections
rows=[json.loads(l) for l in open(sys.argv[1])]
R=lambda c:c[0][0]=="R" and not c[0][1:2].isalpha() or c[0] in("nul","timeout")
print("rows",len(rows))
for nm,k in(("ref",1),("new",0)):
    un=[r for r in rows if len({R(c) for c in r[-1][k]})>1]
    print(nm,"uneven",len(un),"refused at all",sum(all(R(c) for c in r[-1][k]) for r in rows))
    for r in un[:int(sys.argv[2])]: print("   ",r[0],r[1][:60],r[2] if len(r)>3 else "","".join("R" if R(c) else "." for c in r[-1][k]), next(c[2] for c in r[-1][k] if R(c))[:90])
mv=[r for r in rows if any(not R(b) and a[0]!=b[0] for a,b in zip(*r[-1]))]
print("accepted before and bytes/verdict moved:",len(mv),[ (r[0],r[1][:50]) for r in mv[:5]])
txt=[r for r in rows if any(R(a) and R(b) and a[2]!=b[2] for a,b in zip(*r[-1]))]
print("refusal text moved:",len(txt),[ (r[0],[x[2] for x in r[-1][0]][:2],[x[2] for x in r[-1][1]][:2]) for r in txt[:3]])
gain=[r for r in rows if any(not R(a) and R(b) for a,b in zip(*r[-1]))]
print("newly compiling rows",len(gain),"; min-size's bytes but for RX_TUNE and RX_ENGINE_SEL:",sum(all(a[3]==r[-1][0][0][3] for a,b in zip(*r[-1]) if not R(a) and R(b)) for r in gain))
sl=[]
for r in rows:
    for t,(a,b) in enumerate(zip(*r[-1])):
        if R(b): sl.append((a[1],b[1],t-2,r[0],r[1][:60],R(a)))
sl.sort(reverse=True)
for x in sl[:6]: print("  slow refused: new %.2fs ref %.2fs tune %d %s %s stillrefused=%s"%x)
al=collections.Counter()
for r in rows:
  for a,b in zip(*r[-1]):
    al[(R(b),R(a))]+=1
print(al)
