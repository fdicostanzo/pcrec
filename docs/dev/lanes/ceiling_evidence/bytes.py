import json,subprocess,re,collections,os,tempfile
from concurrent.futures import ThreadPoolExecutor
S='/var/tmp/pcrec-pcrec/scratch/ceiling/'
B=[S+'basetree/build/pcrec','/home/pcrec/projects/pcrec/worktrees/ceiling/build/pcrec']
P=[(x[0],x[1]) for x in json.load(open(S+'base.json'))]
D=tempfile.mkdtemp(dir=S,prefix='by')
def one(iv):
    i,(p,e)=iv; o=[]
    for k,b in enumerate(B):
        f='%s/%d'%(D,i%64+64*k) if 0 else '%s/w%d_%d.c'%(D,i,k)
        r=subprocess.run(['gnutimeout','60',b,'-p','rx','--features','all',*(['--engine=vm'] if e=='vm' else []),'-o',f,'--pattern',p],capture_output=True)
        t=(open(f,errors='replace').read(),open(f[:-1]+'h',errors='replace').read()) if r.returncode==0 else ('','')
        if r.returncode==0: os.unlink(f); os.unlink(f[:-1]+'h')
        o.append((r.returncode,r.stderr.replace(b'_%d'%k,b''),t))
    (ra,ea,(ca,ha)),(rb,eb,(cb,hb))=o
    n=lambda s:re.sub(r'w%d_[01]'%i,'w',s)
    ca,cb,ha,hb=map(n,(ca,cb,ha,hb))
    if ra!=rb: return e,'rc',p
    if ha!=hb: return e,'header',p
    if ca==cb: return (e,'same',p) if ea==eb else (e,'stderr',p)
    m=lambda s:re.sub(r'(subject_ceiling = )\d+',r'\1N',s)
    return e,('stamp only' if m(ca)==m(cb) else 'OTHER'),p
with ThreadPoolExecutor(3) as ex: R=list(ex.map(one,enumerate(P)))
for k,v in sorted(collections.Counter((e,c) for e,c,p in R).items()): print(k,v)
for e,c,p in R:
    if c not in('same','stamp only'): print(e,c,p[:120])
