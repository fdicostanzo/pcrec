import subprocess,re,sys,os
import concurrent.futures as cf
S='/var/tmp/pcrec-pcrec/scratch/lmspine'; W='/home/pcrec/projects/pcrec/worktrees/lmspine'
def f(s): return lambda n:s*n
U={'a':f('a'),'cls':f('[ab]'),'b':f('\\b'),'look':f('(?=a)'),'nlook':f('(?!q)'),'lb':f('(?<=a)'),'opt':f('a?'),'star':f('a*b*'),'lazy':f('[ab]*?'),'poss':f('a?+'),
 'grp':f('(a)'),'ref':lambda n:'(a)'+'\\1'*n,'call':lambda n:'(a)'+'(?1)'*n,'atom':f('(?>a|b)'),'cnt':f('a{1,2}'),'dot':f('.'),'K':f('\\K'),'mix':f('a\\b[bc]'),
 'altlit':lambda n:'|'.join('%dx'%i for i in range(n)),'altcls':lambda n:'|'.join('[q%s]%d'%(''.join(c for k,c in enumerate('abcdefghijkl') if (i%4095+1)>>k&1),i) for i in range(n)),'altcap':lambda n:'|'.join('(%dx)'%i for i in range(n)),'uni':f('\\p{L}')}
C={'plain':'%s','tail':'[xy]%s[cd]@','star':'(?:%s)*z','cap':'x(%s)+y','atomic':'(?>%s)z','look':'(?=%s)[a-z]','nlook':'(?!%s)[a-z]','lbhd':'(?<=%s)z','opt':'x(?:%s)?y','ref':'(%s)\\1','rep':'(?:%s){2}z','alt':'(?:%s|q)w','poss':'(?:%s)*+z'}
def run(b,u,c,n,eng,stack):
    p=f'{S}/sib.{b}.{u}.{c}.{n}.{eng}.{stack}'; open(p,'w').write(C[c]%U[u](n)); m=p+'.m'
    r=subprocess.run([W+'/scripts/watchdog','-s','60','-m','2g','-S','sib','--','/usr/bin/time','-f','%M','-o',m,f'{S}/gd.{b}','one','0',stack,'1','all',eng,p],capture_output=True,text=True)
    rss=int(re.findall(r'\d+',open(m).read())[-1])//1024 if os.path.exists(m) and open(m).read().strip() else -1
    for x in (p,m):
        if os.path.exists(x): os.unlink(x)
    o=r.stdout.strip().split('\n')[-1]; h=re.search(r'rc=(-?\d+) hw=(\d+) cpu=([\d.]+)',o)
    return (r.returncode,h and int(h[1]),h and int(h[2]) or 0,h and float(h[3]) or 0,rss,o[-60:])
b=sys.argv[1]; ns=[1000,2000,4000]
jobs=[(u,c,e) for u in U for c in C for e in ('0','2')]
def j(a):
    u,c,e=a; return a,[run(b,u,c,n,e,'442368') for n in ns]
flag=0;tot=0;ok=0
with cf.ThreadPoolExecutor(6) as ex:
    for a,r in ex.map(j,jobs):
        tot+=1; ok+=all(x[1]==0 for x in r)
        why=[]
        if any(x[0] for x in r): why.append('EXIT')
        g=[x for x in r if x[2]]
        if len(g)==3 and g[2][2]-g[1][2]>8000: why.append('STACK')
        if r[2][4]>150 and r[2][4]>3*max(r[1][4],1): why.append('MEM')
        if r[2][3]>1 and r[2][3]>3*r[1][3]: why.append('CPU')
        if why: flag+=1; print(','.join(why),a,[(x[0],x[1],x[2],x[3],x[4]) for x in r],r[2][5] if r[2][1] else '',flush=True)
print('total',tot,'all three compile',ok,'flagged',flag)
