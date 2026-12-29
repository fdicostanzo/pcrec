import re,glob,subprocess,concurrent.futures as cf
W='/home/pcrec/projects/pcrec/worktrees/k266'; O='/home/pcrec/projects/pcrec/worktrees/k265/build/pcrec'
seen={}
for f in glob.glob(W+'/tests/**/*.rxt',recursive=True)+glob.glob(W+'/examples/**/*.rxt',recursive=True):
    for l in open(f,encoding='latin-1'):
        if l.startswith('pattern '): seen.setdefault(l[8:].rstrip('\n'),f[len(W)+1:])
for f in glob.glob(W+'/tests/possessify/*.txt'):
    for l in open(f,errors='replace'):
        p=l.rstrip('\n')
        if p and p[0]!='#': seen.setdefault(p,f[len(W)+1:])
def m(exe,p):
    try: c=subprocess.run([exe,'--features','all','--engine=vm','--emit-ir','--pattern',p],capture_output=True,text=True,errors='replace',timeout=60)
    except Exception: return None
    x=re.search(r'possessify\t(\d+)/(\d+)',c.stdout)
    return int(x[1]) if x else None
def two(p): return p,m(O,p),m(W+'/build/pcrec',p)
cand=[p for p in seen if '(' in p]
with cf.ThreadPoolExecutor(4) as ex: res=list(ex.map(two,cand))
ok=[r for r in res if r[1] is not None]
mv=[r for r in ok if r[1]!=r[2]]
print(len(seen),'patterns',len(cand),'with a parenthesis',len(ok),'compile;',sum(1 for r in ok if r[1]),'marked; moved',len(mv))
for p,a,b in mv: print(a,b,seen[p],p,sep='\t')
