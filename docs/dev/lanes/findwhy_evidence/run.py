"""findwhy: run every arm on every kept text.  python3 run.py OUT RESULT REPS MIN_NS ARMS [ROUNDS] [IDS-FILE]
 row: round, id, arm, text, bytes, matches, hash, repeats, flags, cycles, instructions, taken branches, misses, ns (medians per byte)"""
import os,subprocess,sys,time
E=os.path.dirname(os.path.abspath(__file__));OUT,RES,REPS,NS,ARMS=sys.argv[1:6];R=int(sys.argv[6]) if len(sys.argv)>6 else 1
ids=set(open(sys.argv[7]).read().split()) if len(sys.argv)>7 else None
man=[l.rstrip('\n').split('\t') for l in open(OUT+'/man.tsv')];nat=[f'{OUT}/t/{n}' for n in('prose','log','csrc','csv')];n=bad=0;t0=time.time()
print('load',os.getloadavg(),flush=True)
with open(RES,'w') as o:
    for r in range(R):
        for m in man:
            if ids and m[0] not in ids:continue
            have=m[6].split(',');fs=[f'{OUT}/b/{m[0]}/{x}' for x in m[7].split(',') if x]+nat
            al=[a for a in ARMS.split(',') if a.rstrip('2') in have]
            al=al[r%len(al):]+al[:r%len(al)]                     # a different arm goes first each round
            for a in al:
                z=subprocess.run(['taskset','-c',os.environ.get('CPU','6'),os.environ.get('DRV',OUT+'/drv'),f'{OUT}/b/{m[0]}/{a.rstrip("2")}.so',REPS,NS,*fs],capture_output=True,text=True)
                if z.returncode:bad+=1;print('BAD',m[0],a,z.stderr[:200])
                for l in z.stdout.splitlines():o.write(f'{r}\t{m[0]}\t{a}\t{l}\n')
                n+=1
        o.flush();print('round',r,'programs',n,'load %.1f'%os.getloadavg()[0],'t %.0f'%(time.time()-t0),flush=True)
print(f'run.py COMPLETE programs {n} bad {bad}')
sys.exit(bad>0)
