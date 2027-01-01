import subprocess,os,collections
S='/var/tmp/pcrec-pcrec/scratch/'; T=S+'main-land/shift/'
print('cycles a byte of the LAST text, the driver alone; 5 processes each, sorted')
for i,b in(('z0071','r69ztime'),('g0060','r69time')):
    D=S+b+'/build-2e68a0b40'; P=D+'/bundle/t/prose'; Z=D+'/bundle/b/%s/none'%i; L=D+'/bundle/b/%s/late'%i
    for k in(0,16,32,48):
        for a in'ON':
            o=[]
            for nm,env,tx in(('none',{},[Z]),('none none',{},[Z,Z]),('late none',{},[L,Z]),('prose none',{},[P,Z]),('prose none, mmap',{'MALLOC_MMAP_THRESHOLD_':'131072'},[P,Z]),('none, no aslr',{'X':'1'},[Z]),('prose none, no aslr',{'X':'1'},[P,Z])):
                v=[]
                for _ in range(5):
                    c=['taskset','-c','6']+(['setarch','-R'] if 'X' in env else [])+[D+'/drv',T+'%s.%s.%d.so'%(i,a,k),'3','100000',*tx]
                    v.append(float(subprocess.run(c,capture_output=True,text=True,env={**os.environ,**env}).stdout.strip().split('\n')[-1].split('\t')[6]))
                o.append(nm+' '+' '.join('%.2f'%x for x in sorted(v)))
            print(i,a,k,' | '.join(o),flush=True)
