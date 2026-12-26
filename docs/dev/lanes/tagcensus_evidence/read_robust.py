"""does the stub/table/code arm copy the match span with ONE 16-byte load of the window two 8-byte stores just wrote?  joined to the night's cycles"""
import sys,re,subprocess,collections,statistics as st
sys.path.insert(0,'/home/pcrec/projects/pcrec/worktrees/tagcensus/docs/dev/lanes/tagcensus_evidence')
import ana
S=ana.S;P,D,M,red,sh=ana.load(S+'/time.tsv',S+'/b.build.tsv',0);P2,I,_,_,_=ana.load(S+'/time.tsv',S+'/b.build.tsv',1)
v=lambda k,t,a:st.median(D[k,t][a].values());ins=lambda k,t,a:st.median(I[k,t][a].values())
W={}
for k,r in P.items():
    if 'code' not in r['arms'].split() or r['src']=='brief':continue
    for a in('today','stub','table','code'):
        z=subprocess.run(['objdump','-d','--no-show-raw-insn',f'{S}/b/{k}/{a}.o'],capture_output=True,text=True).stdout
        fs=re.split(r'\n(?=[0-9a-f]+ <)',z)
        w=False
        for x in fs:
            if not re.match(r'[0-9a-f]+ <%s_(_?search|search_run)'%a,x):continue
            for q in re.split(r'call +[0-9a-f]+ <%s_prefilter'%a,x)[1:]:
                h=q.split('\n')[:16]
                w|=any(re.search(r'\t(movdq[au]|movap[sd]|movup[sd]) +(0x[0-9a-f]+)?\(%rsp\),%xmm',l) for l in h)
        W[k,a]=w
print('arms with the wide copy:',{a:sum(W[k,a] for k in P if (k,a) in W) for a in('today','stub','table','code')},'of',len({k for k,_ in W}))
json=W
def show(name,sel):
    if len(sel)<3:print(name,len(sel),'too few');return
    q=lambda x:(st.median(x),sorted(x)[len(x)//10],sorted(x)[9*len(x)//10])
    print('%-58s n %3d  median %.2f p10 %.2f p90 %.2f'%(name,len(sel),*q(sel)))
G=('dense','record','sparse','prose','log','csv')
cells=[(k,t) for (k,t) in D if (k,'stub') in W and t in G and M[k,t]>=20]
for a in('stub','table','code'):
    for w in(True,False):
        c=[x for x in cells if W[x[0],a]==w]
        show(f'{a} wide={w}: cycles over today',[v(*x,a)/v(*x,'today') for x in c]);show(f'{a} wide={w}: instructions over today',[ins(*x,a)/ins(*x,'today') for x in c])
        show(f'{a} wide={w}: extra cycles a match, {a} - today',[(v(*x,a)-v(*x,'today'))/M[x] for x in c])
print('same pattern, one of two arms wide:')
for a,b in(('stub','code'),('stub','table'),('table','code')):
    for x,y in((a,b),(b,a)):
        c=[z for z in cells if W[z[0],x] and not W[z[0],y]];show(f'  {x} wide, {y} not: cycles a match {x}-{y}',[(v(*z,x)-v(*z,y))/M[z] for z in c]);show('     instructions a match',[(ins(*z,x)-ins(*z,y))/M[z] for z in c])
    c=[z for z in cells if W[z[0],a]==W[z[0],b]];show(f'  {a},{b} alike: cycles a match {a}-{b}',[(v(*z,a)-v(*z,b))/M[z] for z in c])
L=[k for k in P if P[k]['pat'] in('(a(b)?)','(a)(a)*','(a)(b)?(c)?','(a)?a','(x)(y)?(z)','(\\\\d)(\\\\d)?$','(a|ab)(c|bcd)','(?:()|a){1,3}?b','(?:^(a)|b)(?1)','([a-z]+)([0-9]*)$')]
for k in L:print(P[k]['pat'],k,{a:W[k,a] for a in('today','stub','table','code')})
print('--- test 1 and 2, robustness (reported, not the verdict)')
MA=('dense','record','long');NA=('prose','log','csv')
def grp(k,g,f):
    x=[f(k,t) for t in g if (k,t) in M and M[k,t]>0];return st.median(x) if x else None
K=[k for k in P if (k,'stub') in W]
def t1(ks,q=None):
    vv=(lambda k,t,a:D[k,t][a][q]) if q is not None else v
    o=[]
    for g in(MA,NA):
        x=[y for y in(grp(k,g,lambda k,t:1-vv(k,t,'stub')/vv(k,t,'today')) for k in ks) if y is not None];o.append((round(100*st.median(x),1),len(x)))
    return o
print('all',t1(K));[print('round',q,t1(K,q)) for q in range(3)]
nw=[k for k in K if not W[k,'stub']];print('without the 16 wide',t1(nw))
import random
x=[y for y in(grp(k,NA,lambda k,t:1-v(k,t,'stub')/v(k,t,'today')) for k in K) if y is not None];r=random.Random(1)
b=sorted(st.median(r.choices(x,k=len(x))) for _ in range(4000));print('natural median, resampled patterns 5%%..95%%: %.1f .. %.1f'%(100*b[200],100*b[3800]))
print('natural patterns by share: under 0: %d, 0-10%%: %d, 10-30%%: %d, over 30%%: %d'%(sum(y<0 for y in x),sum(0<=y<.1 for y in x),sum(.1<=y<.3 for y in x),sum(y>=.3 for y in x)))
z=[(M[k,t]/ (16384 if t=='sparse' else 32768)*1024,1-v(k,t,'stub')/v(k,t,'today'),1-v(k,t,'code')/v(k,t,'today')) for (k,t) in D if t in NA and k in set(K) and M[k,t]>0]
for lo,hi in((0,.5),(.5,5),(5,30),(30,1e9)):
    c=[q for q in z if lo<=q[0]<hi];print('natural cells, matches a KB %s..%s: %d, share median %.1f %%, code gain %.1f %%'%(lo,hi,len(c),100*st.median(q[1] for q in c),100*st.median(q[2] for q in c)) if c else '')
sz=[[int(y) for y in P[k]['size'].split()] for k in K];print('bytes (text+data) against today, median: stub %+d table %+d code %+d; worst table %+d code %+d; ratio code %.3f table %.3f'%(*[st.median(s[i]-s[0] for s in sz) for i in(2,3,4)],max(s[3]-s[0] for s in sz),max(s[4]-s[0] for s in sz),st.median(s[4]/s[0] for s in sz),st.median(s[3]/s[0] for s in sz)))
print(P[K[0]]['arms'],P[K[0]]['size'])
