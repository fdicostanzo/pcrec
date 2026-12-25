"""carries out tagcensus_rule.md.   ana.py [TIME.tsv] [--instr] [--list]     |  ana.py --selftest
--instr reads the instruction column instead of cycles (decides nothing); --list prints the 24 patterns; BUILD = env, default scratch/tagcensus/b.build.tsv"""
import sys,os,csv,math,random,collections
S='/var/tmp/pcrec-pcrec/scratch/tagcensus';csv.field_size_limit(1<<24)
MATCH=('dense','record','long');NATUR=('prose','log','csv');KINDS=MATCH+('sparse','none')+NATUR;ORDER={'A0':0,'A1':1,'B':2}
med=lambda v:(lambda s,n:s[n//2] if n&1 else(s[n//2-1]+s[n//2])/2)(sorted(v),len(v)) if v else float('nan')
def p95(v):s=sorted(v);return s[min(len(s)-1,int(.95*len(s)))] if s else float('nan')
def minlen(key):
    import struct
    try:b=open(f'{S}/b/{key}/t/t.record','rb').read()
    except OSError:return 0
    i=0;m=1<<30
    while i<len(b):n=struct.unpack_from('I',b,i)[0];m=min(m,n);i+=4+n
    return m
def load(tf,bf,col):
    P={r['key']:r for r in csv.DictReader(open(bf),delimiter='\t',quoting=csv.QUOTE_NONE)};D=collections.defaultdict(lambda:collections.defaultdict(dict));M={};red=[];shared=set()
    for l in open(tf):
        k,q,t,a,by,m,fl,*y=l.rstrip('\n').split('\t');t='record' if t=='t.record' else t;fl=int(fl)
        if fl&5 or int(m)<0:red.append((k,t,a,fl))
        if fl&2:shared.add((k,t))
        D[(k,t)][a][int(q)]=float(y[col]);M[(k,t)]=int(m)
    return P,D,M,red,shared
def judge(P,D,M,red,shared,rounds=3,say=print,lens=minlen):
    if red:say('RED: an answer moved or differs from today:',red[:5]);return 'RED'
    votes=[k for k,r in P.items() if r['klass'] in ORDER and 'code' in r['arms'].split() and r['src']!='brief']
    val=lambda c,a:med(list(D[c][a].values()))
    ok={c for c in D if c not in shared and all(len(v)==rounds for v in D[c].values()) and (M[c]==0 if c[1]=='none' else M[c]>0)}
    band={};null={}
    for t in KINDS:
        v=[abs(math.log(val(c,a)/val(c,'today'))) for c in ok if c[1]==t and c[0] in P for a in('again','today2')];null[t]=math.expm1(p95(v)) if v else float('nan');band[t]=max(.044,null[t]) if v else float('nan')
    dead={t for t in KINDS if not null[t]<=.10}
    say('kind      cells  null p95  band   median share of the second pass   table/today  code/today')
    for t in KINDS:
        c=[(k,t) for k in votes if (k,t) in ok]
        if c:say('%-8s %5d   %5.1f %%  %5.1f %%   %5.1f %%  (p10 %.1f, p90 %.1f)          %.3f        %.3f%s'%(t,len(c),100*null[t],100*band[t],100*med([1-val(x,'stub')/val(x,'today') for x in c]),
            *[100*(lambda s:s[int(q*(len(s)-1))])(sorted(1-val(x,'stub')/val(x,'today') for x in c)) for q in(.1,.9)],med([val(x,'table')/val(x,'today') for x in c]),med([val(x,'code')/val(x,'today') for x in c]),'  NO SAY' if t in dead else ''))
    grp=lambda k,g,f:(lambda v:med(v) if v else None)([f((k,t)) for t in g if (k,t) in ok and t not in dead])
    def G(ks,g,f):return [x for x in(grp(k,g,f) for k in ks) if x is not None]
    share=lambda c:1-val(c,'stub')/val(c,'today')
    sm,sn=G(votes,MATCH,share),G(votes,NATUR,share);und=bool({'dense','record'}&dead) or len(sn)<20
    t1=(med(sm)>=.20,med(sn)>=.10)
    say('TEST 1: matching %.1f %% of %d patterns (20 %% asked): %s; natural %.1f %% of %d (10 %% asked): %s'%(100*med(sm),len(sm),'holds' if t1[0] else 'FAILS',100*med(sn),len(sn),'holds' if t1[1] else 'FAILS'))
    for n in ORDER:
        v=[k for k in votes if P[k]['klass']==n]
        if v:say('   class %-2s %3d patterns: share matching %.1f %%, natural %.1f %%; table %.3f / %.3f, code %.3f / %.3f'%(n,len(v),100*med(G(v,MATCH,share)),100*med(G(v,NATUR,share)),*[med(G(v,g,lambda c:val(c,f)/val(c,'today'))) for f in('table','code') for g in(MATCH,NATUR)]))
    half=sorted(votes,key=lambda k:P[k]['sha']);A,B=half[::2],half[1::2];L={k:lens(k) for k in votes}
    fact={'class':lambda k:ORDER[P[k]['klass']],'states':lambda k:int(P[k]['states']),'registers':lambda k:int(P[k]['regs']),'groups':lambda k:int(P[k]['ncaps'])-1,'shortest':lambda k:L[k]}
    res={}
    for f in('table','code'):
        lose={}
        for k in votes:
            w=[(t,val((k,t),f)/val((k,t),'today')) for t in KINDS if (k,t) in ok and t not in dead and all(D[(k,t)][f][q]/D[(k,t)]['today'][q]>1+band[t] for q in range(rounds))]
            if w:lose[k]=w
        lines=[('all',lambda k:True)]
        for n,g in fact.items():
            for x in sorted({g(k) for k in A}):lines+=[(f'{n} <= {x}',lambda k,g=g,x=x:g(k)<=x),(f'{n} >= {x}',lambda k,g=g,x=x:g(k)>=x)]
        best=None
        for n,c in lines:
            a=[k for k in A if c(k)]
            if a and not any(k in lose for k in a) and(best is None or len(a)>best[0]):best=(len(a),n,c)
        name,c=(best[1],best[2]) if best else('nothing',lambda k:False)
        adm=[k for k in votes if c(k)];jb=[k for k in B if c(k)];r=lambda ks,g:med(G(ks,g,lambda x:val(x,f)/val(x,'today')))
        jl=[k for k in jb if k in lose];p=(r(jb,MATCH)<=.85,r(jb,NATUR)<=.95,bool(jb) and not jl,len(adm)*2>=len(votes));wr=[k for k in adm if P[k]['klass']!='A0'];p1w=bool(wr) and r(wr,MATCH)<=.85
        allp=(r(votes,MATCH)<=.85,r(votes,NATUR)<=.95)
        say('TEST 2 %-5s: every pattern %.3f matching, %.3f natural; %d of %d patterns lose somewhere'%(f,r(votes,MATCH),r(votes,NATUR),len(lose),len(votes)))
        say('   admit "%s": %d of %d; judged half: matching %.3f %s, natural %.3f %s, losers %d %s, enough admitted %s; with writes alone (%d) %.3f'%(name,len(adm),len(votes),r(jb,MATCH),p[0],r(jb,NATUR),p[1],len(jl),p[2],p[3],len(wr),r(wr,MATCH)))
        for k,w in sorted(lose.items(),key=lambda x:-max(y for _,y in x[1]))[:12]:say('     loses: %s %s %s  %s'%(P[k]['klass'],'states',P[k]['states'],P[k]['pat'][:70]),' '.join('%s %.2f'%x for x in w))
        res[f]=('both' if all(p) and p1w and any(P[k]['klass']!='A0' for k in adm) else 'small' if all(p) else 'exception' if all(allp) and 0<len(lose)<=3 else 'no')
    if not all(t1) and not und:v='NO, for speed (test 1)'
    elif und:v='UNDECIDED (a kind has no say, or under 20 patterns with a natural cell)'
    elif 'both' in res.values():v='DESIGN, both blocks: '+' and '.join(f for f in res if res[f]=='both')
    elif 'small' in res.values():v='DESIGN, the smaller half: '+' and '.join(f for f in res if res[f]=='small')
    elif 'exception' in res.values():v='EXCEPTION to the owner: '+' and '.join(f for f in res if res[f]=='exception')
    else:v='NO, for speed (test 2)'
    say('VERDICT:',v);judge.ok,judge.val=ok,val;return v
def sample(P):
    ks=[k for k,r in P.items() if r['klass'] in ORDER and 'code' in r['arms'].split()];o=[k for k in ks if P[k]['pat'] in('(\\\\w+)=(\\\\d+)','(a+)(b+)','(\\\\d+)-(\\\\d+)')];o+=[k for k in ks if P[k]['src'].startswith('bench') and k not in o]
    for k in sorted(ks,key=lambda k:P[k]['sha']):
        c=P[k]['klass']
        if k not in o and sum(P[x]['klass']==c for x in o)<{'A0':9,'A1':9,'B':6}[c]:o.append(k)
    return sorted(o,key=lambda k:(P[k]['klass'],P[k]['sha']))
def selftest():
    """made-up figures with a known answer: truth per class (share, table, code), noise, and planted losers"""
    def make(truth,noise=.01,losers=0,big=0,n=240,nat=True):
        r=random.Random(7);P={};D=collections.defaultdict(lambda:collections.defaultdict(dict));M={}
        for i in range(n):
            c='A0' if i%5<3 else 'A1' if i%5==3 else 'B';k='k%d'%i;st=r.randrange(3,60)+(400 if big and i%4==0 else 0);P[k]=dict(key=k,klass=c,arms='today today2 stub table code',src='corpus',sha='%064x'%r.getrandbits(256),states=str(st),regs='0' if c=='A0' else '2',ncaps='3',pat='p%d'%i)
            sh,tb,cd=truth[c]
            for t in KINDS:
                if not nat and t in NATUR:continue
                f=0 if t=='none' else .5 if t in NATUR+('sparse',) else 1;M[(k,t)]=int(t!='none')
                x=dict(today=1,again=1,today2=1,stub=1-sh*f,table=1-(1-tb)*f,code=1-(1-cd)*f)
                if i<losers or(big and st>=400):x['table']=x['code']=1.3 if t=='long' else x['table']
                for a,v in x.items():
                    for q in range(3):D[(k,t)][a][q]=1000*v*math.exp(r.gauss(0,noise))
        return P,D,M,[],set()
    good=(.5,.7,.6);C=[('all good','DESIGN, both',make(dict(A0=good,A1=good,B=good))),('writes gain nothing','DESIGN, the smaller',make(dict(A0=good,A1=(.5,.99,.98),B=(.5,.99,.99)))),
       ('no time to win','NO, for speed (test 1)',make(dict(A0=(.1,.95,.95),A1=(.1,.95,.95),B=(.1,.95,.95)))),('time, not given back','NO, for speed (test 2)',make(dict(A0=(.5,1.2,1.1),A1=(.5,1.2,1.1),B=(.5,1.2,1.1)))),
       ('two losers no line holds','EXCEPTION',make(dict(A0=good,A1=good,B=good),losers=2)),('big machines lose, a line cuts them','DESIGN, both',make(dict(A0=good,A1=good,B=good),big=1)),
       ('a noisy box','UNDECIDED',make(dict(A0=good,A1=good,B=good),noise=.12)),('no natural cell','UNDECIDED',make(dict(A0=good,A1=good,B=good),nat=False))]
    bad=0
    for n,want,d in C:
        got=judge(*d,say=lambda *a:None,lens=lambda k:3);k=got.startswith(want);bad+=not k;print('%-4s %-38s want %-24s got %s'%('ok' if k else 'BAD',n,want,got))
    d=make(dict(A0=good,A1=good,B=good));got=judge(d[0],d[1],d[2],[('k1','dense','code',4)],set(),say=lambda *a:None);bad+=got!='RED';print('ok  ' if got=='RED' else 'BAD ','a wrong answer',got);print('selftest: %d of 9 wrong'%bad);return bad
if __name__=='__main__':
    if '--selftest' in sys.argv:sys.exit(selftest())
    a=[x for x in sys.argv[1:] if x[0]!='-'];tf=a[0] if a else S+'/time.tsv';d=load(tf,os.environ.get('BUILD',S+'/b.build.tsv'),1 if '--instr' in sys.argv else 0)
    q=max(len(v) for c in d[1].values() for v in c.values());print('INSTRUCTIONS: decides nothing' if '--instr' in sys.argv else 'CYCLES','rounds',q,'cells',len(d[1]),'counter shared',len(d[4]));judge(*d,rounds=q)
    if '--list' in sys.argv:
        P,ok,val=d[0],judge.ok,judge.val;print('\nclass states regs  stub, table, code over today, median of the cells: matching | natural   (cycles a match saved by code, dense)  pattern')
        for k in sample(P):
            f=lambda g,a:(lambda v:'%.2f'%med(v) if v else ' -  ')([val((k,t),a)/val((k,t),'today') for t in g if (k,t) in ok]);c=(k,'dense');s='%5.0f'%((val(c,'today')-val(c,'code'))/d[2][c]) if c in ok else '    -'
            print(P[k]['klass'],'%5s %3s   '%(P[k]['states'],P[k]['regs']),*[f(MATCH,x) for x in('stub','table','code')],' | ',*[f(NATUR,x) for x in('stub','table','code')],s,' ',P[k]['pat'][:100])
