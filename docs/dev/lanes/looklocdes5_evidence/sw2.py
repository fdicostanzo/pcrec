"""the new switch, alone and with no-fd-pres-g1, against the tree without any of these units (rev 3's prototype binary with every lever off)"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
import lab5
g='--memfn=no-fd-pres-g1'
lab5.ARM.update(T0=(R+'bin/PG',{'PROTO_DENY':'1'},[]),T0G=(R+'bin/PG',{'PROTO_DENY':'1'},[g]),NG=(S,{'PROTO_DENY':'1'},['--memfn=no-lone-byte,no-fd-pres-g1']))
s=lambda t:re.sub(rb'(?m)^.*(RX_MEMFN_OPTS|--memfn|MEMFN_DENY).*$',b'',t)
import difflib; one=0
for c in('byte','utf8','ub','vm','fpf','nohand'):
    for A,B in(('T0','N'),('T0G','NG')):
        L=C if c in('byte','utf8','ub') else C[::3]
        def d(p): a,k=comp(A,c,p),comp(B,c,p); return p if a[0]!=k[0] or a[0]==0 and s(a[1])!=s(k[1]) else None
        with ThreadPool(4) as t: r=[p for p in t.map(d,L,8) if p is not None]
        print('switch' if A=='T0' else 'switch and no-fd-pres-g1',c,'asked',len(L),'differ from the tree without the row',len(r),r[:3],flush=True)
        if r and not one: one=1; print('\n'.join(list(difflib.unified_diff(comp(A,c,r[0])[1].decode('latin1').split('\n'),comp(B,c,r[0])[1].decode('latin1').split('\n'),lineterm='',n=0))[2:10]))
