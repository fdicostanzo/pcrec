import subprocess,sys,os,re,concurrent.futures as cf
S=os.path.dirname(os.path.abspath(__file__)); W='/home/pcrec/projects/pcrec/worktrees/lmspine'
F={'z_b':('x','\\b','y'),'z_look':('','(?=a)','a'),'bigalt':None,'between':('[ab]','\\b','[cd]@'),'cls_b':('','[ab]\\b','@'),
 'ncgrp':('','(?:a|b)',''),'cls':('','[ab]',''),'alt2':('','(?:a|b)(?:c|d)',''),'opt':('','[ab]?','@'),'lit':('','a','')}
def pat(f,n):
    if f=='bigalt': return '(?:'+'|'.join('%dx+y'%i if 0 else 'q%dx'%i for i in range(n))+')@'
    a,u,c=F[f]; return a+u*n+c
def run(v,f,n,raise_='0',stack='442368',mem='4g',eng='0'):
    p=f'{S}/p.{f}.{n}'; open(p,'w').write(pat(f,n)); m=f'{S}/m.{v}.{f}.{n}.{raise_}'
    r=subprocess.run([W+'/scripts/watchdog','-s','120','-m',mem,'-S','lmspine','--','/usr/bin/time','-f','RSS %M CPU %U','-o',m,f'{S}/gd.{v}','one','0',stack,raise_,'all',eng,p],capture_output=True,text=True)
    t=open(m).read().split('\n') if os.path.exists(m) else []
    o=(r.stdout.strip().split('\n') or [''])[-1]
    return f'{v:4} {f:8} n={n:<7} raise={raise_} exit={r.returncode:<4} {" ".join(t).strip()} | {o[:170]}'
if __name__=='__main__':
    j=int(sys.argv[1]); v=sys.argv[2].split(','); raise_=sys.argv[3]
    jobs=[(a,x.split(':')[0],int(n),raise_) for x in sys.argv[4:] for n in x.split(':')[1].split(',') for a in v]
    with cf.ThreadPoolExecutor(j) as e:
        for l in e.map(lambda a:run(*a),jobs): print(l,flush=True)
