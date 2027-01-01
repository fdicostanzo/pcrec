import json
X=['\\x%02x'%b for b in range(0x80,0x100)]
def alts(k): return '(?:'+'|'.join(X[i]+X[(i*7+1)%k] for i in range(k))+')?' if k else ''
o=[]
for k in (0,30,120):
    for n in range(100,2000,100): o.append('^(?:(a{%d})|[^\\n]{%d})(b*)%s-'%(n,n,alts(k)))
open('/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/ident/edge.jsonl','w').write(''.join(json.dumps(p)+'\n' for p in o))
