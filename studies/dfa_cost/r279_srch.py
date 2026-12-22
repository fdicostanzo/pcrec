"""python3 r279_srch.py PCREC OUTDIR -- the SEARCH machines of 3 to 6 JSON filters (r279 F3). Copied from the critic's srch.py; only the path changed."""
import os,sys
OUT=sys.argv[2]; sys.argv=['m',sys.argv[1],OUT]
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import machines as X
ms=[]
for i in range(6):
    c,_=X.compile_c(f'op{i+1}',X.JROWS[i]); ms.append(X.read_tables(c,'anchored'))
for k in (3,4,5,6):
    m=X.product(ms[:k]); s,b=X.searched(m); X.write(f'jsonS{k}',s); print(k,'match-here',m[0],m[1],m[0]*m[1],'search',s[0],s[1],s[0]*s[1],'built',b,flush=True)
