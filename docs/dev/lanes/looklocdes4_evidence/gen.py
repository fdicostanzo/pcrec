"""generated patterns with a second needed byte: dense matches, real files, growth by kind of scan, SPAN's kept test"""
import sys,math,collections; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from ag import *
H=[('(?<=key=)','key='),('(?<=id=)','id='),('(?<=item )','item '),('(?<=[=:] )',': '),('(?<=é)','é'),('(?<=ab|b)','ab'),('(?i:t)e','te'),('(?i:s)et','set'),('key=','key='),('x','x'),('q','q'),('foo','foo'),('\\b','')]
M=[('[a-z ]*','on '),('on[a-z ]*','on ab'),('[^#]*','on 1 '),('\\d*','12'),('.*','ab '),('(\\w+) ','ab '),('[a-z]{1,3}','ab')]
T=[(',',','),('d','d'),('e','e'),(';',';'),('z','z')]; X=['','(?:$|^)','(?=\\s)']
if os.environ.get('DRAW')=='2':
    H=[('(?<=name=)','name='),('(?<=no )','no '),('(?<=[-/])','/'),('(?<=ü)','ü'),('(?<=(?i:q)=)','q='),('(?<=xy|y)','xy'),('(?i:h)a','ha'),('(?i:k)i','ki'),('port=','port='),('v','v'),('j','j'),('bar','bar'),('get ','get '),('\\bw','w')]
    M=[('[0-9a-f ]*','1f '),('\\w*','ab1'),('[^;]*','up 7 '),(' +',' '),('.{0,9}','abc'),('(?:[a-z]+-)*','ab-'),('([a-z])\\d*','c4')]
    T=[(':',':'),('m','m'),('t','t'),('"','"'),('k','k')]; X=['','(?:\\s|^)','$']
P={}
for h,hs in H:
    for m,ms in M:
        for t,ts in T:
            for x in X: P[h+m+t+x]=(hs+ms+ts).encode()
mode,c,A,B=sys.argv[1:5]
def mv(p):
    a,b_=comp(A,c,p),comp(B,c,p); return p if a[0]==0 and b_[0]==0 and a[1]!=b_[1] else None
with ThreadPool(4) as t:
    MV=[p for p in t.map(mv,list(P),4) if p]
    print(mode,c,A,'->',B,'patterns',len(P),'moved',len(MV),collections.Counter(st(comp(A,c,p))['scan'] or 'none' for p in MV))
    random.Random(7).shuffle(MV)
    if mode=='dense':
        import math
        def one(p):
            o=[]
            for nm,tx in (('tight',P[p]+b'\n'),('spaced',P[p]+b'\n'+b'mnopr uvw 3\n'*4)):
                f=D+'tmp/dn_'+hashlib.sha256(tx).hexdigest()[:16]
                if not os.path.exists(f): open(f+'.%d'%os.getpid()+nm+str(id(o)),'wb').write(tx*(65536//len(tx))); os.rename(f+'.%d'%os.getpid()+nm+str(id(o)),f)
                a,b_=cost(A,c,p,f),cost(B,c,p,f)
                assert a[1]==b_[1],p
                o.append((nm,p,a[0],b_[0],int(a[1].split()[0]),len(tx)))
            return o
        Q=[y for x in t.map(one,MV[:300],2) for y in x if y[4]>100]
        for nm in('tight','spaced'):
            q=[y for y in Q if y[0]==nm]; r=sorted((y[3]/y[2],y) for y in q)
            print('  %-7s cells %d mean x%.4f over x1.05 %d over x1.5 %d worst x%.2f best x%.2f; extra instructions a match, median %.0f max %.0f'%(nm,len(r),math.exp(sum(math.log(x[0]) for x in r)/len(r)),sum(x[0]>1.05 for x in r),sum(x[0]>1.5 for x in r),r[-1][0],r[0][0],sorted((y[3]-y[2])*65536/y[4] for y in q)[len(q)//2],max((y[3]-y[2])*65536/y[4] for y in q)))
            for x in r[::-1][:6]: print('     x%.2f %.2f->%.2f %r'%(x[0],x[1][2],x[1][3],x[1][1]))
    if mode=='real':
        Z=R+'run/z/t/'; F={'english':Z+'a_english','csource':Z+'a_csource','weblog':Z+'a_apache','keyvalue':'/var/tmp/pcrec-pcrec/scratch/looklocdes2/t/s_byte_keyvalue'}
        S=MV[:150]; Q=t.map(lambda x:(x[0],x[1],cost(A,c,x[0],F[x[1]]),cost(B,c,x[0],F[x[1]])),[(p,f) for p in S for f in F],2)
        for f in F:
            r=sorted((max(b_[0],.02)/max(a[0],.02),p,a[0],b_[0],a[1].split()[0]) for p,g,a,b_ in Q if g==f); bad=[(p) for p,g,a,b_ in Q if a[1]!=b_[1]]
            print('  %-9s cells %d mean x%.3f slower %d faster %d worst x%.2f best x%.3f answers differ %d'%(f,len(r),math.exp(sum(math.log(x[0]) for x in r)/len(r)),sum(x[0]>1.05 for x in r),sum(x[0]<.95 for x in r),r[-1][0],r[0][0],len(bad)),[(round(x[0],2),x[1],round(x[2],2),round(x[3],2)) for x in r[::-1][:3]])
    if mode=='grow':
        def g(p):
            e=P[p]; o=[]
            for u,s in ((e[:-1]+b' ',b''),(e[:-1]+b' ',e[-1:]),(e[:4],e[-1:]+b'#'),(e+b' ',b'!')):
                b_=gr(B,c,p,u,s)
                if b_ and b_[2]>1 and b_[2]>8*max(b_[1],.01):
                    a=gr(A,c,p,u,s); o.append((p,u,s,a,b_))
            return o
        S=MV[:200]; G=[x for r in t.map(g,S,1) for x in r]; new=[x for x in G if not x[3][2]>8*max(x[3][1],.01)]
        print('  growth texts',4*len(S),'quadratic with the cure',len(G),'new',len(new),new[:4])
        K=collections.defaultdict(lambda:[0,0])
        for p in S: K[st(comp(A,c,p))['scan'] or 'none'][0]+=1
        for x in new: K[st(comp(A,c,x[0]))['scan'] or 'none'][1]+=1
        print('  by scan [patterns, new]',dict(K))
    if mode=='ans':
        S=MV[:120]; Q=t.map(lambda p:ans(B,c,p,200),S,2); ok=[q for q in Q if q.startswith('rc=0')]
        print('  answers ok',len(ok),'of',len(S),'cells',sum(int(q.split()[1]) for q in ok),'hits',sum(int(q.split()[2]) for q in ok),collections.Counter(q[:20] for q in Q if not q.startswith('rc=0')))
