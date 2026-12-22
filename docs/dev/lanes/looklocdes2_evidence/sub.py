"""sub.py: S4 (row 9 with the set clause) against S3 and N: which patterns differ from S3, and that each of those equals N."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes2/')
from corp import *; from concurrent.futures import ThreadPoolExecutor
import re; t=open(S+'ans.py').read(); ns={}; exec(re.search(r"(?m)^CL=.*\nCL\+=.*$",t).group(0),ns); import rowgrow_pats as rp
for c in sys.argv[1:]:
    ps=[p for p in corpus() if (b'(?' if isinstance(p,bytes) else '(?') in p]+ns['CL']+GEN+rp.P
    def one(p):
        a=comp(S+'S4/build/pcrec',CFG[c],p,['-o','-']); b=comp(S+'S3/build/pcrec',CFG[c],p,['-o','-'])
        return None if a[:2]==b[:2] else (p,a[:2]==comp(S+'N/build/pcrec',CFG[c],p,['-o','-'])[:2])
    with ThreadPoolExecutor(3) as ex: r=[x for x in ex.map(one,ps) if x]
    print(c,'patterns',len(ps),'differ from S3',len(r),'of them equal to N',sum(x[1] for x in r)); [print('  ',x) for x in r]
