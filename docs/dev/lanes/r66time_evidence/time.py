"""the timing run of r66time_rule.md.   time.py --dry | time.py [OUT.tsv] [LAYOUTS]      one process at a time, core 6. Prints no figure.
layouts 1..24 of every program; then 25..48 of the cells that are not HELD; then the follow-up program (`e`) of the cells that are OVER.
OUT columns: variant key layout call text arm flags cycles instructions branch-misses ns (medians of one pass)"""
import collections,os,subprocess,sys,time
sys.dont_write_bytecode=True;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import ana
def by(I):
    P=collections.OrderedDict()
    for i in I:P.setdefault(i[0],[]).append(i)
    return P
a=[x for x in sys.argv[1:] if x[:2]!='--'];out=a[0] if a else ana.S+'/time.tsv';N=int(a[1]) if len(a)>1 else ana.ROUND
if '--dry' in sys.argv:
    print(__import__('build').L,'links a program');sys.exit(0)
C=ana.cells();P=by(C);t0=time.time();n=bad=0
with open(out,'w') as o:
    def go(v,Q,js,word):
        global n,bad
        for j in js:
            for k in (list(Q) if j%2 else list(Q)[::-1]):
                z=subprocess.run(['timeout','120','taskset','-c','6',f'{ana.B}/{k}/{v}{j}','time',str(j),'5','200000'],input=''.join(f'{c} {ana.B}/{k}/t/{t}\n' for _,c,t in Q[k]),capture_output=True,text=True)
                o.write(''.join(f'{v}\t{k}\t{l}\n' for l in z.stdout.splitlines()));o.flush();n+=1;bad+=z.returncode!=0;print(word,v,j,k,'rc',z.returncode,'load %.1f'%os.getloadavg()[0],'t %.0f'%(time.time()-t0),flush=True)
    go('x',P,range(1,N+1),'run')
    if N==ana.ROUND and not bad:
        G=by(ana.again(C,ana.load(out)[0]['x']));print('again: %d programs'%len(G),flush=True);go('x',G,range(N+1,2*N+1),'again')
        T=ana.load(out)[0]['x'];G=by(i for i in C if ana.state(C[i],T[i])=='OVER');print('follow-up: %d programs'%len(G),flush=True);go('e',G,range(1,N+1),'follow')
print('time.py COMPLETE runs %d, failed %d, %.0f s'%(n,bad,time.time()-t0));sys.exit(bad!=0)
