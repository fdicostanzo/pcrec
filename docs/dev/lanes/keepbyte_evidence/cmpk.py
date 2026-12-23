"""the built row (K) against keep_row.diff's build (P); the switch (KD) against main before the row (N), alone and with no-fd-pres-g1"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/keepbyte'); sys.dont_write_bytecode=True
from kb import *
import kb
g='--memfn=no-fd-pres-g1'
kb.ARM.update(NG=(BIN['N'],{},[g]),KDG=(BIN['K'],{},['--memfn=no-lone-byte,no-fd-pres-g1']),PG=(BIN['P'],{},[g]),KG=(BIN['K'],{},[g]))
s=lambda t:re.sub(rb'(?m)^.*(RX_MEMFN_OPTS|--memfn|MEMFN_DENY).*$',b'',t)
bad=0
for c in ('byte','utf8','ub','vm','ubvm','fpf','ubfpf','nohand'):
    for A,B in (('P','K'),('N','KD'),('PG','KG'),('NG','KDG')):
        L=C if c in('byte','utf8','ub') else C[::3]
        def d(p):
            a,k=comp(A,c,p),comp(B,c,p); return p if a[0]!=k[0] or a[0]==0 and s(a[1])!=s(k[1]) else None
        with ThreadPool(4) as t: r=[p for p in t.map(d,L,8) if p is not None]
        bad+=len(r); print(A,'->',B,c,'asked',len(L),'differ',len(r),r[:3],flush=True)
print('DONE bad',bad); sys.exit(bad!=0)
