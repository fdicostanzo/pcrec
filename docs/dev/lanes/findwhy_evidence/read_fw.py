import sys,collections,statistics as st,hashlib
E='/home/pcrec/projects/pcrec/worktrees/findwhy/docs/dev/lanes/findwhy_evidence';sys.path.insert(0,E)
import ana,math
S='/var/tmp/pcrec-pcrec/scratch/findwhy'
M={l.split('\t')[0]:l.rstrip('\n').split('\t') for l in open(E+'/man.tsv')};X=collections.defaultdict(list)
for l in open(S+'/night.tsv'):
    f=l.rstrip('\n').split('\t');X[f[1],f[3],f[2]].append([float(z) for z in f[9:14]]);
c={k:[st.median(q[i] for q in v) for i in range(5)] for k,v in X.items()}
sp=sorted(max(q[0] for q in v)/min(q[0] for q in v)-1 for v in X.values());print('spread 7 rounds median %.3f p95 %.3f'%(sp[len(sp)//2],sp[int(.95*len(sp))]))
nl=sorted(abs(math.log(c[i,t,'K2'][0]/c[i,t,'K'][0])) for (i,t,a) in c if a=='K');print('null p95 %.4f max %.3f'%(math.expm1(nl[int(.95*len(nl))]),math.expm1(nl[-1])))
ids={k[0] for k in X};walk=[i for i in ids if M[i][1]=='walk'];NAT=ana.NAT;half=lambda i:int(hashlib.sha256(M[i][8].encode()).hexdigest(),16)%2
print('man row',M[walk[0]])
def cells(I,T,lim):
    bad=[]
    for i in I:
        a='S' if int(M[i][2])<=T else 'M'
        for t in NAT+('none','late','dense','near'):
            if (i,t,'K') in c:
                r=c[i,t,a][0]/c[i,t,'K'][0]
                if r>lim:bad.append((M[i][8],i,int(M[i][2]),a,t,r))
    return bad
print('\nlosses over 1.10 with the pick (over 2 compares), ALL walk patterns')
by=collections.defaultdict(list)
for x in cells(walk,2,1.10):by[x[1]].append(x)
for i,v in sorted(by.items(),key=lambda x:-max(y[5] for y in x[1])):
    print('\n%s half%d compares %s arm %s nk %s'%(M[i][8][:90],half(i),M[i][2],v[0][3],M[i][3:6]))
    for t in NAT+('none','dense','near'):
        if (i,t,'K') in c:print('   %-6s'%t,' '.join('%s %.2fc %.1fi %.3ftk %.1fmiss/KB'%(a,*c[i,t,a][:3],1024*c[i,t,a][3]) for a in 'KDSTM' if (i,t,a) in c))
print('\nper regime all walk:')
for T in(99,6,4,3,2,1,0):
    o=[]
    for g in('none','late','dense','near','natural'):
        x=[]
        for i in walk:
            a='S' if int(M[i][2])<=T else 'M'
            q=[c[i,t,a][0]/c[i,t,'K'][0] for t in(NAT if g=='natural' else(g,)) if (i,t,'K') in c]
            if q:x.append(ana.gm(q))
        o.append('%s %.3f'%(g,ana.gm(x)))
    b=[x for x in cells(walk,T,1.10) if x[4] in NAT];print(T,' '.join(o),'natural cells over 1.10:',len(b),'patterns',len({x[1] for x in b}))
print('compares:',collections.Counter(int(M[i][2]) for i in walk))
