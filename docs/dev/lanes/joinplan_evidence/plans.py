#!/usr/bin/env python3
"""joinplan: (1) how many machine plans a pattern has (which engine, with which scan in front); (2) the probe with nothing struck writes
MAIN's text; (3) a compile's CPU time, all of it and in machine builds. BASE=probe MAIN=shipped J=.. python3 -B plans.py OUT EVERY"""
import json,os,sys,hashlib,time,resource,subprocess
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import paths as P
O={'default':(),'dfa':('--engine=dfa',),'vm-alone':('--engine=vm',),'vm+scan':('--engine=vm','-fprefilter'),'vm+loose scan':('--engine=vm','-fprefilter','-fprefilter-collapse')}
def sh(exe,k,o):
    r=subprocess.run([exe]+P.base(k)[1:]+list(o)+['-o','-','--pattern',k[0]],capture_output=True)
    return r.returncode,r.stdout
def one(it):
    i,(k,t)=it;r={'i':i,'p':k[0].decode('latin-1')}
    try:
        r['h']={n:(hashlib.sha1(P.code(x[1].decode('latin-1')).encode('latin-1')).hexdigest()[:10] if x[0]==0 else None) for n,x in((n,sh(os.environ['MAIN'],k,o)) for n,o in O.items())}
        a=sh(os.environ['MAIN'],k,());b=sh(P.B,k,());r['same']=a==b
        c0=resource.getrusage(resource.RUSAGE_CHILDREN);sh(os.environ['MAIN'],k,());c1=resource.getrusage(resource.RUSAGE_CHILDREN)
        r['cpu']=c1.ru_utime+c1.ru_stime-c0.ru_utime-c0.ru_stime
        r['b']=sum(int(x[1]) for x in P.run(k,(),time=True).get('b',[]))/1e9
    except Exception as e:r['x']=str(e)[:80]
    return json.dumps(r)
if __name__=='__main__':
    import recount as RC
    pop=list(enumerate(RC.population().items()))[::int(sys.argv[2])]
    with Pool(int(os.environ.get('J','2'))) as p,open(sys.argv[1],'w') as f:
        for l in p.imap(one,pop,chunksize=4):f.write(l+'\n')
    print('DONE',len(pop))
