import sys,pickle,re; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes3'); import pairb as pair
from concurrent.futures import ThreadPoolExecutor
C=pickle.load(open('/var/tmp/pcrec-pcrec/scratch/looklocdes2/corpus.pkl','rb')); C=[p for p in C]
def one(p):
    k={a:pair.comp(pair.BY[a],p) for a in pair.BY}; u={a:pair.comp(pair.U[a],p) for a in pair.U}; n={v:pair.comp((['-e','utf8'],v),p) for v in '234'}
    s=lambda x:x and pair.strip(x)
    return p,[s(k[a])!=s(k['F0']) for a in('F2','P3','P4')],[s(u[a])!=s(u['F0']) for a in('F2','P3','P4')],[s(n[v])!=s(u['none']) for v in '234']
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,C))
print('corpus',len(R),'byte movers F2,P3,P4',[sum(r[1][i] for r in R) for i in(0,1,2)],'utf8+(b) movers',[sum(r[2][i] for r in R) for i in(0,1,2)],'no-rate movers',[sum(r[3][i] for r in R) for i in(0,1,2)])
pickle.dump([r[0] for r in R if any(r[1])],open('/var/tmp/pcrec-pcrec/scratch/looklocdes3/bytemov2.pkl','wb')); pickle.dump(R,open('/var/tmp/pcrec-pcrec/scratch/looklocdes3/bymov2.pkl','wb'))
