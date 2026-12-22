import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
M={}
for c in ('byte','ub','utf8','vm','ubvm','nohand','fpf'):
    for A,B in (('PK','SK'),('SK','S4'),('OLD','SK'),('N','K')) if c in('byte','ub') else (('PK','SK'),('N','K')) if c=='utf8' else (('PK','SK'),):
        L=C if c in('byte','ub','utf8') else [p for p in C if b'(?' in b(p)]
        m=movers(A,B,c,L); M[c,A,B]=m; ref=sum(comp(B,c,p)[0]!=0 for p in m)
        print(c,A,'->',B,'asked',len(L),'moved',len(m),'newly refused',ref,dict(collections.Counter(st(comp(B,c,p))['row'] for p in m)) if B in('SK','S4') else '',m[:3] if len(m)<4 else '',flush=True)
pickle.dump(M,open(D+'mv.pkl','wb'))
