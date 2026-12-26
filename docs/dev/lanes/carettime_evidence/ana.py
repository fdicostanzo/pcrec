"""carries out carettime_rule.md.    ana.py [TIME.tsv] [--ns] [--all]   |   ana.py --selftest
--ns reads wall time instead of cycles, --all prints every listed cell (neither decides anything). BUILD = env, default scratch/carettime/b"""
import sys,os,re,random,statistics as st,collections
S='/var/tmp/pcrec-pcrec/scratch/carettime';B=os.environ.get('BUILD',S+'/b');H=os.path.dirname(os.path.abspath(__file__))
#            byte, utf8: his figure, the limit
NAMED={'one match':((8.9,11.1),(5.6,7.0)),'long matches':((7.6,9.5),(5.1,6.4)),'short matches':((3.2,4.0),(3.0,3.7)),'end missing':((3.4,4.2),(3.2,4.0)),'blank lines':((4.8,6.0),(4.8,6.0)),
 'csv quoted':((1.8,2.25),(3.2,4.0)),'csv short':((1.8,2.25),(1.8,2.25)),'" foo "':((2.4,3.0),(2.4,3.0)),'"ab,cd"':((1.6,2.0),(1.6,2.0)),'exactly here':((138,172),(180,225))}
KIND={'ordinary':(1.5,1.5),'listed worst':(3.75,3.75),'one match':(11.1,7.0),'long matches':(9.5,6.4),'short matches':(4.0,3.7),'no match':(4.2,4.0),'exactly here':(172,225)}
M1={'spec':.45,'source':.5,'log':.5};FLOOR=.03;NOSAY=.10
Cell=collections.namedtuple('Cell','key grp enc text size call kind named matches rcs ins state pat')
def cells(f=None):
    o={}
    for l in open(f or B+'.cells.tsv',encoding='latin1'):
        k,g,e,t,n,c,kd,nm,m,a,b,x,y,s,p=l.rstrip('\n').split('\t');o[k,c,t]=Cell(k,g,e,t,int(n),c,kd,nm,m,(a,b),(int(x or 0),int(y or 0)),s,p)
    return o
def load(f,col=0):
    """{(key, call, text): {arm: {round: figure}}}, flags, {.. : {arm: (cycles, instructions, misses)}}"""
    D=collections.defaultdict(lambda:collections.defaultdict(dict));F=collections.defaultdict(int);X=collections.defaultdict(lambda:collections.defaultdict(list))
    for l in open(f):
        k,q,c,t,a,fl,*y=l.rstrip('\n').split('\t');D[k,c,t][a][int(q)]=float(y[col]);F[k,c,t]|=int(fl);X[k,c,t][a].append(tuple(map(float,y[:3])))
    return D,F,X
def pct(v,q=.95):s=sorted(v);return s[min(len(s)-1,int(q*len(s)))]
def ratios(d):
    q=sorted(set(d['today'])&set(d['twin'])&set(d['new']))
    if not q:return None
    return tuple(st.median(d['new'][i]/d[a][i] for i in q) for a in('today','twin'))+(st.median(d['twin'][i]/d['today'][i] for i in q),len(q))
def limit(c):
    u=c.enc=='utf8'
    return NAMED[c.named][u][1] if c.named in NAMED else KIND[c.kind][u]
def state(c,r):
    lo,hi=min(r[:2]),max(r[:2]);L=limit(c);return 'OVER' if lo>L else 'held' if hi<=L else 'OPEN'
def judged(c):return c.state=='ok' and c.kind!='gave up' and c.named!='gain' and c.grp!='still'
def again(C,D):
    """the cells the rule times again"""
    return [i for i,c in C.items() if judged(c) and i in D and (r:=ratios(D[i])) and state(c,r)!='held']
def judge(C,D,F,X=None,rounds=3,say=print,every=False):
    R={i:ratios(D[i]) for i in C if i in D};red=[];fired=[]
    for i,c in C.items():
        if c.state in('WRONG','still-moved','lost'):red.append((c.state,c.enc,c.call,c.text,c.pat[:60]))
        elif c.state=='ok' and (i not in R or not R[i] or R[i][3]<rounds):red.append(('missing',c.enc,c.call,c.text,c.pat[:60]))
        elif c.state=='ok' and c.kind!='gave up' and F.get(i,0)&1:red.append(('answer moved',c.enc,c.call,c.text,c.pat[:60]))
    if red:say('RED %d'%len(red),*red[:8],sep='\n   ');fired.append('RED')
    ok={i for i in R if R[i] and i in C and C[i].state=='ok'};null={};still=[abs(R[i][0]-1) for i in ok if C[i].grp=='still']
    say('%-14s %5s  %-7s %-24s %-24s'%('kind','cells','noise','byte: median, largest','UTF-8: median, largest'))
    for k in KIND:
        g=[i for i in ok if C[i].kind==k];v=[abs(R[i][2]-1) for i in g]+[abs(R[i][0]-1) for i in g if C[i].grp=='still']
        if not v:continue
        null[k]=pct(v);z=[[st.mean(R[i][:2]) for i in g if judged(C[i]) and C[i].enc==e] for e in('byte','utf8')]
        say('%-14s %5d  %4.1f %%  '%(k,len(g),100*null[k])+'  '.join('%6.2f %7.2f (limit %5.1f)'%(st.median(x),max(x),KIND[k][n]) if x else '-' for n,x in enumerate(z))+('  NO SAY' if null[k]>NOSAY else ''))
    shared=sum(1 for i in ok if F.get(i,0)&2)
    if any(x>NOSAY for x in null.values()) or shared*20>len(ok):fired.append('NO VERDICT');say('noise or shared counters (%d of %d cells)'%(shared,len(ok)))
    fl=lambda c:max(FLOOR,null.get(c.kind,0));ins=lambda c:c.ins[1]/max(1,c.ins[0])
    def line(i):
        c,r=C[i],R[i];x=''
        if X and X.get(i):
            m={a:[st.median(z) for z in zip(*v)] for a,v in X[i].items()};x='; cycles an instruction %.2f -> %.2f, mispredicted %.0f -> %.0f'%(m['today'][0]/max(1,m['today'][1]),m['new'][0]/max(1,m['new'][1]),m['today'][2],m['new'][2])
        return '   %7.2f / %.2f  limit %.2f, counted %.2f  %s, %s, %s, %s  %s%s'%(r[0],r[1],limit(c),ins(c),c.named or c.kind,c.enc,c.text,{'A':'find-all','S':'one search','M':'exactly here'}[c.call],c.pat[:70],x)
    J=[i for i in ok if judged(C[i])];V={i:state(C[i],R[i]) for i in J}
    say('\nthe named texts');
    for i in sorted((i for i in ok if C[i].named),key=lambda i:(C[i].named,C[i].enc,C[i].size)):say(line(i) if C[i].named!='gain' else '   %7.4f  gain, counted %.4f  %s, %s  %s'%(R[i][0],ins(C[i]),C[i].enc,C[i].text,C[i].pat[:60]))
    for n,sel in(('M2, a named text',lambda c:c.named in NAMED),('M3, another text',lambda c:c.named not in NAMED)):
        o=sorted((i for i in J if V[i]=='OVER' and sel(C[i])),key=lambda i:-min(R[i][:2])/limit(C[i]));say('\n%s: %d OVER of %d'%(n,len(o),sum(sel(C[i]) for i in J)),*map(line,o if every else o[:40]),sep='\n')
        if o:fired.append('OWNER '+n[:2])
    say('\nM1, ordinary text at 64 KiB, the page\'s patterns, find-all');m1=False
    for t,L in M1.items():
        for e in('byte','utf8'):
            v=[st.mean(R[i][:2]) for i in ok if C[i].grp=='listed' and C[i].enc==e and C[i].call=='A' and C[i].text=='ord-%s.65536'%t and C[i].kind!='gave up']
            if v:m=st.median(v);bad=m>=L if t=='spec' else m>L;m1|=bad;say('   %-6s %-5s %3d patterns: median %.3f (mark %.2f), largest %.2f%s'%(t,e,len(v),m,L,max(v),'  OVER' if bad else ''))
    if m1:fired.append('OWNER M1')
    o=[i for i in J if V[i]=='OPEN'];say('\nOPEN: %d'%len(o),*map(line,o),sep='\n')
    if o:fired.append('OPEN')
    b=[i for i in J if ins(C[i])>limit(C[i]) and V[i]=='held'];say('\nover in instructions, held in time: %d'%len(b),*map(line,b[:20]),sep='\n')
    near=[i for i in J if V[i]=='held' and max(R[i][:2])*(1+fl(C[i]))>limit(C[i])];say('\nheld, but nearer to the limit than the noise: %d'%len(near),*map(line,near[:20]),sep='\n')
    y=[st.mean(R[i][:2]) for i in J];n=[abs(z-1)<=fl(C[i]) for i,z in zip(J,y)];say('\n%d judged cells: %d faster, %d no difference, %d slower'%(len(J),sum(z<1 and not w for z,w in zip(y,n)),sum(n),sum(z>1 and not w for z,w in zip(y,n))))
    g=[i for i in ok if C[i].kind=='gave up'];say('%d cells where a search gives up, not judged; largest %.2f'%(len(g),max((R[i][0] for i in g),default=0)))
    say('%d cells counted only (a pass over 200 M instructions)'%sum(c.state=='long' for c in C.values()))
    f=fired[0] if fired else 'ON';v={'RED':'RED: no verdict','NO VERDICT':'NO VERDICT: the same run again on a quiet box','OPEN':'NO VERDICT for the OPEN cells: time them again','ON':'ON by default'}.get(f,'BACK TO THE '+f)
    say('\nOUTCOME:',v,'' if len(fired)<2 else '(also: %s)'%', '.join(fired[1:]));return f
def selftest():
    """made-up times over the real cells: time = counted instructions times noise, then one thing planted; and the script's limits read back from the rule's text"""
    T=open(H+'/../carettime_rule.md').read();rows={l.split('|')[1].strip():[x.strip() for x in l.split('|')[2:-1]] for l in T.splitlines() if l.startswith('| ') and l.count('|')>=5};num=lambda s:float(s.replace('*','').strip());bad=0
    nm={'one match covers the text':'one match','long matches, one a line':'long matches','short matches, back to back':'short matches','no match, the end missing':'end missing','blank lines':'blank lines','CSV, quoted fields':'csv quoted','CSV, short fields':'csv short','the text ` foo `':'" foo "','the text `ab,cd` *':'"ab,cd"','"exactly here?", the needed byte missing':'exactly here'}
    for a,b in nm.items():w=tuple(map(num,rows[a]));g=NAMED[b][0]+NAMED[b][1];bad+=w!=g;w!=g and print('LIMIT',a,w,g)
    for k in KIND:w=tuple(map(num,rows[k][1:]));bad+=w!=KIND[k];w!=KIND[k] and print('LIMIT',k,w,KIND[k])
    print('limits read back from the rule: %d named, %d kinds, %d wrong'%(len(nm),len(KIND),bad));C0=cells()
    C0={i:c._replace(state='ok') if c.state=='still-moved' else c for i,c in C0.items()}
    def make(noise=.01,f=None,C=C0,rounds=3,twin=None):
        r=random.Random(3);D=collections.defaultdict(lambda:collections.defaultdict(dict))
        for i,c in C.items():
            if c.state!='ok':continue
            a,b=c.ins;b=f(c,b/a)*a if f else b;w={a_:r.gauss(1,noise) for a_ in('today','twin','new')}   # an arm's own place in memory: the same in every round
            if twin:w['twin']*=twin(c)
            for q in range(rounds):
                for arm,v in(('today',a),('twin',a),('new',b)):D[i][arm][q]=max(.05,v*w[arm]*r.gauss(1,noise/2))
        return D
    pick=lambda t:next(i for i,c in C0.items() if judged(c) and t(c));foo=pick(lambda c:c.named=='" foo "' and c.enc=='byte');mid=pick(lambda c:c.kind=='no match' and c.grp=='made' and c.text=='end-b.65536');wh=pick(lambda c:c.named=='csv quoted' and c.enc=='utf8')
    P=lambda i,x:(lambda c,r:x if (c.key,c.call,c.text)==i else r);still=pick(lambda c:c.grp=='shape')
    drop=make();del drop[mid];hurt={i:(c._replace(state='WRONG') if i==mid else c) for i,c in C0.items()};half=make(f=P(foo,3.0),twin=lambda c:1.08 if (c.key,c.call,c.text)==foo else 1);half[foo]={a:{q:v for q in range(3)} for a,v in(('today',100.),('twin',104.),('new',306.))}
    cases=[('the counted figures, 1 % noise','ON',C0,make(),{}),('noise 3 %','ON',C0,make(.03),{}),('time a fifth above the count everywhere','not ON',C0,make(f=lambda c,r:r*1.2 if c.grp!='still' else r),{}),
     ('` foo ` at 3.4','OWNER M2',C0,make(f=P(foo,3.4)),{}),('quoted CSV, UTF-8, at 4.4: under its kind, over its own','OWNER M2',C0,make(f=P(wh,4.4)),{}),('a no-match text at 4.6','OWNER M3',C0,make(f=P(mid,4.6)),{}),('the same at 3.9','ON',C0,make(.003,f=P(mid,3.9)),{}),
     ('ordinary text never under a half','OWNER M1',C0,make(f=lambda c,r:max(r,.5) if c.kind=='ordinary' else r),{}),('only the log at 0.55','OWNER M1',C0,make(f=lambda c,r:max(r,.55) if c.text.startswith('ord-log') else r),{}),
     ('a noisy box','NO VERDICT',C0,make(.12),{}),('counters shared in a tenth of the cells','NO VERDICT',C0,make(),{i:2 for n,i in enumerate(C0) if n%10==0}),
     ('over against one copy of today, within against the other','OPEN',C0,half,{}),('a cell missing','RED',C0,drop,{}),('an answer moved','RED',C0,make(),{mid:1}),('only the new search gives up','RED',hurt,make(),{}),
     ('red beats everything','RED',C0,make(.12,f=P(foo,9)),{mid:1}),('no ratio over 1.4','ON',C0,make(f=lambda c,r:min(r,1.4)),{})]
    for n,want,C,D,F in cases:
        out=[];got=judge(C,D,F,say=lambda *a,**k:out.append(a));good=got!='ON' if want=='not ON' else got==want;bad+=not good;print('%-62s %-12s %s'%(n,got,'' if good else 'WANTED '+want))
    a=again(C0,make(f=P(foo,3.4)));k=foo in a and len(a)<5;bad+=not k;print('timed again: %d cells, the planted one among them: %s'%(len(a),foo in a));print('SELFTEST','PASS' if not bad else 'FAIL %d'%bad);return bad
if __name__=='__main__':
    if '--selftest' in sys.argv:sys.exit(bool(selftest()))
    f=([x for x in sys.argv[1:] if x[:2]!='--']+[S+'/time.tsv'])[0];judge(cells(),*load(f,3 if '--ns' in sys.argv else 0),every='--all' in sys.argv)
