"""the timing run: 3 rounds; a round = every program once for the search (time) and once for the match-here entry (here), pinned to core 6.
usage: time.py --dry | time.py [OUT] [KEY,KEY]      OUT default scratch/jumptab/time.tsv
columns: round, mode, round, text, form, samples, repeats, matches, answer hash, flags (1 answers moved, 2 counter shared, 4 differs from today),
cycles, instructions, branch misses, ns: medians; per byte (misses per KB) for time, per call for here"""
import subprocess,os,sys,time
E=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,E)
import build,pats
S=build.S;ROUNDS=int(os.environ.get("JT_ROUNDS","3"));REPS=9;NS=2000000
def jobs(ks):return [(r,m,k) for r in range(ROUNDS) for k in ks for m in('time','here')]
def texts(k,m):
    f=build.files(k)
    return f if m=='time' else [x for x in f if os.path.basename(x) in('prose','log','csrc') or x.endswith(('.pred','.scram','.g1'))]
if __name__=='__main__':
    ks=[k for k,_ in pats.PATS]
    if '--dry' in sys.argv:
        bad=[k for k in ks if not os.path.exists(f'{S}/b/{k}/x')]
        if bad:sys.exit('missing '+' '.join(bad))
        print(len(jobs(ks)),'cells');sys.exit(0)
    a=[x for x in sys.argv[1:]];out=a[0] if a else S+'/time.tsv'
    if len(a)>1:ks=a[1].split(',')
    n=0;t0=time.time()
    with open(out,'w') as o:
        print('load',os.getloadavg(),flush=True)
        for r,m,k in jobs(ks):
            z=subprocess.run(['taskset','-c','6',f'{S}/b/{k}/x',m,str(r),str(REPS),str(NS),*texts(k,m)],capture_output=True,text=True)
            for l in z.stdout.splitlines():o.write(f'{k}\t{l}\n')
            o.flush();n+=1
            print('cell',r,m,k,'rc',z.returncode,'load %.1f'%os.getloadavg()[0],'t %.0f'%(time.time()-t0),flush=True)
        print('load',os.getloadavg())
    print('time.py COMPLETE cells %d'%n)
