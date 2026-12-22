"""price.py CFG A B : find-all cost of every pattern B moves against A, on the real files and on dense-match texts"""
import sys,math,collections; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from lab import *
from multiprocessing.pool import ThreadPool
c,A,B=sys.argv[1:4]; T='/var/tmp/pcrec-pcrec/scratch/looklocdes2/t/'; Z=R+'run/z/t/'
F={'english':Z+'a_english','csource':Z+'a_csource','weblog':Z+'a_apache','json':Z+'json','synthlog':T+'d_synthlog','keyvalue':T+'s_byte_keyvalue','randprint':T+'s_byte_randprint'}
if c=='ub': F.update(de=Z+'de',ru=Z+'ru')
O=pickle.load(open(D+'mov.pkl','rb')); M=[p for p,o in O.items() if o[(A,c)][0]==0 and o[(B,c)][0]==0 and o[(A,c)][1]!=o[(B,c)][1]]
def one(x):
    p,f=x
    try: a,b_=cost(A,c,p,F[f]),cost(B,c,p,F[f])
    except Exception as e: return p,f,None,str(e)[:60],0
    if a[1]!=b_[1]: return p,f,None,'ANSWER '+a[1]+' '+b_[1],0
    return p,f,a[0],b_[0],int(a[1].split()[0])
with ThreadPool(4) as t: Q=t.map(one,[(p,f) for p in M for f in F],4)
pickle.dump(Q,open(D+'price_%s_%s_%s.pkl'%(c,A.replace(':',''),B.replace(':','')),'wb'))
er=collections.Counter(q[3] for q in Q if q[2] is None); print(c,A,'->',B,'patterns',len(M),'cells',len(Q),'no reading',dict(er.most_common(6)))
def ln(n,q):
    r=[(max(x[3],.02)/max(x[2],.02),x) for x in q]
    if not r: return
    sl=[x for x in r if x[0]>1.05 and x[1][3]-x[1][2]>.05]; fa=[x for x in r if x[0]<.95]; r.sort(key=lambda x:x[0])
    print('  %-10s cells %5d mean x%.3f slower %4d (%.1f%%) faster %4d worst x%.2f best x%.3f'%(n,len(r),math.exp(sum(math.log(x[0]) for x in r)/len(r)),len(sl),100*len(sl)/len(r),len(fa),r[-1][0],r[0][0]))
    return sorted(sl,key=lambda x:x[0])
G=[q for q in Q if q[2] is not None]
for f in F: ln(f,[q for q in G if q[1]==f])
s=ln('ALL',G) or []; ln('>=1 match/100B',[q for q in G if q[4]>0 and q[4]*100>=os.path.getsize(F[q[1]])]); ln('no match',[q for q in G if q[4]==0])
for r,x in s[::-1][:14]: print('   x%.2f %.3f->%.3f m=%d %s %r'%(r,x[2],x[3],x[4],x[1],x[0]))
