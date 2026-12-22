"""dense10.py: F18's witness: utf8 corpus patterns whose VM_RESEED flips to adaptive-dense with a table (the fixed threshold of RETRY's row reads ASCII masses 3.6 times lower). Cost over six texts, and byte mode's own stamp."""
import sys,re; X='/var/tmp/pcrec-pcrec/scratch/looklocdes2/'; sys.path.insert(0,X); sys.dont_write_bytecode=True
import tables as T, spanreg as G; from corp import *
from concurrent.futures import ThreadPoolExecutor
st=lambda c:(re.findall(rb'(?m)^#define RX_VM_RESEED +"(.*)"',c) or [b'-'])[0].decode()
def one(p):
    a=comp(S+'N/build/pcrec',CFG['utf8'],p,['-o','-'])
    if a[0] or b'RX_VM_RESEED' not in a[1]: return
    b=comp(S+'N/build/pcrec',CFG['uflat'],p,['-o','-'])
    if st(a[1])!=st(b[1]): return p,st(a[1]),st(b[1]),st(comp(S+'N/build/pcrec',CFG['byte'],p,['-o','-'])[1])
with ThreadPoolExecutor(3) as ex: r=[x for x in ex.map(one,corpus()) if x]
ts={k:v for k,v in G.texts().items() if k!='random'}; print(len(r))
for p,a,b,c in r:
    e,f=T.exe(p,'none'),T.exe(p,'b'); o=[]
    for t,s in ts.items():
        open(X+'t/d_'+t,'wb').write(s)
        try: x,y=T.cost(e[0],X+'t/d_'+t,len(s)),T.cost(f[0],X+'t/d_'+t,len(s)); o.append('%s x%.2f%s'%(t,y[0]/max(x[0],1e-9),'' if x[1]==y[1] else ' DIFF'))
        except RuntimeError as q: o.append(t+' err')
    print(p[:60],a,'->',b,'byte mode:',c,'searched',e[1][:2],f[1][:2],'; '.join(o))
