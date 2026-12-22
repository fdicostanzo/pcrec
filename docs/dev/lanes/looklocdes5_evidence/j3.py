import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
m=pickle.load(open(D+'mv.pkl','rb')); F=['a_english','a_csource','a_apache','d_synthlog','json','s_byte_keyvalue','s_byte_randprint']
for c in('byte','ub','utf8'):
    M=m[c,'N','K']; q=[(f,cost('N',c,p,T+f)[0],cost('K',c,p,T+f)[0],p) for p in M for f in F]
    for f in F+['ALL']:
        z=[x for x in q if f in(x[0],'ALL')]; print(c,f,'floor 0.02 x%.4f no floor x%.4f'%(gm([rat(x[2],x[1]) for x in z]),gm([x[2]/x[1] for x in z])),'without (?m:^a)$ x%.4f'%gm([x[2]/x[1] for x in z if b(x[3])!=b'(?m:^a)$']))
