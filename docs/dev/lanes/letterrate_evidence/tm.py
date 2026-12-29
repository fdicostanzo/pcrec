import json,os,subprocess,random,statistics as st,concurrent.futures as cf,sys,time
S='/var/tmp/pcrec-pcrec/scratch/letterrate';B=S+'/borrow.5004a9d2/build/pcrec';L=16
R=[json.loads(l) for l in open(S+'/census.jsonl')]
M=[r for r in R if r['mode']=='nc' and r['enc']=='byte' and r.get('pass') and r['pass'].get('scan')=='landmark-walk']
def ratio(r):return int(r['pass']['cf'][1])/max(r['pass']['h'],.5)
M.sort(key=lambda r:-ratio(r))
seen=set();U=[]
for r in M:
    if r['pat'] not in seen:seen.add(r['pat']);U.append(r)
sel=U[:20]+[r for r in U[-6:]]
open(S+'/tm_sel.json','w').write(json.dumps([[r['pat'],r['flags'],r['base']['why'],ratio(r),r['pass']['cf']] for r in sel]))
def build(a):
    n,r=a;d='%s/tm/%d'%(S,n);os.makedirs(d,exist_ok=True);p=r['pat'].encode('latin1');ic='i' in r['flags']
    for name,pas in (('base',0),('base2',0),('walk',1)):
        env=dict(os.environ)
        if pas:env['LR_PASS']='1'
        subprocess.run([B,'-p',name,'--features','all','--no-captures','-o','%s/%s.c'%(d,name)]+(['-i'] if ic else [])+['--pattern',p],check=True,env=env,capture_output=True)
        subprocess.run(['gcc','-O2','-w','-c','-I',d,'-o','%s/%s.o'%(d,name),'%s/%s.c'%(d,name)],check=True)
    subprocess.run(['gcc','-O2','-w','-I',d,'-c',S+'/tm.c','-o',d+'/drv.o'],check=True)
    rng=random.Random(n)
    for k in range(L):
        arms=['base','base2','walk'];rng.shuffle(arms);objs=[]
        for j,a_ in enumerate(arms):
            pad='%s/pad%d_%d.s'%(d,k,j);open(pad,'w').write('.text\n.p2align 4\n.space %d,0x90\n'%rng.randrange(0,4096))
            subprocess.run(['gcc','-c',pad,'-o',pad[:-1]+'o'],check=True);objs+=[pad[:-1]+'o','%s/%s.o'%(d,a_)]
        subprocess.run(['gcc','-o','%s/p%d'%(d,k),d+'/drv.o']+objs,check=True)
with cf.ThreadPoolExecutor(6) as ex:list(ex.map(build,enumerate(sel)))
print('built',file=sys.stderr)
