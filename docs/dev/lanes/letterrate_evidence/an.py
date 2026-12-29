import json,collections
R=[json.loads(l) for l in open('/var/tmp/pcrec-pcrec/scratch/letterrate/census.jsonl')]
C=collections.Counter
for mode in ('default','nc'):
    for enc in ('byte','utf8'):
        x=[r for r in R if r['mode']==mode and r['enc']==enc]
        ok=[r for r in x if r['base'] and r['base']['rc']==0]
        ref=[r for r in x if r.get('base') and (r['base'].get('why') or '').startswith('next-landmark')]
        print('\n==',mode,enc,'compiled',len(ok),'of',len(x),'walk asked',sum(1 for r in x if r['base'] and r['base'].get('why')),'refused by next-landmark',len(ref))
        print(' detail',C(r['base']['why'] for r in ref))
        p=[r['pass'] for r in ref if r.get('pass')]
        print(' with row passed: why',C((r['base']['why'].split('/')[1],q['why']) for r,q in zip(ref,p)))
        mov=[r for r in ref if r.get('pass') and r['pass'].get('scan')=='landmark-walk']
        print(' emitted walk',len(mov),C(r['base']['why'].split('/')[1] for r in mov),C(r['src'][0] for r in mov))
        rc=[r for r in ref if r.get('pass') and r['pass']['rc']!=r['base']['rc']]
        print(' rc differs',len(rc),[r['pat'] for r in rc][:5])
        # ratios
        rat=[]
        for r in mov:
            q=r['pass'];cf=q['cf']
            today=int(cf[1]);h=q['h']
            rat.append((today/max(h,0.5),today,h,cf[0],r))
        rat.sort(key=lambda t:-t[0])
        b=C()
        for t in rat: b['>=4' if t[0]>=4 else '2-4' if t[0]>=2 else '1.2-2' if t[0]>=1.2 else '0.8-1.2' if t[0]>0.8 else '<=0.8']+=1
        print(' ratio today/new',dict(b))
        d=collections.defaultdict(C)
        for t in rat: d[t[3]]['better>1.2' if t[0]>=1.2 else 'same' if t[0]>0.8 else 'worse']+=1
        print(' by detail',dict(d))

print('\n-- rate present', C((r['enc'],r['pass']['cf'][3]) for r in R if r.get('pass') and r['pass'].get('cf')))
for mode in ('nc',):
  for enc in ('byte','utf8'):
    mov=[r for r in R if r['mode']==mode and r['enc']==enc and r.get('pass') and r['pass'].get('scan')=='landmark-walk']
    z=sorted(mov,key=lambda r:-int(r['pass']['cf'][1])/max(r['pass']['h'],.5))
    for r in z[:35]+z[-8:]:
        q=r['pass'];cf=q['cf']
        print(enc,'%.1f'%(int(cf[1])/max(q['h'],.5)),cf[0],'today=%s byte=%s h=%d'%(cf[1],cf[2],q['h']),r['src'][0],repr(r['pat'])[:80])
