import random,subprocess,sys,os,hashlib,collections
from concurrent.futures import ThreadPoolExecutor
R='/var/tmp/pcrec-pcrec/scratch/crit-k286-code'; V=R+'/verify'
rnd=random.Random(437)
H=[r'(?:^|x\bx)',r'(?:^|(?!)x)',r'(?:^|x\bx)(?:a|b)?',r'(?:^abc|(?!)x)']
U=[r'(foo|bar|bazz|quux){2}(\w+\s){3}',r'(a){5,}((a)|ab){4}[ab][^a]{4,20}',r'(?:a(b)c){3}(\w+\s){3}',r'(alpha|beta|gamma){2,5}(?:[a-f]+(z)){8}']
T=['(x)$','',r'\Z','c$']
O=[[],[],['--size-cap=refuse'],['-fno-size-term'],['--unroll=4'],['-fprefilter'],['--tune=1']]
cases=[(rnd.choice(H)+rnd.choice(U)*n+rnd.choice(T),rnd.choice(O),lim) for lim,ns in (('low',range(1,9)),('ship',range(20,80,3))) for n in ns for _ in range(12)]
def run(b,d,i,p,o):
    out=f'{V}/{d}/a{i}.c'
    r=subprocess.run([R+'/slot.sh','/home/pcrec/projects/pcrec/scripts/watchdog','-s','60','-m','4g','-l','aim','--',b,'-p','rx','--features','all',*o,'-o',out,'--pattern',p],capture_output=True)
    m=r.stderr.decode(errors='replace').strip().split('\n')[-1]
    return r.returncode,(hashlib.md5(open(out,'rb').read()).hexdigest() if r.returncode==0 else ''),m
def job(a):
    i,(p,o,l)=a
    B={'low':(R+'/bin/base-low',R+'/bin/subject-low',V+'/fix/low'),'ship':(R+'/bin/base',R+'/bin/subject',R+'/general/fix/pcrec-fix')}[l]
    return p,o,l,[run(b,d,i,p,o) for b,d in zip(B,'bsf')]
C=collections.Counter()
with ThreadPoolExecutor(5) as e:
    for p,o,l,(b,s,f) in e.map(job,enumerate(cases)):
        for n,x in (('subject',s),('fix',f)):
            C[l,n,'total']+=1
            if b[0]==0 and x[0]!=0: C[l,n,'NEWLY REFUSED']+=1
            if x[0] and x[2].startswith('pcrec:  ('): C[l,n,'EMPTY']+=1
            if b[0] and x[0]==0: C[l,n,'newly accepted']+=1
            if b[0]==x[0]==0 and b[1]!=x[1]: C[l,n,'artifact moved']+=1
            if 'internal' in x[2]: C[l,n,'INTERNAL']+=1
        if b[0]==0 and s[0]: print(l,len(p),p[:60],o,s[2][:60],'| fix',f[0],flush=True)
for k,v in sorted(C.items()): print(*k,v)
