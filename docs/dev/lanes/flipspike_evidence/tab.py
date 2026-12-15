import sys, collections, json
M='/var/tmp/pcrec-pcrec/scratch/fliploss1/'
U=json.load(open(M+'U.json'))
rows=[l.rstrip('\n').split('\t') for l in open(sys.argv[1])]
T=collections.OrderedDict()
for h,nm,v,i,c,cv,ok,*_ in rows: T.setdefault((h,nm),{})[v]=(int(i),int(c),ok)
vs=sys.argv[2].split(',')
print('%-10s %-26s %-5s %9s %6s | %s'%('h','pattern','subj','a.cyc','a/d', '  '.join('%-13s'%v for v in vs)))
for (h,nm),d in T.items():
    a=d['a']; dd=d['d']
    pat=U.get(h,{}).get('pat',h)[:26]
    cells=[]
    for v in vs:
        if v not in d: cells.append('%-13s'%'-'); continue
        x=d[v]
        r=x[1]/dd[1]  # cycles vs deny
        rec=(a[1]-x[1])/(a[1]-dd[1]) if a[1]>dd[1]*1.05 else None
        cells.append('%-13s'%('x%.2f%s%s'%(r,'' if rec is None else ' r%d%%'%round(100*rec),'' if x[2]=='same' else '!')))
    print('%-10s %-26s %-5s %9d %6.2f | %s'%(h,pat,nm,a[1],a[1]/dd[1],'  '.join(cells)))
