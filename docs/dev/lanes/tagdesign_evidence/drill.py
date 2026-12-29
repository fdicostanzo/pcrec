"""the timing rule of tag_design.md section 6 as code, run on made-up outcomes and on this study's own counts.   drill.py  (exit 1 if a made-up outcome gets another verdict than the one written beside it)
A group: {regime: cell}. cell = null: {pattern: TODAY2/TODAY}, tag: {pattern: (TAGGED/TODAY, slower again in the re-run?)} ; ratio None = today gave up and the DFA answered; 'WRONG' = answers differ, or the DFA gave up.
Row 4's bar: 0.80 (four or more moving groups) or 0.95 (fewer) where matches are frequent; 1.00 where they are RARE (sparse = one match in 4 KB of prose, none = no match): r413 C1.
instr_sparse.txt is review r413's count of the sparse regime (docs/dev/reviews/2026-12-29-r413-tagdesign2/files/sparse_run.py, on APPROACH.md), the only regime instr.py has no mode for."""
import os,sys,csv,statistics as st
H=os.path.dirname(os.path.abspath(__file__));MIN=10;WITH=('dense','record','sparse','long4K','long64K','separators');RARE=('sparse','none')
def p95(x):x=sorted(x);return x[min(len(x)-1,int(.95*len(x)))]
def rule(G,many,oversize=()):
    n=len({p for c in G.values() for p in c['tag']}|set(oversize));note=[];bar=.80 if many else .95;und=[];slow=[]
    for r,c in G.items():
        for p,(x,again) in c['tag'].items():
            if x=='WRONG':return 'RED',['1: %s, %s'%(p,r)]
            if x is None:note.append('today gave up, a win of its own: %s, %s'%(p,r))
    if n<MIN:return 'REPORTED',['2: %d patterns'%n]
    if len(oversize)*4>n:return 'HIS',['3: %d of %d patterns decline on size'%(len(oversize),n)]
    mid=[]
    for r,c in G.items():
        nul=[x for p,x in c['null'].items() if p not in oversize];fl=max(1.044,1+p95([abs(x-1) for x in nul]))
        if abs(st.median(nul)-1)>.01 or fl>1.06 or st.median(x*1.06 for x in nul)<=1.044:und.append(r);continue      # row 0's control: a second TODAY arm times 1.06
        T={p:v for p,v in c['tag'].items() if p not in oversize and v[0] is not None}
        b=1.0 if r in RARE else bar
        if (r in WITH or r in RARE) and len(T)>=MIN and st.median(x for x,_ in T.values())>b:mid.append('4: %s middle %.3f over %.2f'%(r,st.median(x for x,_ in T.values()),b))
        slow+=['6: %s, %s %.2f'%(p,r,x) for p,(x,again) in T.items() if x>fl and again]
    if mid:return 'STAYS',mid
    if und:return 'UNDECIDED',['5: '+', '.join(und)]+slow
    if slow:return 'HIS',slow+note
    return 'ON',['7']+note
R=('dense','record','sparse','none','long4K','long64K','separators')
def cell(tag,noise=.008,shift=0,n=20):
    nul={'p%d'%i:1+shift+noise*((i%5)-2)/2 for i in range(n)};return {'null':nul,'tag':tag}
def G(base=.45,n=20,**over):
    g={r:cell({'p%d'%i:((1.0 if r=='none' else base+.02*(i%5)),False) for i in range(n)},n=n) for r in R}
    for r,f in over.items():f(g[r])
    return g
put=lambda p,x,again=True:lambda c:c['tag'].__setitem__(p,(x,again))
def many_(xs):
    def f(c):
        for i,x in enumerate(xs):c['tag']['p%d'%i]=(x,True)
    return f
noisy=lambda c:c.__setitem__('null',{p:1+.09*((i%5)-2)/2 for i,p in enumerate(c['null'])})
false=lambda c:c.__setitem__('null',{p:1.03 for p in c['null']})
D=[('the expected win: every pattern at about half','ON',G(),True,()),
('a loss: the middle at 1.10','STAYS',G(1.06),True,()),
('a gain too small for a group with many moving groups (0.88)','STAYS',G(.84),True,()),
('the same 0.88 with fewer than four','ON',G(.84),False,()),
('a false null: TODAY against itself reads 3 % apart in every regime','UNDECIDED',G(**{r:false for r in R}),True,()),
('one noisy regime (null 9 %), all else a win','UNDECIDED',G(sparse=noisy),True,()),
('the same, but another regime is a decided loss','STAYS',G(sparse=noisy,dense=many_([1.1]*20)),True,()),
('a group of one pattern, a win','REPORTED',G(n=1),True,()),
('a group of two, one of them slow','REPORTED',G(n=2,dense=put('p1',1.3)),True,()),
('one pattern 1.10 on one regime, again in the re-run','HIS',G(dense=put('p3',1.10)),True,()),
('the same, gone in the re-run','ON',G(dense=put('p3',1.10,False)),True,()),
('one pattern slower only where nothing matches','HIS',G(none=put('p3',1.30)),True,()),
('seven of twenty slower, the middle fine','HIS',G(dense=many_([1.2]*7)),True,()),
('today gives up on one text, the DFA answers','ON',G(dense=put('p3',None,False)),True,()),
('the DFA gives up, or an answer differs','RED',G(long64K=put('p3','WRONG')),True,()),
('two of twenty too large, so they stay as they are','ON',G(dense=lambda c:(put('p1',1.0)(c),put('p2',1.0)(c))),True,('p1','p2')),
('eight of twenty too large','HIS',G(),True,tuple('p%d'%i for i in range(8))),
('only the rare regime (one match in 4 KB) over 0.80, under 1.00','ON',G(sparse=many_([.9]*20)),True,()),
('only the rare regime at 1.02','STAYS',G(sparse=many_([1.02]*20)),True,())]
bad=0
for why,want,g,m,big in D:v,n=rule(g,m,big);bad+=v!=want;print('ok ' if v==want else 'NOT AS WRITTEN',v,why,'; '.join(n)[:110],sep='\t')
# this study's counts as if they were times, plain and with a third of each gain given back (12-26: four patterns gave back a tenth to a third); the patterns with four or more moving groups
FEW={'kv','comma-2','nested-ab','kv-loop','loops-3','py-trace','userpass'}
def rows(f):return [r for r in csv.reader(open(f'{H}/instr_{f}.txt'),delimiter='\t')][1:]
for lab,b in(('counts as they are',0),('a third of each gain given back',1/3)):
    g={};x=lambda r:(lambda v:(v+(1-v)*b if v<1 else v))(float(r[6]));skip=lambda n:any(n.startswith(k+',') or n==k for k in FEW) or n.startswith('words \\s') or n.startswith('kv-loop') or n.startswith('loops-3') or n.startswith('py-trace')
    for reg,f in(('dense','findall'),('record','record'),('sparse','sparse'),('none','none')):
        g[reg]={r[0]:x(r) for r in rows(f) if not skip(r[0]) and (reg!='none' or r[1]=='0')}
    for r in rows('long'):
        if not skip(r[0]):g.setdefault('separators' if 'only commas' in r[0] else 'long4K' if r[0].endswith(' 4K') else 'long64K',{})[r[0]]=None if 'gives up' in r[-1] else x(r)
    G2={k:{'null':{p:1.0 for p in v},'tag':{p:(y,True) for p,y in v.items()}} for k,v in g.items()};v,n=rule(G2,True);print('-',v,'the large patterns: '+lab,'; '.join(n),sep='\t')
    print('  middles',' '.join('%s %.3f (%d)'%(k,st.median(y for y in c.values() if y is not None),sum(y is not None for y in c.values())) for k,c in g.items()),sep='\t')
sys.exit(bool(bad))
