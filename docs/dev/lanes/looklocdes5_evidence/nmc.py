import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
s=open(D+'span_verdict.py').read(); K_=[]; i=s.index("N=[('byte'"); exec(s[i:s.index('def cell')])
print('named SPAN patterns whose C differs from rev 4 prototype:',[(c,p) for c,p,_ in N if comp('OLD',c,p)[1]!=comp('SK',c,p)[1]],'of',len(N))
