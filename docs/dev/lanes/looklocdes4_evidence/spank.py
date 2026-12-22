"""SPAN: is the kept test still needed? FIX (round's kept test) against SPANNK:G over generated lookbehinds, C and cost; plus the 7 rate-table languages"""
import sys,math,collections; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from ag import *
L=['(?<=key=)','(?<=id=)','(?<=item=)','(?<=ref=)','(?<=qz)','(?<=te=)','(?<=e_)','(?<=[ab]c)','(?<=é)','(?<=(?i:k)=)','(?<=user: )','(?<=")','(?<==)']
HH=['','on','[;#]up','(?i:q)e','[0-9]','(?i:t)e']; MM=['[a-z ]*','.*','[^\\n]*','[^,]*','(\\w)\\1']; TT=[',','d','k','"',' *;','']
P=[a+b_+m+t for a in L for b_ in HH for m in MM for t in TT]; Z=R+'run/z/t/'; T='/var/tmp/pcrec-pcrec/scratch/looklocdes2/t/'
F={'english':Z+'a_english','csource':Z+'a_csource','weblog':Z+'a_apache','json':Z+'json','synthlog':T+'d_synthlog','keyvalue':T+'s_byte_keyvalue'}
for c in('byte','ub'):
    def f(p):
        v=[comp(a,c,p) for a in('PAIR','SPANNK','FIX','SPANNK:G')]; return p,v
    with ThreadPool(4) as t: Q=[q for q in t.map(f,P,4) if q[1][0][0]==0]
    sp=[q for q in Q if q[1][0][1]!=q[1][1][1]]; kp=[q for q in Q if q[1][1][1]!=q[1][2][1]]
    miss=[q[0] for q in kp if q[1][3][1]==q[1][1][1]]; same=sum(q[1][3][1]==q[1][2][1] for q in kp)
    print(c,'compiled',len(Q),'SPAN moves',len(sp),'kept test fires',len(kp),'| of those, G gives the same C',same,'G has no test',len(miss),miss[:4],flush=True)
    ge=[q for q in sp if q[1][3][1]!=q[1][2][1]]; print('   SPAN movers where G differs from the kept-test build',len(ge),[q[0] for q in ge[:6]])
    S=random.Random(3).sample(sp,min(60,len(sp)))
    with ThreadPool(4) as t: K=t.map(lambda x:(x[0],x[1],[cost(a,c,x[0],F[x[1]]) for a in('PAIR','FIX','SPANNK:G')]),[(q[0],g) for q in S for g in F],2)
    for g in F:
        k=[x for x in K if x[1]==g]; r=[max(x[2][2][0],.02)/max(x[2][1][0],.02) for x in k]; s=[max(x[2][2][0],.02)/max(x[2][0][0],.02) for x in k]; gm=lambda r: math.exp(sum(map(math.log,r))/len(r))
        print('   %-9s G over kept test x%.3f worst x%.2f | SPAN+G over today+PAIR x%.3f slower %d worst x%.2f | answers differ %d'%(g,gm(r),max(r),gm(s),sum(x>1.05 for x in s),max(s),sum(len({y[1] for y in x[2]})>1 for x in k)),flush=True)
