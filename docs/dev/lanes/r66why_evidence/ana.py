"""r66why: reads time.tsv, pmc.tsv and count.tsv (rule: r66why_rule.md)"""
import collections,math,os,statistics as st
O='/var/tmp/pcrec-pcrec/scratch/r66time/why'+os.environ.get('OUT2','').replace('1','2')+'/';C={};T=collections.defaultdict(lambda:collections.defaultdict(dict));bad=[0,0,0]
for l in open(O+'count.tsv'):f=l.rstrip('\n').split('\t');C[f[0],f[1]]=[int(x) for x in(f[5],*f[7:])]   # matches looks true first back-true
for l in open(O+'time.tsv'):
    k,j,t,a,b,*v=l.rstrip('\n').split('\t');bad[0]+=int(b)&1;bad[1]+=int(b)>>1&1;bad[2]+=1;T[k,t][a][int(j)]=[float(x) for x in v]
def fig(i,a,col=0):
    d=T[i];J=[j for j in d['ta'] if j in d[a] and j in d['tb']];b=[(d['ta'][j][col]+d['tb'][j][col])/2 for j in J];e=[d[a][j][col]-y for j,y in zip(J,b)]
    return st.mean(b),st.mean(e),max(abs(st.mean(d['tb'][j][col]-d['ta'][j][col] for j in J)),2*st.stdev(e)/math.sqrt(len(J)))
print('readings %d, moved answers %d, shared counters %d'%(bad[2],bad[0],bad[1]))
ORD=[i for i in T if i[0][0]=='o' and C[i][1]>=1000]
print('\n== D in cycles A LOOK (+- noise), and ns; before = cycles a look')
for i in sorted(T):
    if i[0] in'flk' or not C[i][1]:continue
    L=C[i][1];b=fig(i,'zw')[0]/L;print('%-5s %-7s looks %6d first %6d hit %5.1f%%  before %8.2f (%.2f ns)'%(*i,L,C[i][3],100*C[i][2]/L,b,fig(i,'zw',3)[0]/L),' '.join('%s %+.2f+-%.2f (%+.2f ns, %+.1f ins)'%(a,fig(i,a)[1]/L,fig(i,a)[2]/L,fig(i,a,3)[1]/L,fig(i,a,1)[1]/L) for a in T[i] if a not in('ta','tb')))
print('\n== cheaper writing, against zw on the %d ordinary cells with 1,000 looks'%len(ORD))
for a in('cs','xp'):
    q=[(fig(i,a),fig(i,'zw'),C[i][1],i) for i in ORD if a in T[i]]
    if not q:continue
    lo=[i for x,z,L,i in q if x[1]<z[1]-max(x[2],z[2])];hi=[(i,round((x[1]-z[1])/L,2)) for x,z,L,i in q if x[1]-z[1]>L]
    print(a,'cells',len(q),'lower',len(lo),'higher by over 1 cycle',hi,'mean difference a look %+.2f'%st.mean((x[1]-z[1])/L for x,z,L,i in q))
print('\n== scope: the twelve ordinary patterns together, D / before')
for a in('zw','cs','cq','cb'):
    per=collections.defaultdict(list)
    for i in T:
        if i[0][0]=='o' and a in T[i]:per[i[0]].append(fig(i,a)[1]/fig(i,a)[0])
    if not per or a!='zw' and 'OUT2' in os.environ:continue
    m=[st.mean(v) for v in per.values()];print('%s %+.2f %% +- %.2f'%(a,100*st.mean(m),200*st.stdev(m)/math.sqrt(len(m))),' '.join('%s %+.1f'%(k,100*st.mean(v)) for k,v in sorted(per.items())))
print('\n== break-even: D in cycles a look by the share p of looks that find the byte')
for k,nm in(('f','forward, DFA scan'),('l','forward, landmark walk'),('k','back')):
    for how in'rc':
        for a in('zw','cs'):
            Q=sorted((100*C[i][2]/C[i][1],fig(i,a)[1]/C[i][1],fig(i,a)[2]/C[i][1],fig(i,a,2)[1]/C[i][1]) for i in T if i[0]==k and i[1][0]==how and a in T[i])
            if not Q:continue
            x=[round(p+(q-p)*u/(u-v),1) for(p,u,*_),(q,v,*_) in zip(Q,Q[1:]) if u>0>=v or u<=0<v]
            print('%-23s %s %s crosses 0 at %s %%:'%(nm,'random' if how=='r' else 'cycle ',a,x),' '.join('%.0f%%:%+.2f(%+.2f)'%(p,d,m) for p,d,_,m in Q),' noise up to %.2f; in brackets wrong guesses a look'%max(q[2] for q in Q))
P=collections.defaultdict(list)
for l in open(O+'pmc.tsv'):
    k,t,a,e,b,v=l.rstrip('\n').split('\t')
    if C[k,t][1]:P[k,t,e,a].append(float(v)/C[k,t][1])
N={'35':'store forwards','224':'forwards refused','1000001a0':'slots empty, front end','100001ea0':'slots empty, back end','8b':'L2 BTB overrides','91':'decoder resteers','96':'restarts','129':'loads dispatched','a2d6':'no retire: load','2d6':'no retire: any wait','1d6':'no retire: empty','a9':'op queue empty','cycles':'cycles'}
print('\n== raw counters a look (4 layouts, explaining only)')
for k,t in(('o003','spec'),('o003','log'),('o017','spec'),('o024','spec'),('o016','spec')):
    for e in N:
        r={a:st.mean(v) for(K,U,G,a),v in P.items() if(K,U,G)==(k,t,e)}
        if r:print('%s %-5s %-24s'%(k,t,N[e]),' '.join('%s %.2f'%z for z in r.items()))
c=fig(('c1','all-x'),'zw') if ('c1','all-x') in T else (0,-1,0)
print('\nNO VERDICT' if bad[0] or 20*bad[1]>bad[2] or c[1]>=-c[2] else '\nREADABLE')
