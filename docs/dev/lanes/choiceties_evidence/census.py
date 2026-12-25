#!/usr/bin/env python3
"""choiceties: every distinct corpus and bench pattern compiled once per ARM; per arm the artifact's stamps and a hash of its code.
  BASE=build/pcrec TESTS=tests BENCH=.../pcrec-bench/bench J=2 python3 census.py ARMS OUT.jsonl
ARMS: space-separated name[:opt,opt..]; an option KEY=VAL without a leading '-' is an environment variable (the lift compiler's LIFT=n)."""
import hashlib,json,os,re,subprocess,sys
from multiprocessing import Pool
D=os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('TRIAL',os.environ['BASE'])
sys.path.insert(0,os.path.join(D,'../capdesign_evidence'))
import recount as RC
B=os.environ['BASE']
ARMS=[(a.split(':',1)+[''])[:2] for a in sys.argv[1].split()]
DEF=re.compile(r'^#define RX_(\w+) +(.*)$',re.M)
def base(k):
    pat,fl,enc,bo=k
    a=[B,'--features','all,bool-ops' if bo else 'all','-p','rx']
    if 'i' in fl:a.append('-i')
    if 'u' in fl:a.append('--ucp')
    if enc in('utf8','utf-8'):a+=['-e','utf8']
    return a
def code(t):
    t=re.sub(r'/\*.*?\*/','',t,flags=re.S);t=re.sub(r'//.*','',t)
    return re.sub(r'^\s*#define RX_.*$','',t,flags=re.M)
def comp(k,opts):
    env=dict(os.environ);a=base(k)
    for o in opts.split(',') if opts else []:
        if '=' in o and not o.startswith('-'):n,v=o.split('=',1);env[n]=v
        else:a.append(o)
    try:r=subprocess.run(a+['-o','-','--pattern',k[0]],capture_output=True,timeout=120,env=env)
    except subprocess.TimeoutExpired:return {'rc':'timeout'}
    if r.returncode:return {'rc':r.returncode,'err':r.stderr.decode('utf8','replace').split('\n')[0][:160]}
    t=r.stdout.decode('latin-1')
    s={n:v.strip().strip('"')[:80] for n,v in DEF.findall(t)}
    return {'rc':0,'h':hashlib.sha1(code(t).encode('latin-1')).hexdigest()[:12],'len':len(t),'s':s}
KEEP=os.environ.get('KEEP','').split()
def one(it):
    i,(k,(src,name))=it
    r={'i':i,'src':src,'name':name,'fl':k[1],'enc':k[2] or 'byte','p':k[0].decode('latin-1'),'a':{}}
    for n,o in ARMS:
        c=comp(k,o)
        if KEEP and 's' in c:c['s']={x:c['s'][x] for x in KEEP if x in c['s']}
        r['a'][n]=c
    return json.dumps(r)
if __name__=='__main__':
    pop=list(RC.population().items())
    with Pool(int(os.environ.get('J','2'))) as p,open(sys.argv[2],'w') as f:
        for l in p.imap(one,list(enumerate(pop)),chunksize=16):f.write(l+'\n')
    print('population',len(pop))
