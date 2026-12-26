"""loopmend: loopmend_rule.md carried out.  python3 -B ana.py man.tsv result.tsv [ROUNDS]      --selftest: made-up figures, known verdicts
 One verdict for gcc on x86-64 Linux; every other (machine, compiler) in the file can only veto. ns where the counters are 0 (the Mac)."""
import collections,math,random,statistics as st,sys
NAT=('prose','log','source','records');MADE=('dense','near','freq','short');ALL=('none','late')+MADE+NAT;G=('3','4','5','6','7')
gm=lambda x:math.exp(sum(map(math.log,x))/len(x)) if x else float('nan')
def load(man,res):
    M={f[0]:f for f in (l.rstrip('\n').split('\t') for l in open(man))};D={}
    for l in open(res):
        m,c,r,i,a,t,unit,n,h,rep,fl,cy,ins,tk,ms,ns=l.rstrip('\n').split('\t');t=t.replace('.set','')
        d=D.setdefault((m,c),dict(V=collections.defaultdict(list),X=collections.defaultdict(list),H=collections.defaultdict(set),red=[]))
        d['V'][i,t,a].append(float(cy) if float(cy)>0 else float(ns));d['X'][i,t,a].append(tuple(map(float,(ins,tk,ms))));d['H'][i,t].add((n,h))
        if fl!='0':d['red'].append(f'flag {fl} {i} {a} {t}')
    for d in D.values():d['red']+=[f'answers differ {k}' for k,h in d['H'].items() if len(h)>1]
    return M,D
class Run:
    def __init__(s,M,d,rounds):
        s.M=M;s.red=list(d['red']);s.X=d.get('X')
        want={(f[0],t.split('/')[-1].replace('.set',''),a) for f in M.values() for t in f[5].split() for a in('K','R','K2')}
        s.red+=[f'rounds missing {k}' for k in want if len(d['V'].get(k,()))!=rounds][:5]
        s.c={k:st.median(v) for k,v in d['V'].items()}
    def cell(s,i,t,a='R'):return s.c[i,t,a]/s.c[i,t,'K'] if (i,t,a) in s.c else None
    def cells(s,I,T,a='R'):return [(v,i,t) for i in I for t in T if (v:=s.cell(i,t,a))]
    def nat(s,I):return [gm([s.cell(i,t) for t in NAT]) for i in I]
    def null(s):
        o={}
        for t in ALL+('cold',):
            x=sorted(abs(math.log(v)) for v,_,_ in s.cells(s.M,(t,),'K2'))
            if x:o[t]=math.exp(x[min(len(x)-1,int(.95*len(x)))])-1
        return o
    def marks(s,I):
        """the marks A to F over the patterns I: {mark: (holds, words)}"""
        mean={t:gm([v for v,_,_ in s.cells(I,(t,))]) for t in ALL if len(s.cells(I,(t,)))>=4};n=gm(s.nat(I));r={}
        r['A']=(mean['none']<=.85 and n<=.95,'none %.3f natural %.3f'%(mean['none'],n))
        w=max(mean,key=mean.get);r['B']=(mean[w]<=1.03,'worst mean %s %.3f'%(w,mean[w]))
        for k,T,lim,cap,share in(('C',NAT,1.10,1.20,.02),('D',MADE,1.25,1.50,.05)):
            x=s.cells(I,T);o=[v for v in x if v[0]>lim];b=max(x);r[k]=(len(o)<=max(1,int(share*len(x))) and b[0]<=cap,'%d of %d over %.2f, worst %.3f %s %s'%(len(o),len(x),lim,b[0],s.M[b[1]][7],b[2]))
        x=sorted(s.c[i,'cold','R']-s.c[i,'cold','K'] for i in I if (i,'cold','R') in s.c);f=s.ghz;r['E']=(st.median(x)/f<=100 and x[-1]/f<=250,'ns a call: median %.0f worst %.0f'%(st.median(x)/f,x[-1]/f))
        z=[int(s.M[i][8]) for i in I];r['F']=(max(z)<=512,'bytes: median %d worst %d'%(st.median(z),max(z)));return r
def wrong(red):return any(r.startswith('answers differ') or r.startswith('flag') and int(r.split()[1])&2 for r in red)
def judge(M,D,rounds,ghz=None):
    """the report's lines; the first one is the whole outcome (the job prints it last)"""
    out=[];p=out.append;main=[k for k in D if k[0]=='Linux-x86_64' and k[1].startswith('gcc')];num=None;res=[]
    def say(k,w):p(w);res.append('%s %s: %s'%(*k,w if w.startswith('OWED') or 'wrong' in w else w.split(':')[0]))
    for k in main+[k for k in D if k not in main]:
        s=Run(M,D[k],rounds);s.ghz=ghz or D[k].get('ghz',1.);p('== %s %s'%k)
        if s.red:
            p('RED: no verdict: %d: %s'%(len(s.red),s.red[:4]))
            if k in main:res.append('RED: no verdict')
            elif num:say(k,'VETO: wrong answer' if wrong(D[k]['red']) else 'OWED: this compiler is not read')
            continue
        nl=s.null();p('null, 95th percentile: '+' '.join('%s %.1f%%'%(t,100*v) for t,v in nl.items()))
        if max(nl.values())>.05:
            p('VOID: the null is over 5 % on '+', '.join(t for t,v in nl.items() if v>.05))
            if k in main:res.append('VOID: no verdict')
            elif num:say(k,'OWED: this compiler is not read')
            continue
        of=lambda g,h=None:[i for i in M if M[i][2]==g and h in(None,M[i][3])]
        for g in('ctl',)+G:
            I=of(g);p('  %-4s n %d  '%(g,len(I))+' '.join('%s %.2f'%(t,gm([v for v,_,_ in s.cells(I,(t,))])) for t in ALL if s.cells(I,(t,))))
        for v,i,t in sorted(s.cells(M,ALL),reverse=True):
            if v>1.10 and M[i][2]!='ctl':
                x={a:[st.median(z) for z in zip(*s.X[i,t,a])] for a in'KR'} if s.X else None
                p('  over 1.10: %.3f %s written compares, %s on %s%s'%(v,M[i][1],M[i][7],t,'' if not x else '; instructions, jumps taken, misses K %.2f %.2f %.4f R %.2f %.2f %.4f'%(*x['K'],*x['R'])))
        if k in main:
            def ok(g,h=None,say=False):
                m=s.marks(of(g,h));f=[a for a in m if not m[a][0]]
                p('  group %s %s: %s'%(g,h or 'all','pass' if not f else 'FAIL '+'; '.join(a+' '+m[a][1] for a in f)))
                return not f
            for g in('ctl',)+G:p('  group %s: '%g+' | '.join('%s %s %s'%(a,'ok' if v[0] else 'NO',v[1]) for a,v in s.marks(of(g)).items()))
            if ok('ctl'):p('  the marks are weak: the controls pass them')
            if all([ok(g) for g in G[1:]]):num=3 if ok('3','choose') and ok('3','judge') else 4
            else:
                x={g:ok(g,'choose') for g in G[2:]};n=next((n for n in(5,6,7) if all(x[g] for g in G[2:] if int(g)>=n)),None)
                if n and all([ok(g,'judge') for g in G[2:] if int(g)>=n]):num=n
            for g in G:I=of(g);p('  %s written compares: %.2f of today on no match, %.2f on natural text, for %d bytes a pattern (median; worst %d)'%(g if g!='7' else '7 or more',gm([v for v,_,_ in s.cells(I,('none',))]),gm(s.nat(I)),st.median(int(M[i][8]) for i in I),max(int(M[i][8]) for i in I)))
            res.append('VERDICT: '+('DROP' if num is None else 'LAND AT %d, unless another compiler vetoes'%num));p(res[-1])
        elif num:
            I=[i for i in M if M[i][2]!='ctl' and int(M[i][2])>=num];mean={t:gm([v for v,_,_ in s.cells(I,(t,))]) for t in ALL if s.cells(I,(t,))};x=s.cells(I,NAT);o=sum(v>1.15 for v,_,_ in x);w=max(mean,key=mean.get)
            say(k,'%s: none %.3f, worst mean %s %.3f, natural cells over 1.15: %d of %d'%('VETO' if mean['none']>1 or mean[w]>1.05 or o>.05*len(x) else 'no veto',mean['none'],w,mean[w],o,len(x)))
    if not main:res=['no gcc on x86-64 Linux in this file: vetoes only, give it together with that file']
    return [' | '.join(res)]+out
def fake(kind):
    r=random.Random(5);M={};D={}
    for n in range(170):
        g='ctl' if n<20 else G[(n-20)//30];M[str(n)]=[str(n),'2' if g=='ctl' else g,g,'choose' if n%2 else 'judge','1',' '.join(('t/prose','t/log','t/source','t/records','t/short','t/cold','none','late','dense','near','freq.set')),'-',f'p{n}','300']
    for k in(('Linux-x86_64','gcc-15'),('Darwin-arm64','clang-17')):
        V=collections.defaultdict(list);mac=k[0]=='Darwin-arm64'
        d=D[k]=dict(V=V,H={},X=None,red=['answers differ x'] if kind=='red' or kind=='macwrong' and mac else [],ghz=1.)
        for i,f in M.items():
            for t in ALL+('cold',):
                q={'none':.5,'late':.5}.get(t,.8 if t in NAT else 1.)
                if f[2]=='ctl':q=1.1
                if kind in('four','five') and f[2]=='3':q*=1.35
                if kind=='five' and f[2]=='4':q*=1.35
                if kind=='drop' and f[2]=='7' and t=='freq':q=1.2
                if kind=='onecell' and i=='60' and t=='log':q=1.3
                if kind=='veto' and k[0][0]=='D' and t=='log':q=1.2
                if kind=='cold' and t=='cold':q=400.
                if kind=='half' and f[2]=='4':q*=1.35
                if kind=='half' and f[3]=='judge' and f[2]=='7' and t=='near':q=1.2
                for a in('K','R','K2'):V[i,t,a]=[(q if a=='R' else 1)*r.gauss(1,.2 if kind=='noisy' or kind=='macvoid' and mac else .003) for _ in range(6 if (i,t)==('9','log') and (kind=='short' or kind=='macshort' and mac) else 7)]
    return M,D
if __name__=='__main__':
    if '--selftest' in sys.argv:
        W=dict(three='LAND AT 3',four='LAND AT 4',five='LAND AT 5',drop='DROP',half='DROP',onecell='DROP',cold='DROP',veto='VETO',noisy='VOID',red='RED',short='rounds missing',
               macwrong='clang-17: VETO: wrong answer',macvoid='clang-17: OWED: this compiler is not read',macshort='clang-17: OWED: this compiler is not read');n=0
        # one bad natural cell over 1.20 fails group 4 (pattern 60) on all its patterns; 5 and up still pass, so the number moves
        W['onecell']='LAND AT 5'
        for k,w in W.items():
            L=judge(*fake(k),7);o='\n'.join(L)
            g=w in o and (k in('veto','macwrong') or 'VETO' not in o) and (not k.startswith('mac') or w in L[0] and 'LAND AT 3' in L[0]);n+=g;print(k,'ok' if g else 'WRONG\n'+o[-1500:])
        print(n,'of',len(W));sys.exit(n<len(W))
    M,D=load(*sys.argv[1:3])
    for k,d in D.items():                                     # cycles a ns, to state `cold` in ns
        if any(x[0] for v in d['X'].values() for x in v):
            z=[]
            for l in open(sys.argv[2]):
                f=l.split('\t')
                if (f[0],f[1])==k and f[5]=='prose':z.append(float(f[11])/float(f[15]))
            d['ghz']=st.median(z)
    print('\n'.join(judge(M,D,int(sys.argv[3]) if len(sys.argv)>3 else 7)))
