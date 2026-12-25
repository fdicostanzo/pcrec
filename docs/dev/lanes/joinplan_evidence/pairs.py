import json,subprocess,collections as C
R=[json.loads(l) for l in open('/var/tmp/pcrec-pcrec/scratch/joinplan/full.jsonl')]
A=[r for r in R if r['paths']]
def k(e):
    for a,b in(('presence links','test/kit'),('sets RE-SEED','reseed/next'),('ahead of the','test/backward or window search'),('slot FINISH','finish'),('CANDORACLE','one-byte'),('','other')):
        if a in e:return a and b or e[:90]
pats=C.defaultdict(set);n=C.Counter();single=C.defaultdict(C.Counter)
for r in A:
    for b,x in r['paths']:
        if x['rc'] and 'verify-at' not in b:
            t=k(x.get('err',''));n[t]+=1;pats[t].add(r['i'])
            if len(b)<=2:single[t][','.join(b)]+=1
for t,v in n.most_common(12):print(v,len(pats[t]),t,single[t].most_common(4))
print('patterns with one, match-here choice left alone:',len(set().union(*pats.values())))
