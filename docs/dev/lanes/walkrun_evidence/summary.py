import json,sys
R=json.load(open(sys.argv[1])); names=list(R[0]['res'])[1:]
for lo,hi,lab in ((0,1023,'<1K'),(1024,1<<30,'>=1K')):
  for n in names:
    L=[]
    for r in R:
        for i,x in enumerate(r['texts']):
            a=r['res']['main'][i]
            if lo<=a[1]<=hi: L.append((r['res'][n][i][2]/a[2],x,r['enc'],r['pat'],a[2],r['res'][n][i][2]))
    L.sort(reverse=True)
    print(lab,n,'cells',len(L),'gain>1.5x',sum(l[0]<.67 for l in L),'loss>5%',sum(l[0]>1.05 for l in L),'>1.5',sum(l[0]>1.5 for l in L),'worst %.2f %s %s %s %d->%d'%L[0])
for p in ('a+xyz','[a-z]+@[^;]*xyz','a+b.*zz','[a-z]+#[^#]*##'):
    for r in R:
        if r['pat']==p:
            for t in ('byte-rep0','run-absent','byte-paid1','byte-paid0','near-lm','dense','words','prose'):
                k=t+'/65536'
                if k in r['texts']:
                    i=r['texts'].index(k); print('  ',r['enc'],p,t,*[r['res'][n][i][2] for n in ['main']+names])
