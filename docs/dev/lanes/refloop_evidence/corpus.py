import subprocess,sys,re,glob,os,concurrent.futures as cf
W='/home/pcrec/projects/pcrec/worktrees/refloop'
pats={}
for f in subprocess.run(['git','-C',W,'ls-files','*.rxt'],capture_output=True,text=True).stdout.split():
    enc=None;pat=None
    for l in open(W+'/'+f,encoding='utf-8',errors='surrogateescape'):
        l=l.rstrip('\n')
        if l.startswith('pattern '): pat=l[8:];pats.setdefault((pat,'byte'),f);last=pat
        elif l.startswith('encoding utf8') and pat: pats.setdefault((pat,'utf8'),f)
def run(k):
    p,e=k;out=[]
    for args in ([],['--engine=vm']):
        for b in ('pcrec.base','pcrec'):
            try: c=subprocess.run([W+'/build/'+b,'-p','rx','--features','all','-e',e,*args,'-o','-','--pattern',p],capture_output=True,timeout=60)
            except Exception as x: out.append(repr(x));continue
            out.append(c.stdout if c.returncode==0 else 'R')
    cnt=[]
    if out[0]!=out[1] or out[2]!=out[3]:
        for b in ('pcrec.base','pcrec'):
            c=subprocess.run([W+'/build/'+b,'-p','rx','--features','all','-e',e,'--engine=vm','--emit-ir','--pattern',p],capture_output=True,text=True,errors='replace')
            m=re.search(r'^possessify\t(\S+)',c.stdout,re.M);cnt.append(m and m.group(1))
    return k,out[0]!=out[1],out[2]!=out[3],out[0]!='R',cnt
sel=[k for k in pats if '\0' not in k[0]]
n=ok=0
with cf.ThreadPoolExecutor(3) as ex:
    for k,a,b,o,cnt in ex.map(run,sel):
        n+=1;ok+=o
        if a or b: print('MOVED',pats[k],k,'default' if a else '-','vm' if b else '-',cnt,flush=True)
print(n,'patterns',ok,'compile')
