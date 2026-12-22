import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from lab import *; import math
gm=lambda r: math.exp(sum(map(math.log,r))/len(r))
for n in('byte_N_NG','utf8_N_NG','ub_N_NG'):
    Q=pickle.load(open(D+'price_%s.pkl'%n,'rb'))
    for f in sorted({q[1] for q in Q})+['ALL']:
        q=[x for x in Q if f in(x[1],'ALL')]
        raw=[max(x[3],.02)/max(x[2],.02) for x in q]; ev=[1.0 if x[3]>x[2] and x[3]-x[2]<=.05 else r for x,r in zip(q,raw)]
        print(n,f,len(q),'raw x%.4f'%gm(raw),'as written (small = even) x%.4f'%gm(ev),'' if gm(raw)<=1.02 else '  <-- raw over 1.02')
    print('  json worst',sorted([(round(x[3]/x[2],2),round(x[2],3),round(x[3],3),x[0]) for x in Q if x[1]=='json'],key=lambda x:-x[0])[:7])
