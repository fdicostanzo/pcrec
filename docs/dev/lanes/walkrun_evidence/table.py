import json,sys,collections
R=json.load(open(sys.argv[1])); names=list(R[0]['res'])
size=sys.argv[2] if len(sys.argv)>2 else '65536'
keys=[k for k in dict.fromkeys(x for r in R for x in r['texts']) if k.endswith('/'+size)]
print('%-20s'%'text', *['%-26s'%n for n in names[1:]])
for k in keys:
    row=[]
    for n in names[1:]:
        v=sorted(r['res'][n][i][2]/r['res'][names[0]][i][2] for r in R for i,x in enumerate(r['texts']) if x==k)
        row.append('%5.2f %5.2f %6.2f %3d/%d'%(v[0],v[len(v)//2],v[-1],sum(x>1.05 for x in v),len(v)))
    print('%-20s'%k,*['%-26s'%x for x in row])
