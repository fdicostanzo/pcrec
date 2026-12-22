"""ASCII-only corpus patterns whose C moves under (a), -e utf8"""
import sys,pickle; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes2'); from tables import *
b=lambda p:p if isinstance(p,bytes) else p.encode('utf8','surrogateescape')
c=[p for p in corpus() if all(9<=x<127 for x in b(p))]; mv=[];n=0
for p in c[::3]:
    r=comp(P,ARMS['none'],p,['-o','-']); 
    if r[0]: continue
    n+=1; s=comp(P,ARMS['a'],p,['-o','-'])
    if strip(s[1])!=strip(r[1]): mv.append(p)
pickle.dump(mv,open(X+'ascmov.pkl','wb')); print('every third ascii corpus pattern',n,'move',len(mv))
