# usage: census.py BIN NS PROFILE(0/1): Minstr per family and n; with 1, top self symbols
import subprocess,sys,random,os,re
from concurrent.futures import ThreadPoolExecutor
S=os.environ["PCREC_SCRATCH"]
B=sys.argv[1]; NS=[int(x) for x in sys.argv[2].split(',')]; PROF=len(sys.argv)>3 and sys.argv[3]=='1'
rnd=random.Random(7)
V=''.join(rnd.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(16385))
U=''.join(rnd.choice('éèüñøабвгд') for _ in range(16384))
F={
'a*n':(lambda n:'a'*n,[]),
'a*n-vm':(lambda n:'a'*n,['--engine=vm']),
'varied':(lambda n:V[:n],[]),
'varied-vm':(lambda n:V[:n],['--engine=vm']),
'lookbehind':(lambda n:'(?<=a{%d})x'%n,['--features','lookaround']),
'lookbehind-varied':(lambda n:'(?<=%s)x'%V[:n],['--features','lookaround']),
'alt':(lambda n:'(?:%s|q%s)'%(V[:n],V[1:n]),[]),
'loop':(lambda n:'(?:%s)+z'%V[:n],[]),
'utf8':(lambda n:U[:n],['-e','utf8']),
'icase':(lambda n:'(?i)'+V[:n],[]),
}
def run(k):
    f,n=k; p,a=F[f][0](n),F[f][1]
    tag=f"{f.replace('*','x')}-{n}-{os.getpid()}"
    args=[B,'-p','rx','--emit-main','-o','-']+a+['--pattern',p]
    of=f'{S}/st-{tag}'
    r=subprocess.run(['scripts/watchdog','-s','120','-m','4g','--','nice','perf','stat','-x,','-e','instructions:u','-o',of]+args,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
    ins=[l for l in open(of) if 'instructions' in l]
    top=''
    if PROF:
        d=f'{S}/pd-{tag}'
        subprocess.run(['nice','perf','record','-q','-e','instructions:u','-c','1000003','-o',d]+args,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        q=subprocess.run(['perf','report','-i',d,'--no-children','--stdio','-F','overhead,symbol'],capture_output=True,text=True).stdout
        top=' '.join(f"{m[1]}:{float(m[0]):.0f}" for m in re.findall(r'^\s*([\d.]+)%\s+\[.\]\s+(\S+)',q,re.M)[:8])
    return k,(int(ins[0].split(',')[0])/1e6 if ins else -1),r.returncode,r.stderr.strip()[-120:],top
ks=[(f,n) for f in F for n in NS]
R={}
with ThreadPoolExecutor(3) as ex:
    for k,i,rc,e,t in ex.map(run,ks): R[k]=(i,rc,e,t)
for f in F: print(f'{f:18}',' '.join(f"{R[f,n][0]:9.1f}{' ' if R[f,n][1]==0 else '!'}" for n in NS))
for k in ks:
    if R[k][1]: print('RC',k,R[k][1:3])
if PROF:
    for k in ks: print(k,R[k][3])
