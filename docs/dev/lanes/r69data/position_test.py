import subprocess,sys,re,os,statistics as st
T=sys.argv[1]; R='/var/tmp/pcrec-pcrec/scratch/'
P=[('r69time',i) for i in('g0004','g0024','g0060')]+[('r69ztime',i) for i in('z0071','z0065','z0074','z0067','z0069','z0070','z0098','z0101')]
sys.path[:0]=[]
def sh(*a): return subprocess.run(a,capture_output=True,text=True)
print('id arm | per position 0 16 32 48: loop offset, lines, cycles a byte on `none`')
for d,i in P:
    B=R+d+'/build-2e68a0b40'
    for a in 'ON':
        s='%s/%s.%s.s'%(T,i,a); r=sh('gcc','-O2','-w','-fPIC','-S','-I',B+'/c/'+a,'-o',s,B+'/c/%s/%s.c'%(a,i)); assert r.returncode==0,r.stderr
        t=open(s).read(); out=[]
        fn='rx__search' if re.search(r'^rx__search:',t,re.M) else 'rx_search'
        for k in(0,16,32,48):
            u,n=re.subn(r'(?m)^(rx_*search:)$','\\1',t),0
            # put the padding right before the function's own label group
            m=re.search(r'(?m)^\t\.type\t%s, @function\n'%fn,t); 
            u=t[:m.start()]+'\t.p2align 6\n\t.skip %d,0x90\n'%k+t[m.start():]
            f='%s/%s.%s.%d'%(T,i,a,k); open(f+'.s','w').write(u)
            r=sh('gcc','-shared','-o',f+'.so',f+'.s'); assert r.returncode==0,r.stderr
            l=sh('python3','-I',R+'main-land/loopplace.py','objdump',f+'.so').stdout.split('\n')[0].split('\t')
            c=min(float(sh('taskset','-c','6',B+'/drv',f+'.so','3','300000',B+'/bundle/b/'+i+'/none').stdout.split('\t')[6]) for _ in range(3))
            out.append('%2s/%s %.2f'%(l[3],l[5],c))
        print(i,a,fn,' | '.join(out),flush=True)
