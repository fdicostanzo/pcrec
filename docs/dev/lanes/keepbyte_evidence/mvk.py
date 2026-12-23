"""movers: main (N) against the given arm, seven settings; with a second arm, that arm against the first"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/keepbyte/'); sys.dont_write_bytecode=True
from kb import *
NEW=sys.argv[1]; M={}
for c in ('byte','ub','utf8','vm','ubvm','nohand','fpf','ubfpf'):
    m=movers('N',NEW,c,C); M[c,'N',NEW]=m
    ref=sum(comp(NEW,c,p)[0]!=0 for p in m); odd=sum(1 for p in C if comp('N',c,p)[0]!=comp(NEW,c,p)[0])
    print(c,'asked',len(C),'moved',len(m),'newly refused',ref,'exit codes differ',odd,collections.Counter('lone test' if st(comp('N',c,p))['why']=='dominated' else 'in front of the run' for p in m),m[:3],flush=True)
pickle.dump(M,open(D+'mv_%s.pkl'%NEW,'wb'))
