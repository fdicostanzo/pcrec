import json,re,collections
O='/var/tmp/pcrec-pcrec/scratch/walkmend/job120b/prog/'
X=json.load(open(O+'pop.json')); L=open('/var/tmp/pcrec-pcrec/scratch/main-land/v120.txt').read().split('\n')
a=next(i for i,l in enumerate(L) if l.startswith('DEARER THAN MAIN')); b=next(i for i,l in enumerate(L) if l.startswith('DEARER THAN UNIT C'))
names=[(x,re.sub(r'\s',' ',json.dumps(x['k'][1] if isinstance(x['k'],list) else x['k'],ensure_ascii=False)[1:-1].replace('\\\\','\\'))) for x in X]
rows=[]
for l in L[a+1:b]:
    m=re.match(r'\s+(\w+)\s+(dfa|vm)\s+(.*?)main\s+([\d.]+) unit C\s+([\d.]+) final\s+([\d.]+)\s+wrong ([\d.]+) ([\d.]+) ([\d.]+)\s+(\(no row moved it\) )?(.*)$',l)
    if not m: continue
    k,e,c,mn,u,f,w0,w1,w2,nr,p=m.groups(); q=[x for x,n in names if n.startswith(p.strip()[:55]) and x['engine']==e]
    d=sorted({(x.get('different') or {}).get(k,-1) for x in q}); rows.append((k,nr and 'C' or 'row',float(mn),float(u),float(f),w0,w2,d[:4],p[:52]))
for r in rows: print('%-2s %-3s %8.0f %8.0f %8.0f  %s>%s  different %s  %s'%r)
