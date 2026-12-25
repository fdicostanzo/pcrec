import subprocess,random,re,sys
from concurrent.futures import ThreadPoolExecutor
P="/home/pcrec/projects/pcrec/worktrees/sizereturn2/build/pcrec"
r=random.Random(5)
def form(t):
    if 'rx_wcls0_m[' in t: return 'P3'
    if re.search(r'rx_wcls0_l\[rx_wcls0_i\[cp >> 6\]\]',t): return 'P2'
    if 'rx_wcls0_b[cp >> 3]' in t: return 'B1'
    return 'K' if 'static inline int rx_wcls0(' in t else '-'
def go(p,fl=()):
    o=[]
    for t in range(-2,3):
        q=subprocess.run(["nice",P,"-p","rx","-e","utf8","--features=all","--engine=vm","--tune=%d"%t,*fl,"-o","-","--pattern",p],capture_output=True,text=True)
        o.append((len(q.stdout) if q.returncode==0 else -1,form(q.stdout)))
    return p,o
pats=[r"[^\x{%x}-\x{10ffff}\%s]"%(h,p) for h in (0x400,0x600,0x800,0x1000,0x1400,0x2000,0x3000) for p in ("P{Lu}","P{Ll}","P{L}","p{L}","p{Lu}","p{Ll}","P{N}","P{M}","p{M}","P{P}","p{C}","P{C}","P{Lo}","p{Lo}")]
with ThreadPoolExecutor(3) as ex: res=list(ex.map(go,pats))
for p,o in res:
    a=[x[0] for x in o]
    print("MAXSPEED<" if 0<a[4]<min(a[0],a[2])-4 else "         ", "bal<min" if a[2]<a[0]-4 else "", [ "%d%s"%x for x in o], p[:40], len(p))
