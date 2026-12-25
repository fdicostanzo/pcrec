# bytes2.py BEFORE AFTER : whole artifacts of every corpus pattern, default / vm / tune-2; says how each differs
import json,subprocess,re,collections,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
S='/var/tmp/pcrec-pcrec/scratch/ceiling2/'; B=sys.argv[1:3]
P=[]
for x in json.load(open('/var/tmp/pcrec-pcrec/scratch/ceiling/base.json')):
    P.append((x[0],x[1]))
    if x[1]!='vm': P.append((x[0],'tune-2'))
D=tempfile.mkdtemp(dir=S,prefix='by')
O={'vm':['--engine=vm'],'tune-2':['--tune=-2']}
def one(iv):
    i,(p,e)=iv; o=[]
    for k,b in enumerate(B):
        f='%s/t%d_%d.c'%(D,i%8,k)
        import threading; f='%s/k%d_%d.c'%(D,threading.get_ident()%100003,k)
        r=subprocess.run(['gnutimeout','60',b+'/build/pcrec','-p','rx','--features','all',*O.get(e,[]),'-o',f,'--pattern',p],capture_output=True)
        t=(open(f,errors='replace').read().replace('_%d.'%k,'_.'),open(f[:-1]+'h',errors='replace').read().replace('_%d.'%k,'_.')) if r.returncode==0 else ('','')
        o.append((r.returncode,r.stderr.replace(b'_%d.'%k,b'_.'),t))
    (ra,ea,(ca,ha)),(rb,eb,(cb,hb))=o
    s=lambda t:int((re.search(r'\.subject_ceiling = (-?\d+)',t) or [0,-9])[1])
    if ra!=rb: return e,'rc',p,ra,rb
    if ha!=hb: return e,'header',p,0,0
    if ca==cb: return (e,'same' if ea==eb else 'stderr',p,s(ca),s(cb))
    m=lambda t:re.sub(r'(subject_ceiling = )\d+',r'\1N',t)
    return e,('stamp only' if m(ca)==m(cb) else 'OTHER'),p,s(ca),s(cb)
with ThreadPoolExecutor(3) as ex: R=list(ex.map(one,enumerate(P)))
for k,v in sorted(collections.Counter((r[0],r[1]) for r in R).items()): print(k,v)
print('stamped',collections.Counter(r[0] for r in R if r[3]>0))
for r in R:
    if r[1]!='same': print(r[0],r[1],r[3],'->',r[4],'DOWN' if r[4]<r[3] else 'up',repr(r[2][:150]))
