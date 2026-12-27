"""The null arm under a changed METHOD, limits untouched.   null.py build [N] | run ROUND.. | read
Each arm is built at the FOUR places a function can have in a 64-byte line (gcc aligns functions to 16): .p2align 6, then .skip 0/16/32/48. N programs drawn at random (seed 1) from the 523.
run: one process a program, place and round, 3 samples, core 6.   read: the noise of each kind, the frozen method's own figure on the same cells beside it."""
import collections,os,random,statistics as st,subprocess,sys
from multiprocessing.pool import ThreadPool as Pool
sys.dont_write_bytecode=True;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../carettime_evidence');import ana
O='/var/tmp/pcrec-pcrec/scratch/caretwhy/null';B=ana.B;PL=(0,16,32,48)
def one(k):
    s=f'{B}/{k}';os.makedirs(f'{O}/{k}',exist_ok=True)
    for p in PL:
        os_=[]
        for a in('ta','tb','zw'):
            c=open(f'{s}/{a}.c',encoding='latin1').read();i='#include "%s.h"\n'%a;assert i in c;f=f'{O}/{k}/{a}{p}'
            open(f+'.c','w',encoding='latin1').write(c.replace(i,i+'__asm__(".text\\n.p2align 6\\n.skip %d, 0x90\\n");\n'%p,1))
            subprocess.run(['nice','-n','19','gcc','-O2','-w','-fno-toplevel-reorder','-I',s,'-c',f+'.c','-o',f+'.o'],check=True);os_.append(f+'.o')
        subprocess.run(['gcc','-O2','-w','-I',s,H+'/../carettime_evidence/drv.c',*os_,'-o',f'{O}/{k}/x{p}'],check=True)
    return k
C={i:c for i,c in ana.cells().items() if c.state=='ok'};P=collections.OrderedDict()
for i in C:P.setdefault(i[0],[]).append(i)
if sys.argv[1]=='build':
    N=int(sys.argv[2]) if len(sys.argv)>2 else 60;os.makedirs(O,exist_ok=True)
    ks=random.Random(1).sample(sorted(P),N);open(O+'/keys','w').write('\n'.join(ks))
    with Pool(4) as p:print(len(p.map(one,ks,1)),'built')
elif sys.argv[1]=='run':
    for q in sys.argv[2:]:
        with open(f'{O}/r{q}','w') as o:
            for k in open(O+'/keys').read().split():
                for p in PL:
                    z=subprocess.run(['timeout','120','taskset','-c','6',f'{O}/{k}/x{p}','time',q,'3','300000'],input=''.join(f'{c} {B}/{k}/t/{t}\n' for _,c,t in P[k]),capture_output=True,text=True)
                    assert not z.returncode,(k,p,z.returncode);o.write(''.join(f'{k}\t{p}\t{l}\n' for l in z.stdout.splitlines()))
else:
    R=collections.defaultdict(lambda:collections.defaultdict(list));old=ana.load(ana.S+'/time.tsv')[0];n=0
    for f in sorted(os.listdir(O)):
        if f[0]!='r':continue
        n+=1
        for l in open(f'{O}/{f}'):k,p,q,c,t,a,fl,cy,*_=l.split('\t');R[k,c,t][a].append(float(cy))
    print(n,'rounds,',len(R),'cells');g=collections.defaultdict(lambda:([],[],[]))
    for i,d in R.items():
        c=C[i];m={a:st.mean(v) for a,v in d.items()};g[c.kind][0].append(abs(ana.ratios(old[i])[2]-1));g[c.kind][1].append(abs(m['twin']/m['today']-1));g[c.kind][2].append(max(d['new'])/min(d['new'])-1)
        if ana.judged(c):
            r=(m['new']/m['today'],m['new']/m['twin']);s=ana.state(c,r)
            if s!='held':print('  ',s,'%.2f/%.2f limit %.2f'%(*r,ana.limit(c)),c.kind,c.enc,c.call,c.text,c.pat[:50])
    for k,(a,b,z) in g.items():print('%-14s %4d cells: frozen method %5.1f %%, four places %5.1f %%   (new search, spread over places p95 %.1f %%)'%(k,len(a),100*ana.pct(a),100*ana.pct(b),100*ana.pct(z)))
