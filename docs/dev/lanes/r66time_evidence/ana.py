"""carries out r66time_rule.md.    ana.py [TIME.tsv] [--all]   |   ana.py --selftest        OUT = env, the build (default scratch/r66time/b)"""
import collections,math,os,random,statistics as st,sys
S='/var/tmp/pcrec-pcrec/scratch/r66time';B=os.environ.get('OUT',S+'/b');LOOK=5.0;PART=.05;BYTE=.05;GROUP=.04;ROUND=24
Cell=collections.namedtuple('Cell','key grp enc text size call m looks true ins state pat')
def cells(f=None):
    o=collections.OrderedDict()
    for l in open(f or B+'/cells.tsv',encoding='latin1'):
        k,g,e,t,n,c,m,a,b,x,y,s,p=l.rstrip('\n').split('\t');o[k,c,t]=Cell(k,g,e,t,int(n),c,int(m),int(a),int(b),(float(x),float(y)),s,p)
    return o
def load(f):
    """{variant: {cell: {layout: {arm: (cycles, instructions, misses, ns)}}}}, the number of readings with a moved answer, with shared counters, all"""
    D=collections.defaultdict(lambda:collections.defaultdict(lambda:collections.defaultdict(dict)));w=s=n=0
    for l in open(f):
        v,k,q,c,t,a,fl,*y=l.rstrip('\n').split('\t');D[v][k,c,t][int(q)][a]=tuple(map(float,y));w+=int(fl)&1;s+=(int(fl)&2)>0;n+=1
    return D,(w,s,n)
def fig(d,col=0):
    """before, after, D, N of a pass"""
    q=[x for x in d.values() if len(x)==3];b=[(x['today'][col]+x['twin'][col])/2 for x in q];e=[x['new'][col]-y for x,y in zip(q,b)]
    return st.mean(b),st.mean(x['new'][col] for x in q),st.mean(e),max(abs(st.mean(x['twin'][col]-x['today'][col] for x in q)),2*st.stdev(e)/math.sqrt(len(e)))
def limit(c,b):return LOOK*c.looks if c.grp in('shape','back') else max(PART*b,BYTE*c.size) if c.grp=='ordinary' else math.inf
def state(c,d):
    b,_,D,N=fig(d);L=limit(c,b);return 'OVER' if D-N>L else 'HELD' if D+N<=L else 'OPEN'
def way(d):_,_,D,N=fig(d);return 'FASTER' if D<-N else 'SLOWER' if D>N else 'SAME'
def again(C,T):return [i for i in C if i in T and state(C[i],T[i])!='HELD']
def unit(c):return (max(1,c.size//48),'call') if c.call=='P' else (c.m,'match') if c.m else (c.size,'byte')
def judge(C,T,fl,every=False,say=print):
    X=T['x'];F=T['e'];hit=[]
    red=['%s %s %s: %d layouts'%(*i,len(X.get(i,()))) for i in C if sum(len(x)==3 for x in X.get(i,{}).values())<ROUND]
    if red or fl[0]:say('RED: %d readings with a moved answer; short cells: %d %s'%(fl[0],len(red),red[:5]));return 'RED'
    V={i:state(C[i],X[i]) for i in C};Z={i:way(X[i]) for i in C};pr=lambda x:'%9.3f'%x if abs(x)<100 else '%9.1f'%x
    say('cycles and ns, each: before, after, difference +- noise. looks: a unit, and how many find the byte. cyc/look, wrong guesses/look: the difference over the looks\n')
    for g in('ordinary','shape','back','control','caret'):
        J=[i for i in C if C[i].grp==g];say('== %s: %d cells, %s; %s'%(g,len(J),', '.join('%d %s'%(n,s) for s,n in collections.Counter(Z[i] for i in J).items()),', '.join('%d %s'%(n,s) for s,n in collections.Counter(V[i] for i in J).items())))
        for i in J:
            c=C[i];u,nm=unit(c);y=fig(X[i]);z=fig(X[i],3);m=fig(X[i],2);lk=max(1,c.looks)
            say('  %-4s %-6s %-4s %s %-6s %-6s cyc/%-5s'%(V[i],Z[i],c.key,c.call,c.text,'',nm)+' '.join(pr(v/u) for v in y[:3])+' +-'+pr(y[3]/u)+'  ns'+' '.join(pr(v/u) for v in z[:3])+' +-'+pr(z[3]/u)+'  looks %7.3f %3.0f %%  cyc/look %6.2f  wrong/look %6.3f  %s'%(c.looks/u,100*c.true/lk,y[2]/lk,m[2]/lk,c.pat[:44]))
    ct=[i for i in C if C[i].grp=='control' and C[i].call=='A'];sb=[i for i in C if C[i].grp in('shape','back')];od=[i for i in C if C[i].grp=='ordinary']
    if any(Z[i]!='FASTER' for i in ct) or 20*fl[1]>fl[2]:hit.append('NO VERDICT')
    per=collections.defaultdict(list);cb=[]
    for i in od:
        if C[i].call=='A':y=fig(X[i]);per[i[0]].append(y[2]/y[0]);cb.append(y[2]/C[i].size)
    a=[st.mean(v) for v in per.values()];m=st.mean(a);se=2*st.stdev(a)/math.sqrt(len(a))
    say('\nordinary, find-all, together: %+.4f cycles a byte; %+.2f %% +- %.2f of today (limit %.0f %%)'%(st.mean(cb),100*m,100*se,100*GROUP))
    if any(V[i]=='OVER' for i in od) or m-se>GROUP:hit.append('ORDINARY TEXT SLOWER')
    if any(10*sum(V[i]=='OPEN' for i in s)>len(s) for s in(sb,od)):hit.append('TOO MANY OPEN')
    if any(V[i]=='OVER' and C[i].grp=='shape' for i in C):hit.append('MORE THAN A COMPARE')
    if any(V[i]=='OVER' and C[i].grp=='back' for i in C):hit.append('THE BACK ROW')
    if any(C[i].grp=='caret' and C[i].call=='A' and Z[i]!='FASTER' for i in C):hit.append('THE GAIN IS NOT THERE')
    for i in C:
        if V[i]!='OVER':continue
        c=C[i];n=max(1,c.looks);D=fig(X[i])[2];e=fig(F[i])[2] if len(F.get(i,()))>1 else None;ins=fig(X[i],1)[2]/n;ms=fig(X[i],2)[2]/n
        w='more than a compare emitted' if ins>8 else 'the jump cannot be guessed' if ms>=.05 else 'follow-up not timed' if e is None else 'where gcc put the jump' if D-e>=D/2 else 'not shown: by hand'
        say('OVER %s %s %s: %+.2f cycles a look, marked unlikely %s; %+.1f instructions, %+.3f wrong guesses a look. Suspect: %s. Read %s/%s/zw.c'%(*i,D/n,'-' if e is None else '%+.2f'%(e/n),ins,ms,w,B,c.key))
    o=hit[0] if hit else 'LAND';say('\nOUTCOME:',o,'(also: %s)'%', '.join(hit[1:]) if hit[1:] else '','; OPEN: %s'%[' '.join(i) for i in C if V[i]=='OPEN']);return o
def selftest():
    """made-up times over the real cells: `before` = instructions / 3, the look costs 1 cycle and gives back 12 where it finds the byte; then one thing planted"""
    C=cells();bad=0
    def make(noise=.01,cost=lambda c:c.looks-12*c.true,twin=1,drop=None,n=ROUND):
        r=random.Random(5);T={'x':{},'e':{}}
        for i,c in C.items():
            b=c.ins[0]/3;T['x'][i]={q:{a:(max(1,(b+x)*r.gauss(1,noise)),1,1,1) for a,x in(('today',0),('twin',b*(twin-1)),('new',cost(c)))} for q in range(1,n+1)}
        if drop:del T['x'][drop]
        return T
    one=lambda g,t='random',call='A':next(i for i,c in C.items() if (c.grp,c.text,c.call)==(g,t,call));nat=lambda c:c.looks-12*c.true
    P=lambda i,x:(lambda c:x*c.looks if (c.key,c.call,c.text)==i else nat(c));o=max((i for i in C if C[i].grp=='ordinary'),key=lambda i:C[i].looks/C[i].size);sh=one('shape');bk=one('back');ca=one('caret','slow')
    K=[('one cycle a look','LAND',make(),(0,0,9)),('a shape at 9 cycles a look','MORE THAN A COMPARE',make(cost=P(sh,9)),(0,0,9)),('the same shape at 3','LAND',make(cost=P(sh,3)),(0,0,9)),('a back cell at 9','THE BACK ROW',make(cost=P(bk,9)),(0,0,9)),
       ('an ordinary cell at 12 cycles a look','ORDINARY TEXT SLOWER',make(cost=P(o,12)),(0,0,9)),('ordinary 4.8 % slower everywhere','ORDINARY TEXT SLOWER',make(cost=lambda c:.048*c.ins[0]/3 if c.grp=='ordinary' else nat(c)),(0,0,9)),
       ('no gain in the control','NO VERDICT',make(cost=lambda c:c.looks if c.grp=='control' else nat(c)),(0,0,9)),('a noisy box','NO VERDICT',make(.6),(0,0,9)),('the two copies 12 % apart','TOO MANY OPEN',make(twin=1.12),(0,0,9)),('shared counters','NO VERDICT',make(),(0,1,9)),
       ('no gain for a `^` pattern','THE GAIN IS NOT THERE',make(cost=P(ca,1)),(0,0,9)),('an answer moved','RED',make(),(1,0,9)),('a cell missing','RED',make(drop=sh),(0,0,9)),('a layout missing','RED',make(n=ROUND-1),(0,0,9))]
    for n,w,T,fl in K:g=judge(C,T,fl,say=lambda *a:0);bad+=g!=w;print('%-42s %-22s %s'%(n,g,'' if g==w else 'WANTED '+w))
    print('SELFTEST','PASS' if not bad else 'FAIL %d'%bad);return bad
if __name__=='__main__':
    if '--selftest' in sys.argv:sys.exit(bool(selftest()))
    judge(cells(),*load(([x for x in sys.argv[1:] if x[:2]!='--']+[S+'/time.tsv'])[0]))
