"""The null arm under the proposed METHOD: the SAME object files, linked L times with a pad of nops before each arm.   null2.py build [N L] | run FROM TO | read
Layout j gives an arm the residue 16*(j%4) in its 64-byte line and random higher bits (0..16 KiB, seed = program, layout, arm). One process a program and layout, 3 samples, core 6; run FROM TO = layouts.
ROT=6 (the proposal): layout j also gives the driver the arms in the j%6-th of their six orders (ROT=3: only turned round, the same neighbour before each), and LINK=1 (the proposal) links the three objects in another of the six, so their tables move too. The first slot is favoured by up to 30 % (which.py).
An arm's figure is the MEAN over the layouts (a layout is a place the code can get; none is the true one). N programs drawn at random (seed 1), the same as null.py's."""
import collections,os,random,re,statistics as st,subprocess,sys
from multiprocessing.pool import ThreadPool
sys.dont_write_bytecode=True;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../carettime_evidence');import ana
# env KEYS: a file of program keys instead of the draw; TEXT: only the cells whose "text call" matches
O=os.environ.get('NULL2','/var/tmp/pcrec-pcrec/scratch/caretwhy/null2');B=ana.B
C={i:c for i,c in ana.cells().items() if c.state=='ok'};P=collections.OrderedDict()
for i in C:
    if re.search(os.environ.get('TEXT','.'),i[2]+' '+i[1]):P.setdefault(i[0],[]).append(i)
def one(k,L):
    s=f'{B}/{k}';d=f'{O}/{k}';os.makedirs(d,exist_ok=True)
    for g in range(ROT or 1):subprocess.run(['gcc','-O2','-w','-I',s,'-c',f'{O}/drv{g}.c','-o',f'{d}/drv{g}.o'],check=True)
    size=lambda a:int(subprocess.run(['size','-A',f'{s}/{a}.o'],capture_output=True,text=True).stdout.split('.text')[1].split()[0])
    for j in range(L):
        a=''
        for n,x in enumerate(('ta','tb','zw')):   # each pad starts on a line, so the residue is exact
            open(f'{d}/p{j}{x}.s','w').write('.text\n.p2align 6\n.skip %d, 0x90\n'%(16*((j+j//12)%4)+64*random.Random(f'{k}{j}{x}').randrange(256)))
        subprocess.run(['gcc',f'{d}/drv{j%ROT if ROT else 0}.o']+[y for x in (('ta','tb','zw') if not LINK else [('ta','tb','zw')[q] for q in PERM[(j//2)%6]]) for y in(f'{d}/p{j}{x}.s',f'{s}/{x}.o')]+['-o',f'{d}/x{j}'],check=True)
m=sys.argv[1];ROT=int(os.environ.get('ROT','6'))
PERM=((0,1,2),(1,2,0),(2,0,1),(1,0,2),(0,2,1),(2,1,0));LINK=int(os.environ.get('LINK','1'))
def drivers():
    s=open(H+'/../carettime_evidence/drv.c').read();A=['{ "today", ta_search, ta_match }','{ "twin", tb_search, tb_match }','{ "new", zw_search, zw_match }'];t=', '.join(A);assert t in s
    for g,p in enumerate(PERM):open(f'{O}/drv{g}.c','w').write(s.replace(t,', '.join(A[x] for x in p)))
if m=='build':
    N,L=map(int,sys.argv[2:4]);os.makedirs(O,exist_ok=True);ks=open(os.environ['KEYS']).read().split() if 'KEYS' in os.environ else random.Random(1).sample(sorted(P),N) if N else sorted(P);open(O+'/keys','w').write('\n'.join(ks));drivers()
    with ThreadPool(4) as p:print(len(p.map(lambda k:one(k,L),ks,1)),'built')
elif m=='run':
    for j in range(int(sys.argv[2]),int(sys.argv[3])):
        with open(f'{O}/r{j}','w') as o:
            for k in open(O+'/keys').read().split():
                z=subprocess.run(['timeout','120','taskset','-c','6',f'{O}/{k}/x{j}','time',str(j),'3','300000'],input=''.join(f'{c} {B}/{k}/t/{t}\n' for _,c,t in P.get(k,())),capture_output=True,text=True)
                assert not z.returncode,(k,j,z.returncode);o.write(''.join(f'{k}\t{l}\n' for l in z.stdout.splitlines()))
else:
    old=ana.load(ana.S+'/time.tsv')[0];R=collections.defaultdict(lambda:collections.defaultdict(dict));js=sorted(int(f[1:]) for f in os.listdir(O) if f[0]=='r')
    for j in js:
        for l in open(f'{O}/r{j}'):k,q,c,t,a,fl,cy,*_=l.split('\t');R[k,c,t][a][j]=float(cy)
    print('layouts',len(js),'cells',len(R));out=collections.OrderedDict()
    for n in [x for x in(6,12,24,48,96) if x<=len(js)]:
        for i,d in R.items():out.setdefault(C[i].kind,collections.defaultdict(list))[n].append(abs(st.mean(d['twin'][j] for j in js[:n])/st.mean(d['today'][j] for j in js[:n])-1))
    for k,v in out.items():
        fr=ana.pct([abs(ana.ratios(old[i])[2]-1) for i in R if C[i].kind==k]);print('%-14s %4d cells, frozen method %5.1f %%'%(k,len(v[6]),100*fr),*('  %d layouts %5.1f %%'%(n,100*ana.pct(x)) for n,x in v.items()))
    if '--state' in sys.argv:
        for i,d in R.items():
            c=C[i]
            if ana.judged(c):
                if '--all' in sys.argv:print('   %.2f / %.2f  limit %.2f'%(st.mean(d['new'].values())/st.mean(d['today'].values()),st.mean(d['new'].values())/st.mean(d['twin'].values()),ana.limit(c)),c.named or c.kind,c.enc,c.call,c.text,c.pat[:60]);continue
                f=lambda a:st.mean(d[a].values());r=(f('new')/f('today'),f('new')/f('twin'));s=ana.state(c,r)
                if s!='held':print('  ',s,'%.2f / %.2f  limit %.2f'%(*r,ana.limit(c)),c.named or c.kind,c.enc,c.call,c.text,c.pat[:60])
