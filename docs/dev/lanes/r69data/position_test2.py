import subprocess
R='/var/tmp/pcrec-pcrec/scratch/'; T=R+'main-land/shift/'
def sh(*a): return subprocess.run(a,capture_output=True,text=True).stdout
print('prose / none cycles a byte, in one process, loop moved to 4 positions; [timed job\'s own object]')
for d,i in [('r69time','g0004'),('r69time','g0024'),('r69time','g0060')]+[('r69ztime',i) for i in('z0071','z0065','z0074','z0067','z0069','z0070','z0098','z0101')]:
    B=R+d+'/build-2e68a0b40'; tx=[B+'/bundle/t/prose',B+'/bundle/b/%s/none'%i]
    for a in 'ON':
        o=[]
        for f in [T+'%s.%s.%d.so'%(i,a,k) for k in(0,16,32,48)]+[B+'/so/%s.%s.0.so'%(i,a)]:
            v=[l.split('\t')[6] for l in sh('taskset','-c','6',B+'/drv',f,'3','300000',*tx).strip().split('\n')]; o.append('/'.join('%.2f'%float(x) for x in v))
        print(i,a,'  '.join(o[:4]),' [',o[4],']',flush=True)
