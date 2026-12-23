import random,sys,subprocess
R='/var/tmp/pcrec-pcrec/scratch/crit-eqclass'; W=R+'/.coord/w'
random.seed(5); mv=0; bad=0; done=0
import itertools
S=[''.join(t) for n in range(0,5) for t in itertools.product('abcd',repeat=n)]
open(W+'/r.subj','w').write('\n'.join(S)+'\n')
for it in range(80):
    u=[random.choice('abcd') for _ in range(random.randint(1,2))]; at=random.randint(0,len(u)); g=random.sample('abcd',random.choice([2,3]))
    m=lambda x:''.join(u[:at])+(x[0] if len(x)==1 else '['+''.join(sorted(x))+']')+''.join(u[at:])
    c=random.randint(1,len(g)-1); b=[m(g[:c]),m(g[c:]),random.choice([u[0]+'*','['+u[0]+g[0]+']*','(?:'+u[0]+'?)'+g[0]+'*'])]
    b+=[m(g)] if len(g)==2 or random.random()<.4 else [m([g[0],g[2]]),m([g[1]])]
    for _ in range(random.randint(0,3)): b.insert(random.randint(0,len(b)),''.join(random.choice('abcd') for _ in range(random.randint(1,4))))
    p='('+'|'.join(b)+')(?=.?$)' if it%2 else '|'.join(b)
    open(W+'/r.pat','w').write(p)
    r=subprocess.run(['python3','-I',R+'/kit/oracle.py','--bins','subject,both','--args','-e utf8 --engine=vm',W+'/r.pat',W+'/r.subj'],capture_output=True,text=True)
    done+=1
    if r.returncode: bad+=1; print(p,r.stdout[-300:],r.stderr[-300:])
    open(W+'/r.rxt','w').write('pattern '+p+'\n')
    o=[]
    for x in(R+'/subject/build/pcrec-harness',R+'/bin/both'):
        subprocess.run([x,'-e','utf8','--engine=vm','--features','all','-p','rx','-o','x.c',W+'/r.rxt'],cwd=W+'/d1',capture_output=True); o.append(open(W+'/d1/x.c').read())
    mv+=o[0]!=o[1]
print('patterns',done,'bad',bad,'moved by the fix',mv,'subjects each',len(S))
