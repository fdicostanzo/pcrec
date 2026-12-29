import subprocess,os,sys
S='/var/tmp/pcrec-pcrec/scratch/k271/';env=dict(os.environ,PCREC_DFA_BUILD_TRACE='1')
R=[l.rstrip('\n').split('\t') for l in open(S+'g1.base.tsv')]
R=[r for r in R if 'sel1' in r[6]]
T3=[r'^(?:\p{L}{1,17} ){2}|(?:\p{L}{1,8} ){2}',r'(?:^|\s)\p{L}+.*x.{0,33}',r'(?:\p{L}+|^a)(?:\p{L}{1,26} ){2}']
I=[(36635e6-865e6),(24287e6-592e6),(83367e6-3615e6)]
D=[(I[i],'utf8',T3[i]) for i in range(3)]+[(float(r[1])-float(r[2]),r[9],r[10]) for r in R]
X=[];Y=[]
for y,e,p in D:
    q=subprocess.run([S+'borrow.e53bd132/build/pcrec','-e',e,'-p','rx','-o','/dev/null','--pattern',p],capture_output=True,env=env).stderr.decode('latin1').split('DFABUILD\tattempt=0')
    c=[l.split('\t')[1:] for l in q[1].split('\n') if l.startswith('CUM')]
    if not c:continue
    v=[float(x) for x in c[-1][1:]];X.append(v);Y.append(y)
    print('%8.0fM'%(y/1e6),c[-1][0],*['%.2fM'%(x/1e6) for x in v],p[:80])
import numpy as np
A=np.array(X);A=np.c_[A[:,0],A[:,1],A[:,3]];y=np.array(Y);w=1/y
c=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0];print('per walk, step, transition',c);print('fit/actual',np.round(A@c/y,2))
