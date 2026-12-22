import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from lab import *
from multiprocessing.pool import ThreadPool; import collections
C=[p for p in pickle.load(open(D+'corpus.pkl','rb')) if b'\0' not in b(p)]
O=pickle.load(open(D+'mov.pkl','rb'))
new=[('N:G',c) for c in('byte','utf8','ub')]+[(a+':G',c) for c in('byte','ub') for a in('PAIR','SPANNK')]
def f(p): return p,{x:comp(x[0],x[1],p) for x in new}
with ThreadPool(4) as t:
    for p,r in t.imap_unordered(f,C,8):
        for x,v in r.items(): O[p][x]=(v[0],hashlib.sha256(v[1]).hexdigest(),st(v) if v[0]==0 else None)
pickle.dump(O,open(D+'mov.pkl','wb'))
for c in('byte','utf8','ub'):
    for A,B in(('N','N:G'),('PAIR','PAIR:G'),('PAIR:G','SPANNK:G'),('N','U')):
        if (A,c) not in O[C[0]] or (B,c) not in O[C[0]]: continue
        m=[p for p,o in O.items() if o[(A,c)][0]==0 and o[(A,c)][1]!=o[(B,c)][1]]; print(c,A,'->',B,len(m),'refused',sum(O[p][(B,c)][0]!=0 for p in m),flush=True)
