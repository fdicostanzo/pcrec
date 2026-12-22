# cmp.py TREE BASE NEW BENCHROOT OUT [STEP]: every population triple under both binaries: stdout+stderr+rc identity, instructions:u of each
import sys,subprocess,hashlib,os,threading
from concurrent.futures import ThreadPoolExecutor
tree,base,new,bench,out=sys.argv[1:6]; step=int(sys.argv[6]) if len(sys.argv)>6 else 1
sys.path.insert(0,tree+'/scripts')
import cls_identity as c, compile_time_census as ct, inspect
c.BENCH_ROOT=bench
T,n=c.build_population(new,tree,300)
extra=[]
for t in T:
    if t[0]=='corpus-asw' and t[5]!='vm': extra.append(t._replace(engine="vm"))
seen={x[1:] for x in T}; T+= [x for x in extra if x[1:] not in seen]
T=T[::step]
print(n,len(T),T[0]._fields,flush=True)
S=os.path.dirname(os.path.abspath(out))
def one(b,t):
    a=c.argv_for(b,t)
    f=f'{S}/stat-{threading.get_ident()}'
    r=subprocess.run(['perf','stat','-x,','-e','instructions:u','-o',f]+a,capture_output=True,timeout=300)
    i=[l for l in open(f) if 'instructions' in l]
    return r.returncode,hashlib.sha256(r.stdout).digest(),hashlib.sha256(r.stderr.replace(b.encode(),b'BIN')).digest(),int(i[0].split(',')[0])
def go(t): return t,one(base,t),one(new,t)
mv=0;tb=tn=0;R=[]
with ThreadPoolExecutor(3) as ex, open(out,'w') as o:
    for t,x,y in ex.map(go,T):
        if x[:3]!=y[:3]: mv+=1; print('MOVED',t,x[0],y[0],flush=True)
        tb+=x[3];tn+=y[3]; R.append((y[3]/x[3],x[3],y[3],t)); o.write(f'{x[3]}\t{y[3]}\t{t!r}\n')
R.sort(key=lambda r:-r[0])
print(f'CMP DONE triples={len(R)} moved={mv} over1.05={sum(r[0]>1.05 for r in R)} base={tb/1e9:.1f}G new={tn/1e9:.1f}G')
for r in R[:8]: print(f'{r[0]:.4f} {r[1]/1e6:.1f}M {r[2]/1e6:.1f}M {str(r[3])[:140]}')
sys.exit(1 if mv or any(r[0]>1.05 for r in R) or len(R)<30000 else 0)
