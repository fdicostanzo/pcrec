"""the later units counted again with the cure on both sides: 660 caseless searches; PAIR's movers; SPAN's movers on files; the cure's named cells"""
import sys,math,collections; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from ag import *
g=lambda r: math.exp(sum(map(math.log,r))/len(r)) if r else 0
O=[(p,f) for n in('MAIN','PHRASE') for p,f,_ in pickle.load(open('/var/tmp/pcrec-pcrec/scratch/looklocdes3/pair2_%s.pkl'%n,'rb'))]
ARM=[('N','utf8'),('N','ub'),('PAIR','ub'),('N:G','utf8'),('N:G','ub'),('PAIR:G','ub')]
def one(x):
    p,f=x; c=[comp(a,k,p)[1] for a,k in ARM]; return x,[cost(a,k,p,f) for a,k in ARM],[c[0]!=c[3],c[1]!=c[4],c[2]!=c[5]],[st(comp(a,k,p)) for a,k in ARM]
def line(l,r): print('   %-46s slower %d faster %d mean x%.3f worst x%.2f'%(l,sum(x>1.05 for x in r),sum(x<.95 for x in r),g(r),max(r)))
with ThreadPool(4) as t: Q=t.map(one,O,4)
rr=lambda q,i,j:max(q[1][j][0],1e-3)/max(q[1][i][0],1e-3)
print('660 caseless searches',len(Q),'answers differ',sum(len({v[1] for v in q[1]})>1 for q in Q),'cure moves C (utf8 no rates; table; table+PAIR)',[sum(q[2][i] for q in Q) for i in range(3)])
line('table alone over none',[rr(q,0,1) for q in Q]); line('table+PAIR over none',[rr(q,0,2) for q in Q])
line('the same, cure on both sides: table',[rr(q,3,4) for q in Q]); line('  table+PAIR',[rr(q,3,5) for q in Q]); line('table+PAIR+cure over none (all units)',[rr(q,0,5) for q in Q])

for a,b_,l in((1,2,'cure off'),(4,5,'cure on')):
    print(l,[(round(rr(q,a,b_),3),q[0][0],q[0][1][-3:],round(q[1][a][0],2),round(q[1][b_][0],2),q[3][a]['run'][-6:],q[3][b_]['run'][-6:],q[3][a]['mc'],q[3][b_]['mc'],q[3][a]['pf'],q[3][b_]['pf']) for q in Q if 1.05<rr(q,a,b_)<1.095])
C=pickle.load(open(D+'corpus.pkl','rb')); Z=R+'run/z/t/'; T='/var/tmp/pcrec-pcrec/scratch/looklocdes2/t/'
def mov(A,B,c,L):
    with ThreadPool(4) as t: return [p for p in t.map(lambda p:p if (lambda x,y:x[0]==0 and y[0]==0 and x[1]!=y[1])(comp(A,c,p),comp(B,c,p)) else None,L,8) if p]
F={'english':Z+'a_english','csource':Z+'a_csource','weblog':Z+'a_apache','synthlog':T+'d_synthlog','json':Z+'json','keyvalue':T+'s_byte_keyvalue','randprint':T+'s_byte_randprint'}
def tab(l,A,B,c,M,F):
    with ThreadPool(4) as t: K=t.map(lambda x:(x[1],x[0],cost(A,c,x[0],F[x[1]]),cost(B,c,x[0],F[x[1]])),[(p,f) for p in M for f in F],2)
    print(l,c,'patterns',len(M),'answers differ',sum(x[2][1]!=x[3][1] for x in K))
    for f in F: line(f,[max(x[3][0],.02)/max(x[2][0],.02) for x in K if x[0]==f])
    line('ALL',[max(x[3][0],.02)/max(x[2][0],.02) for x in K]); sys.stdout.flush()
F3={k:F[k] for k in('english','csource','weblog')}

EV=['(?<=status=)failed','(?<=key=)[a-z]+','(?<=item )done','(?<=Content-Length: )\\d','(?<=user=)root','(?<=price: )\\d+','(?<=@)\\w+','(?<=foo)bar','(?<=")error','(?<=\\$)\\d+','(?<=id=)[0-9]+','(?<=: )true','(?<=, )and','(?<=<b>)[^<]+','(?<=level=)warn']
for c in('byte','ub'):
    M=mov('PAIR:G','SPANNK:G',c,C); print('SPAN corpus movers',c,len(M)); tab('SPAN, cure and PAIR on both sides','PAIR:G','SPANNK:G',c,M+EV,F)
    M=mov('N','SPANNK:G',c,C); print('cure+PAIR+SPAN over N, corpus movers',c,len(M))
print('named cells of the cure')
N=[('byte','(?<=key=)[a-z ]*,','keyvalue'),('byte','(?<=key=)[a-z ]*,','english'),('byte','(?<=key=)[a-z]+[^#]*d(?:$|^)','english'),('byte','foo\\d*,','english'),('byte','foo\\d*,','csource'),('byte','(?<=[ab]c)\\d*;','csource'),('byte','(?<=ab|b)a','json'),('byte','(?<=\\x00\\xff)z','json'),('byte','(?<=foo)\\d*x','weblog'),('byte','(?<=ab|b)\\d*e','csource'),('ub','(?<=key=)[a-z ]*,','keyvalue'),('ub','(?<=ü) +t','english')]
import collections
def share(f,bs): d=open(f,'rb').read(); return round(100*sum(d.count(bytes([int(x)])) for x in bs)/len(d),2)
for c,p,f in N: 
    a,b_=cost('N',c,p,F[f]),cost('N:G',c,p,F[f]); print(c,p,f,'%.3f -> %.3f x%.2f'%(a[0],b_[0],b_[0]/a[0]),st(comp('N',c,p))['mc'],st(comp('N:G',c,p))['mc'],'matches',b_[1])
