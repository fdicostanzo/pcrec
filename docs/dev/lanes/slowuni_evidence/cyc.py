#!/usr/bin/env python3
"""Random recursive patterns and random class patterns: exit code, stderr and C text of two compilers.

cyc.py PCREC_A PCREC_B SEED N, with SCRATCH an existing directory: three compiles a pattern (auto, vm, no spliced calls)."""
import random,subprocess,sys,os,tempfile,concurrent.futures as cf
A,B,seed,N=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); R=random.Random(seed)
def atom(n):
    r=R.random()
    if r<.45: return '(?&g%d)'%R.randint(1,n)
    if r<.6: return R.choice('abc')*R.randint(1,3)
    if r<.7: return '[%s]'%''.join(R.sample('acegikmoqsuwy',R.randint(2,7)))
    if r<.78: return '(?:%s|%s)'%(atom(n),atom(n))
    if r<.86: return '(?:%s)%s'%(atom(n),R.choice(['?','*','+','{2}','{0,3}','{0}']))
    if r<.92: return '(?=%s)'%atom(n)
    return R.choice('xyz')
def body(n): return '|'.join(''.join(atom(n) for _ in range(R.randint(1,3))) for _ in range(R.randint(1,3)))
def pat():
    if R.random()<.2:
        return '(x)\\1'+''.join('[%s]%s'%(''.join(R.sample('acegikmoqsuwyACEGI0',R.randint(3,9))),R.choice(['','','+','*?','{2,5}'])) for _ in range(R.randint(5,60)))
    n=R.randint(1,9); b=['(?<g%d>%s)'%(i,body(n)) for i in range(1,n+1)]; R.shuffle(b)
    return ('(?(DEFINE)%s)'%''.join(b) if R.random()<.7 else ''.join(b))+'(?&g%d)'%R.randint(1,n)+R.choice(['','x','$'])
def run(b,p,extra,d):
    o=d+'/o.c'
    if os.path.exists(o): os.unlink(o)
    try: r=subprocess.run([b,'-p','rx','--features','all',*extra,'-o',o,'--pattern',p],capture_output=True,timeout=20)
    except subprocess.TimeoutExpired: return ('TIMEOUT',)
    return (r.returncode,r.stderr.replace(b.encode(),b''),open(o,'rb').read() if os.path.exists(o) else b'')
def one(a):
    p,x=a
    with tempfile.TemporaryDirectory(dir=os.environ['SCRATCH']) as d: r1=run(A,p,x,d); r2=run(B,p,x,d)
    return p,x,r1==r2,r1[0]
jobs=[(pat(),x) for _ in range(N) for x in ([],['--engine=vm'],['-fno-splice-calls'])]
rc={};bad=0
with cf.ThreadPoolExecutor(3) as ex:
    for p,x,ok,c in ex.map(one,jobs):
        rc[c]=rc.get(c,0)+1
        if not ok: bad+=1; print('MOVED',x,p[:300]) if bad<6 else None
print('runs',len(jobs),'by exit',rc,'moved',bad)
