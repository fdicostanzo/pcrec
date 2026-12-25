"""carries out VERDICT_RULE.md on time.tsv, facts.tsv, size.tsv, vm.tsv, answers.tsv.  usage: ana.py [DIR] | ana.py --selftest"""
import sys,os,re,math,collections,random,tempfile
from statistics import median as med
E=os.path.dirname(os.path.abspath(__file__));NAT=('prose','log','csrc');SRCH,HERE='time','here'
FACTS=['states','fwd','classes','stay','distinct','changes','surprise']
R=open(E+'/VERDICT_RULE.md').read();CH=re.search(r'^choose: (.*)$',R,re.M)[1].split();JU=re.search(r'^judge: (.*)$',R,re.M)[1].split()
def rows(f):return [l.rstrip('\n').split('\t') for l in open(f)]
def pct(v,q):v=sorted(v);return v[min(len(v)-1,int(q*len(v)))] if v else 0.
def rank(v):
    o=sorted(range(len(v)),key=lambda i:v[i]);r=[0]*len(v);i=0
    while i<len(o):
        j=i
        while j+1<len(o) and v[o[j+1]]==v[o[i]]:j+=1
        for q in range(i,j+1):r[o[q]]=(i+j)/2
        i=j+1
    return r
def rho(a,b):
    a,b=rank(a),rank(b);x,y=sum(a)/len(a),sum(b)/len(b);d=math.sqrt(sum((i-x)**2 for i in a)*sum((j-y)**2 for j in b));return sum((i-x)*(j-y) for i,j in zip(a,b))/d if d else 0.
def main(D,P=print):
    raw=collections.defaultdict(list);red=[];gave=collections.defaultdict(set);res={}
    for f in rows(D+'/time.tsv'):
        k,mode,_,t,form=f[:5];m=int(f[7]);fl=int(f[9]);t=t[len(k)+1:] if t.startswith(k+'.') else t
        if form=='vm' and m<0:gave[k].add((mode,t))
        elif fl:red.append((k,mode,t,form,fl))
        raw[mode,k,t,form].append([float(x) for x in f[10:14]])
    ks={k for _,k,_,_ in raw}
    if red:P('RED: answers or counters',len(red),red[:5]);return dict(red=1)
    short=[q for q,v in raw.items() if len(v)!=3]
    P('patterns',len(ks),'cells with other than 3 rounds',len(short),short[:3])
    if ks!=set(CH)|set(JU) or short:P('POPULATION: not the 34 patterns of the rule at 3 rounds; no verdict');return dict(red=1)
    val={q:[med(x[i] for x in v) for i in range(4)] for q,v in raw.items()}
    h=rows(D+'/facts.tsv');F={r[0]:dict(zip(h[0][1:-1],map(float,r[1:-1]))) for r in h[1:]}
    st={}
    for f in rows(D+'/answers.tsv'):
        if f[1]=='text' and f[3]=='count':st[f[0],f[2][len(f[0])+1:] if f[2].startswith(f[0]+'.') else f[2]]=float(f[6])
    P('\nVM: frameless stamp per pattern (1 = no resume stack):',' '.join(f'{r[0]}={r[1]}' for r in rows(D+'/vm.tsv')))
    for mode in(SRCH,HERE):
        cells=[(k,t) for m,k,t,f in val if m==mode and f=='today' and t not in('g1','g2') and(mode==HERE or st[k,t]>=.05)]+([(k,'g1') for m,k,t,f in val if m==HERE==mode and t=='g1' and f=='today'])
        c=lambda k,t,f,i=0:val[mode,k,t,f][i]
        nul={x:max(abs(math.log(c(*x,f)/c(*x,'today'))) for f in('again','today2')) for x in cells};pb=pct(list(nul.values()),.95)
        P(f'\n===== {"search" if mode==SRCH else "match-here"}: {len(cells)} counted cells, {len({k for k,_ in cells})} patterns; null 95th percentile {100*(math.exp(pb)-1):.1f} %')
        for f in('again','today2'):P(f'  null {f}/today median {math.exp(med([math.log(c(*x,f)/c(*x,"today")) for x in cells])):.3f}')
        if math.exp(pb)-1>.15:P('  TOO NOISY: no verdict');res[mode]='noisy';continue
        lb=max(math.log(1.05),pb);band={x:max(lb,nul[x]) for x in cells};lr=lambda x,a,b:math.log(c(*x,a)/c(*x,b))
        by=collections.defaultdict(list)
        for x in cells:by[x[0]].append(x)
        pm={(k,a,b):med([lr(x,a,b) for x in v]) for k,v in by.items() for a,b in(('code','today'),('code','rows'),('rows','today'),('codenj','code'),('flat','rows'),('vm','code'),('vm','today'))}
        ctl=math.exp(med([pm[k,'rows','today'] for k in by]));P(f'  control rows/today, median over patterns {ctl:.3f}',"" if .9<=ctl<=1.1 else 'OUTSIDE 0.90 to 1.10: code/today is mixed with the generator')
        P('  pattern     fwd  code/today code/rows rows/today codenj/code flat/rows vm/code vm/today | code/today by text, * = outside the band | misses today code')
        for k in sorted(by,key=lambda k:(F[k]['fwd'],k)):
            P(f'  {k:10} {F[k]["fwd"]:4.0f} '+' '.join(f'{math.exp(pm[k,a,b]):9.2f}' for a,b in(('code','today'),('code','rows'),('rows','today'),('codenj','code'),('flat','rows'),('vm','code'),('vm','today')))+' | '+' '.join(f'{t}={math.exp(lr((k,t),"code","today")):.2f}{"*" if abs(lr((k,t),"code","today"))>band[k,t] else ""}' for _,t in by[k])+f' | {med([c(*x,"today",2) for x in by[k]]):.2f} {med([c(*x,"code",2) for x in by[k]]):.2f}')
        P('  Spearman of the pattern medians with each fact (description only):')
        for a,b in(('code','rows'),('code','today')):P(f'    {a}/{b}: '+' '.join(f'{f}={rho([F[k][f] for k in by],[pm[k,a,b] for k in by]):+.2f}' for f in FACTS))
        for b in('today','rows'):
            dec={x:(-1 if lr(x,'code',b)<0 else 1) for x in cells if abs(lr(x,'code',b))>band[x]}
            wins=[k for k in by if pm[k,'code',b]<-lb];loss=[k for k in by if pm[k,'code',b]>lb]
            P(f'  code against {b}: decided cells {len(dec)}, code faster in {sum(v<0 for v in dec.values())}; patterns won {len(wins)}, lost {len(loss)}: {" ".join(sorted(loss))}')
            cond=[('always',lambda k:True),('never',lambda k:False)]
            for f in FACTS:
                v=sorted({F[k][f] for k in CH})
                for lo,hi in zip(v,v[1:]):
                    z=(lo+hi)/2
                    cond+=[(f'{f} <= {z:.4g}',lambda k,f=f,z=z:F[k][f]<=z),(f'{f} >= {z:.4g}',lambda k,f=f,z=z:F[k][f]>=z)]
            right=lambda g,half:sum((v<0)==g(x[0]) for x,v in dec.items() if x[0] in half);nd=lambda half:sum(x[0] in half for x in dec)
            nm,g=max(cond,key=lambda q:right(q[1],CH));n=nd(JU);r=right(g,JU);al,ne=right(cond[0][1],JU),right(cond[1][1],JU)
            worst=max([(math.exp(lr(x,'code',b)),x) for x in cells if x[0] in JU and g(x[0]) and x[1] in NAT],default=(0,None))
            a=n>=10 and r>=.8*n;bb=worst[0]<=1.10;cc=nm in('always','never') or r>max(al,ne)
            P(f'    chosen: {nm} (right in {right(g,CH)} of {nd(CH)}); judged: {r} of {n} [always {al}, never {ne}]; worst natural text {worst[0]:.2f} {worst[1]}; (a) {a} (b) {bb} (c) {cc}')
            v=nm if a and bb and cc else 'no condition does it';P(f'    VERDICT code against {b}, {mode}: {v}');res[mode,b]=v
            if b=='today':
                near=[k for k in wins if pm[k,'vm','code']<=math.log(1.1) and not any(m==mode and t in [q[1] for q in by[k]] for m,t in gave[k])]
                gr={k:(val[SRCH,k,'g4','vm'][0]/val[SRCH,k,'g1','vm'][0] if (SRCH,k,'g4','vm') in val else None) for k in ks}
                safe=[k for k in near if not gave[k] and(gr[k] is None or gr[k]<1.5)]
                P(f'  VM over the {len(wins)} patterns code wins: near {len(near)} ({" ".join(near)}); near and safe {len(safe)} ({" ".join(safe)})')
                w=len(wins)
                res[mode,'vm']=('no pattern won' if not w else 'near on most: an engine choice' if mode==HERE and 2*len(near)>w else 'an engine CHOICE, not a new form' if mode==SRCH and 2*len(safe)>w else 'near on most, not safe: needs a proof that a retry is short' if mode==SRCH and 2*len(near)>w else 'a new form: the VM is not near')
                P('  VERDICT vm,',mode+':',res[mode,'vm'])
                if mode==SRCH:P('  VM cycles a byte, g4 over g1 (4 = quadratic):',' '.join(f'{k}={v:.1f}' for k,v in sorted(gr.items()) if v),'; gave up on:',' '.join(f'{k}:{t}' for k in gave for _,t in sorted(gave[k])))
    z=collections.defaultdict(dict)
    for k,f,s,b,ij in rows(D+'/size.tsv'):z[f][k]=(float(s),int(b),int(ij))
    P('\ngcc -O2, whole file, against today: median (worst); objects have the search and match-here entries')
    for f in('code','codenj','rows','flat','vm'):
        q=[(z[f][k][0]/z['today'][k][0],z[f][k][1]/z['today'][k][1]) for k in z[f]];P(f'  {f:7} seconds {med([a for a,_ in q]):.2f} ({max(a for a,_ in q):.2f})  bytes {med([b for _,b in q]):.2f} ({max(b for _,b in q):.2f})  files with an indirect jump {sum(z[f][k][2]>0 for k in z[f])}')
    return res
def fake(D,how):
    """made-up data with a known answer"""
    rng=random.Random(how);ks=CH+JU;S='/var/tmp/pcrec-pcrec/scratch/jumptab'
    fa=open(D+'/facts.tsv','w');fa.write('key\t'+'\t'.join(FACTS)+'\tpattern\n');fw={}
    order=[k for p in zip(CH,JU) for k in p]
    for i,k in enumerate(order):fw[k]=2+i;fa.write(f'{k}\t'+'\t'.join(map(str,[rng.randrange(4,99),2+i]+[round(rng.random(),3) for _ in range(5)]))+'\tx\n')
    fa.close();T=[*NAT,'pred','scram','rare','g1','g2','g4']
    with open(D+'/answers.tsv','w') as o:
        for k in ks:
            for t in T:o.write(f'{k}\ttext\t{t if t in NAT else k+"."+t}\tcount\t1\tok\t{0.001 if t=="rare" else .5}\t.1\n')
    with open(D+'/vm.tsv','w') as o:o.writelines(f'{k}\t1\tnone\t0\t0\n' for k in ks)
    with open(D+'/size.tsv','w') as o:o.writelines(f'{k}\t{f}\t.1\t{9000 if f=="code" else 6000}\t0\n' for k in ks for f in('today','today2','code','codenj','rows','flat','vm'))
    nz=.3 if how=='noisy' else .01
    with open(D+'/time.tsv','w') as o:
        for r in range(3):
            for k in ks:
                for m in('time','here'):
                    for t in T:
                        if m=='here' and t in('rare','g2','g4'):continue
                        rnd=random.Random(f'{k}{m}{t}')
                        for f in('today','again','today2','code','codenj','rows','flat','vm'):
                            c=5.
                            if f in('code','codenj'):c*={'line':.7 if fw[k]<=21 else 1.4,'always':.7,'none':rnd.choice([.6,1.6]),'noisy':.7,'red':1,'natural':.7 if t not in NAT or k!='xy' else 1.3}[how]
                            if f=='vm':c*=(.72 if how in('line','always') else 1.5)*({'g2':2,'g4':4}.get(t,1) if how=='always' else 1)
                            c*=math.exp(rng.gauss(0,nz));fl=4 if how=='red' and f=='code' and k=='xy' else 0
                            o.write('\t'.join(map(str,[k,m,r,t if t in NAT else k+'.'+t,f,9,5,3,'ab',fl,c,2*c,.1,c/5]))+'\n')
def selftest():
    bad=0
    for how,want in(('line',{('time','today'):r'fwd <= 2[01]',('here','rows'):r'fwd <= 2[01]',('time','vm'):'CHOICE'}),('always',{('time','today'):'always',('here','today'):'always',('time','vm'):'needs a proof',('here','vm'):'engine choice'}),
                    ('none',{('time','today'):'no condition',('here','rows'):'no condition'}),('natural',{('time','today'):'no condition',('time','vm'):'new form'}),('noisy',{'time':'noisy','here':'noisy'}),('red',{'red':'1'})):
        base='/var/tmp/pcrec-pcrec/scratch/jumptab';D=tempfile.mkdtemp(prefix='fake_',dir=base);fake(D,how);L=[];r=main(D,lambda *a:L.append(' '.join(map(str,a))))
        ok=all(re.search(v,str(r.get(k,''))) for k,v in want.items());bad+=not ok;print(how,'ok' if ok else 'WRONG',{k:r.get(k) for k in want})
        if not ok:print('\n'.join(L))
    print('selftest','GREEN' if not bad else 'RED');return bad
if __name__=='__main__':
    if '--selftest' in sys.argv:sys.exit(selftest())
    main(sys.argv[1] if len(sys.argv)>1 else '/var/tmp/pcrec-pcrec/scratch/jumptab')
