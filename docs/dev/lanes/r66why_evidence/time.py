"""r66why: the timing run, one process at a time, core 6. time.py [LAYOUTS]. Prints no figure."""
import os,subprocess,sys,time
O='/var/tmp/pcrec-pcrec/scratch/r66time/why'+os.environ.get('OUT2','').replace('1','2');N=int(sys.argv[1]) if sys.argv[1:] else 24
K=sorted(k for k in os.listdir(O) if os.path.exists(f'{O}/{k}/x24'));t0=time.time();n=bad=0
def run(k,a,o):
    global n,bad
    z=subprocess.run(['timeout','300','taskset','-c','6',*a],input=''.join(f'{O}/{k}/t/{t}\n' for t in sorted(os.listdir(f'{O}/{k}/t'))),capture_output=True,text=True)
    o.write(''.join(f'{k}\t{l}\n' for l in z.stdout.splitlines()));o.flush();n+=1;bad+=z.returncode!=0
    print('run',a[1],a[2] if a[1]=='time' else '',k,'rc',z.returncode,'load %.1f'%os.getloadavg()[0],'t %.0f'%(time.time()-t0),flush=True)
with open(O+'/time.tsv','w') as o:
    for j in range(1,N+1):
        for k in(K if j%2 else K[::-1]):run(k,[f'{O}/{k}/x{j}','time',str(j),'5','200000'],o)
# stlf hits, stlf refused, dispatch slots empty: front end, back end | L2 BTB override, decoder resteer, restarts, loads dispatched | no retire: load, not complete, empty; op queue empty
EV='35,224,1001a0,1001ea0'.replace('1001a0','1000001a0').replace('1001ea0','100001ea0')+',8b,91,96,129,a2d6,2d6,1d6,a9'
with open(O+'/pmc.tsv','w') as o:
    for j in(1,2,3,4):
        for k in[x for x in('o003','o017','o024','o016') if x in K]:run(k,[f'{O}/{k}/x{j}','pmc',EV],o)
print('time.py COMPLETE runs %d, failed %d, %.0f s'%(n,bad,time.time()-t0));sys.exit(bad!=0)
