import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from lab import *
from multiprocessing.pool import ThreadPool
C=pickle.load(open(D+'corpus.pkl','rb')); 
for n in('N','PAIR','SPANNK'): BASE[n+'G']=('PG',BASE[n][1]); BASE[n+'H']=('PH',BASE[n][1])
for n in('N','SPANNK'):
  for c in('byte','utf8','ub','vm'):
    with ThreadPool(4) as t: r=[p for p in t.map(lambda p:p if comp(n+'G:G',c,p)[:2]!=comp(n+'H:G',c,p)[:2] else None,C,8) if p]
    print(n,c,'patterns where today\'s P4 still decides',len(r),r[:5],flush=True)
