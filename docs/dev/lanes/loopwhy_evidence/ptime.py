"""python3 ptime.py OUT ROUNDS CPU MIN_NS: times the prebuilt objects of both lists and the named pattern, one process on one core. Four rounds a code placement; the arm that goes first rotates."""
import sys,os,subprocess
D='/var/tmp/pcrec-pcrec/scratch/loopwhy';out,K,cpu,ns=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4];LAY=(0,16,32,48);A=['O','N','Q','F']
S=[('fresh2','f2.out','fresh2_texts.tsv','fresh2/b0'),('fresh','f1.out','fresh_texts.tsv','fresh/b0'),('named','f3.out','fresh3_texts.tsv','fresh3/b0')]
J=[(s,o,l.rstrip('\n').split('\t'),b) for s,o,t,b in S for l in open(f'{D}/{t}')]
if K==0:
    miss=[p for s,o,(i,t),b in J for p in [f'{D}/{o}.so/{i}.{a}.{z}.so' for a in A for z in LAY]+[f'{D}/{b}/{x}' if x[:2]=='t/' else f'{D}/{b}/b/{i}/{x}' for x in t.split()] if not os.path.exists(p)]
    print('patterns',len(J),'missing files',len(miss),*miss[:3]);sys.exit(bool(miss) or not os.access(D+'/drv',os.X_OK))
bad=0
with open(out,'w') as f:
    for k in range(K):
        for s,o,(i,t),b in J:
            X=[f'{D}/{b}/{x}' if x[:2]=='t/' else f'{D}/{b}/b/{i}/{x}' for x in t.split()]
            for a in A[k%4:]+A[:k%4]:
                q=subprocess.run(['taskset','-c',cpu,D+'/drv',f'{D}/{o}.so/{i}.{a}.{LAY[k//4%4]}.so','3',ns,*X],capture_output=True,text=True)
                if q.returncode:bad+=1;print('BAD',i,a,q.stderr[:80]);continue
                f.writelines(f'{s}:{i}\t{a}\t{k}\t{l}\n' for l in q.stdout.splitlines())
        f.flush();print('round',k+1,'of',K,flush=True)
print('ptime COMPLETE programs',len(J)*4*K,'bad',bad);sys.exit(bad>0)
