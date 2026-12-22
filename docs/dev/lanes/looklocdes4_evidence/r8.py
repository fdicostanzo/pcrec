"""row 8 with the kit's findable rule copied (R8=2) against pcrec's plain pick (R8=1), both with the cure"""
import sys,math; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from ag import *
BASE['SP1']=('P',{'PROTO_PAIR':'2','PROTO_R8':'1'})
C=[p for p in pickle.load(open(D+'corpus.pkl','rb')) if b'\0' not in b(p) and b'(?<' in b(p)]
G=[l+h+m for l in('(?<=[=:] )','(?<=[ab]c)','(?<=[;#])','(?<=[<>]=)','(?<=[xq])','(?<=(?i:k)=)','(?<=[-+]q)','(?<=key[=:])') for h in('host','on','[0-9]','(?i:q)e','x','the ') for m in('','[a-z ]*,','\\d+')]
Z=R+'run/z/t/'; F=[Z+'a_english',Z+'a_csource',Z+'a_apache','/var/tmp/pcrec-pcrec/scratch/looklocdes2/t/s_byte_keyvalue']
for n,L in(('corpus',C),('generated',G)):
    for c in('byte','ub'):
        with ThreadPool(4) as t:
            M=[p for p in t.map(lambda p:p if (lambda a,b_:a[0]==0 and a[1]!=b_[1])(comp('SPANNK:G',c,p),comp('SP1:G',c,p)) else None,L) if p]
            K=t.map(lambda x:(x[0],cost('SPANNK:G',c,*x)[0],cost('SP1:G',c,*x)[0]),[(p,f) for p in M for f in F])
        r=sorted((max(y,.02)/max(x,.02),p) for p,x,y in K)
        print(n,c,'asked',len(L),'differ',len(M),M[:5], 'plain pick over findable: mean x%.3f worst x%.2f best x%.2f slower %d faster %d of %d'%(math.exp(sum(math.log(x[0]) for x in r)/len(r)),r[-1][0],r[0][0],sum(x[0]>1.05 for x in r),sum(x[0]<.95 for x in r),len(r)) if r else '',flush=True)
