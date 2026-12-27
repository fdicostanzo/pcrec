import re,sys,glob,subprocess,concurrent.futures as cf
W='/home/pcrec/projects/pcrec/worktrees/k265'; S='/var/tmp/pcrec-pcrec/scratch/k265'
seen={}
for f in glob.glob(W+'/tests/**/*.rxt',recursive=True)+glob.glob(W+'/examples/**/*.rxt',recursive=True):
    for l in open(f,encoding='latin-1'):
        if l.startswith('pattern '):
            p=l[8:].rstrip('\n')
            if re.search(r"\\[1-9]|\\[gk]|\(\?P=|\$\{?|\(\?&|\(\?[-+]?\d",p) and re.search(r"\\[1-9]|\\[gk]|\(\?P=",p): seen.setdefault(p,f[len(W)+1:])
for f in glob.glob(W+'/tests/possessify/*.txt'):
    for l in open(f): 
        p=l.rstrip('\n')
        if p and p[0]!='#' and re.search(r"\\[1-9]|\\[gk]|\(\?P=",p): seen.setdefault(p,f[len(W)+1:])
def m(exe,p):
    c=subprocess.run([exe,'--features','all','--engine=vm','--emit-ir','--pattern',p],capture_output=True,text=True,errors='replace')
    x=re.search(r'possessify\t(\d+)/(\d+)',c.stdout)
    return int(x[1]) if x else None
def one(p): return p,m(S+'/oldbin/pcrec',p),m(W+'/build/pcrec',p)
with cf.ThreadPoolExecutor(4) as ex: res=list(ex.map(one,seen))
ok=[r for r in res if r[1] is not None]
lost=[r for r in ok if r[1]!=r[2]]
print(len(seen),'with refs',len(ok),'compile;',sum(1 for r in ok if r[1]),'marked; moved',len(lost))
for p,a,b in lost: print(a,b,seen[p],p,sep='\t')
