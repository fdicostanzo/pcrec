"""reg.py cfg [n]: every mover of cen_SP_<cfg>: instructions:u of M and SP over five texts"""
import sys,re,ast,tempfile,os,statistics as st; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes2')
from corp import *; from concurrent.futures import ThreadPoolExecutor
cfg=sys.argv[1]; TAG=sys.argv[2] if len(sys.argv)>2 else ''; ENVS=dict(os.environ,**({TAG:'1'} if TAG else {})); N=1<<20; R=3
ENG=b'the cat sat on the mat and then she ate the bread with some tea later '
def full(run):
    b=run.split('@')[0]; b,_,mask=b.partition('/'); 
    return bytes(int(re.match(r'\[?(..)',x).group(1),16) for x in re.findall(r'\[[^\]]*\]|[0-9a-f]{2}',b))
def ch(b):
    if b<128 or cfg=='byte': return bytes([b])
    if b<0xc0: return b'\xc3'+bytes([b])
    if b<0xe0: return bytes([b,0xa9])
    if b<0xf0: return bytes([b,0xa0 if b==0xe0 else 0x90,0x90])
    return bytes([b,0x90,0x90,0x90])
def cnt(d,u,t):
    r=subprocess.run(['perf','stat','-e','instructions:u','-x,',d+'/m',str(N),u.hex(),t.hex(),str(R)],capture_output=True,text=True,timeout=60)
    return int(r.stderr.split(',')[0]),r.stdout.strip()
base={}
def one(l):
    f=l.rstrip('\n').split('\t'); p=ast.literal_eval(f[0]) if f[0].startswith("b'") or f[0].startswith('b"') else f[0]
    old,new=f[3],f[4]; run=full(new) if not new.startswith('none') else b''
    if not run: return None
    k=re.search(r'@(-\d+) ',new); k=-int(k.group(1)) if k else 0
    mo=re.search(r'm=([\d,]*)',old).group(1).split(','); mn=re.search(r'm=([\d,]*)',new).group(1).split(',')
    tx={'ENGLISH':ENG}
    if mn[0]: tx['NEW-dense']=ch(int(mn[0]))+b'~'
    if mo[0]: tx['OLD-dense']=ch(int(mo[0]))+b'~'
    if k: tx['LB-only']=run[:k]+b'~'; 
    if run[k:]: tx['CONS-only']=run[k:]+b'~'
    tail=b'~'+run+b'~'; r={}
    with tempfile.TemporaryDirectory(dir=S) as d:
        for w,b in (('o',S+'N/build/pcrec'),('n',S+'S3/build/pcrec')):
            os.mkdir(d+'/'+w); q=p if isinstance(p,bytes) else p.encode()
            subprocess.run([b.encode(),b'--features',b'all',b'-p',b'rx']+[a.encode() for a in CFG[cfg]]+[b'-o',(d+'/'+w+'/rx.c').encode(),b'--pattern',q],capture_output=True,env=ENVS)
            if subprocess.run(['gcc','-O2','-w','-I'+d+'/'+w,'-o',d+'/'+w+'/m',d+'/'+w+'/rx.c',S+'reg.c'],capture_output=True).returncode: return None
        z={}
        for t,u in tx.items():
            a,x=cnt(d+'/o',u,tail); b,y=cnt(d+'/n',u,tail); r[t]=(a,b,x==y)
    return p,f[1],f[2],mo[0]!=mn[0],r,old,new
ls=open(S+'cen_S3%s_%s.tsv'%(TAG,cfg)).readlines()
with ThreadPoolExecutor(1) as ex: rs=[r for r in ex.map(one,ls) if r]
FILL=8.51e6 # fill cost, subtracted roughly below by measuring
print(cfg,'movers',len(ls),'measured',len(rs),'answers differ',sum(not v[2] for r in rs for v in r[4].values()))
for mv in (True,False):
    for t in ('ENGLISH','NEW-dense','OLD-dense','LB-only','CONS-only'):
        q=[((v[1]-FILL)/max(v[0]-FILL,1),r[0],v[0],v[1]) for r in rs if r[3]==mv for tt,v in r[4].items() if tt==t]
        if q:
            q.sort(key=lambda x:x[0]); m=[x[0] for x in q]
            print('byte-moves' if mv else 'same-byte',t,'n',len(q),'faster(<.95)',sum(x<.95 for x in m),'same',sum(.95<=x<=1.05 for x in m),'slower(>1.05)',sum(x>1.05 for x in m),'median %.2f'%st.median(m),'min %.3f max %.2f'%(m[0],m[-1]),[(x[1],round(x[0],2)) for x in q[-5:]])
import pickle; pickle.dump(rs,open(S+'regS3%s_%s.pkl'%(TAG,cfg),'wb'))
