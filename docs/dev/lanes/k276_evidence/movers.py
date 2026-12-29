import re,glob,subprocess,concurrent.futures as cf
W='/home/pcrec/projects/pcrec/worktrees/k276/'; S='/var/tmp/pcrec-pcrec/scratch/k276/'
pats=set()
for f in glob.glob(W+'tests/**/*.rxt',recursive=True):
    if 'k276_lazy' in f: continue
    fl=enc=''
    for ln in open(f,encoding='latin-1'):
        ln=ln.rstrip('\n')
        if ln.startswith('pattern '): cur=ln[8:]; pats.add(cur)
pats=[p for p in pats if re.search(r'\}\?|\?\?|\(\?[a-zA-Z^-]*U',p)]
def st(b,p,o):
    r=subprocess.run([S+b+'/pcrec','--features','all','-p','rx',*o,'-o','-','--pattern',p.encode('latin-1')],capture_output=True)
    if r.returncode: return None
    t=r.stdout
    return tuple(int(m[1]) for m in (re.search(rb'define RX_RESUME_FRAMES (\d+)',t),re.search(rb'define RX_TRAIL_FRAMES (\d+)',t),re.search(rb'subject_ceiling = (-?\d+)',t)) if m)
def one(a):
    p,o=a; return p,o,st('old',p,o),st('new',p,o)
jobs=[(p,o) for p in pats for o in ([],['-e','utf8'],['--engine=vm'],['--engine=vm','--unroll=1'])]
n=c=0
with cf.ThreadPoolExecutor(3) as ex:
    for p,o,a,b in ex.map(one,jobs):
        n+=1; c+=a is not None and len(a)==3
        if a!=b: print('MOVED',' '.join(o) or 'default',p,a,b,sep='\t')
print('patterns',len(pats),'compiles',n,'with capacities',c)
