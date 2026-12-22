"""row 8's estimate against the kit's own pick: for every mover by `holds`, is the position the emitted C searches inside the lookbehind? K is the size of the run's part before the start"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
s=open(D+'span5cost.py').read(); i=s.index("L=['(?<=key"); exec(s[i:s.index('EV=[')])
M=pickle.load(open(D+'mv.pkl','rb'))
for c in('byte','ub'):
    n=collections.Counter(); bad=[]
    for l,ms in(('corpus',M[c,'PK','SK']),('generated',movers('PK','SK',c,P)),('144',movers('PK','SK',c,G))):
        for p in ms:
            x=st(comp('SK',c,p))
            if x['row']!='holds': continue
            m=re.search(r'@(\d+)',x['run']); w=st(comp('PK',c,p)); pos=re.findall(r'\[[^\]]*\]|[0-9a-f]{2}',x['run'].split('@')[0]); old=re.findall(r'\[[^\]]*\]|[0-9a-f]{2}',w['run'].split('@')[0]) if '@' in w['run'] else []
            if not m: n[l,'no search position stamped']+=1; continue
            k=-int(x['hand']) if x['hand'].startswith('-') else len(pos)-len(old); ok=int(m[1])<k; n[l,ok]+=1
            if not ok: bad.append((p,x['run'],x['hand']))
    print(c,dict(n),bad[:5])
