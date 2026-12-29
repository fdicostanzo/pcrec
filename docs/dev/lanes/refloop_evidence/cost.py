import subprocess,resource,time,os
W='/home/pcrec/projects/pcrec/worktrees/refloop/build/'
O=['-p','rx','--engine=vm','--features','all','--max-emit-code-bytes=400000000','--max-emit-bytes=400000000','-o','/var/tmp/pcrec-pcrec/scratch/refloop/o.c','--pattern']
def ut(b,p):
    r=[]
    for _ in range(5):
        a=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
        c=subprocess.run([W+b,*O,p],capture_output=True)
        r.append(resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime-a)
    return round(sorted(r)[2]*1000),c.returncode
sh={'r404F1':lambda n:'(?J)(?:'+'(?<n>a)'*n+r'\k<n>'*n+'){0}b+c',
 'loops with a ref':lambda n:'(x)(?:'+r'(?:c(k?)b+\1)*'*n+'){0}b+c',
 'nest 200, n refs':lambda n:'(k?)(?:'+'(?:c'*200+r'\1'*n+')*'*200+'){0}b+c'}
for k,f in sh.items():
    for n in (4000,8000):
        if len(f(n))<130000: print(k,n,'before',ut('pcrec.base',f(n)),'after',ut('pcrec',f(n)),flush=True)
