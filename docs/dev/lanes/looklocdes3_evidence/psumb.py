import sys,pickle,math,collections; Z='/var/tmp/pcrec-pcrec/scratch/looklocdes3/'
g=lambda v:math.exp(sum(map(math.log,v))/len(v)) if v else 0
for pop in sys.argv[1:]:
    R=[r for r in pickle.load(open(Z+'pair2_%s.pkl'%pop,'rb')) if not isinstance(r[2],str)]; arms=list(R[0][2]); base=arms[0]
    print('==',pop,'cells',len(R),'answers differ',sum(len({v[1] for v in r[2].values()})>1 for r in R),'base',base)
    grp=collections.OrderedDict()
    for r in R: grp.setdefault(r[1].split('/')[-1],[]).append(r)
    grp['ALL']=R
    for n,q in grp.items():
        o=[n.ljust(8)]
        for a in arms[1:]:
            v=[max(r[2][a][0],1e-4)/max(r[2][base][0],1e-4) for r in q]; L=[(x,r) for x,r in zip(v,q) if x>1.05]
            un=[1 for x,r in L if r[2][a][2]*r[2][a][3]<=r[2][base][2]*r[2][base][3]]
            o.append('%s lose %d (unexpl %d) gain %d mean x%.3f worst x%.2f'%(a,len(L),len(un),sum(x<.95 for x in v),g(v),max(v)))
        print(' | '.join(o))
