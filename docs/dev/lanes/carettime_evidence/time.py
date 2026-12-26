"""the timing run (carettime_rule.md).    time.py --dry | time.py [OUT.tsv [ROUNDS REPS NS]] [--only WORD]
one process at a time, pinned to core 6. A round = every pattern's program once over all its cells; then the cells that are OVER or OPEN get as many rounds again.
OUT columns: key round call text arm flags cycles instructions branch-misses ns (medians of one pass)"""
import sys,os,subprocess,time,collections
sys.dont_write_bytecode=True;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import ana
def main():
    a=sys.argv[1:];w=a.pop(a.index('--only')+1) if '--only' in a else '';a=[x for x in a if x[:2]!='--'];C={i:c for i,c in ana.cells().items() if c.state=='ok' and w in c.grp+' '+c.enc+' '+c.pat};P=collections.OrderedDict()
    for i in C:P.setdefault(i[0],[]).append(i)
    lost=[i for i in C if not os.path.exists(f'{ana.B}/{i[0]}/t/{i[2]}')]+[k for k in P if not os.access(f'{ana.B}/{k}/x',os.X_OK)]
    if lost or not P:sys.exit('missing %d: %s'%(len(lost),lost[:3]))
    out=a[0] if a else ana.S+'/time.tsv';rounds,reps,ns=map(int,a[1:4]) if len(a)>3 else (3,7,300000);t0=time.time()
    if '--dry' in sys.argv:print(rounds*len(P),'runs');print(len(C),'cells');return
    n=bad=0
    def go(q,k,ids,o,word):
        z=subprocess.run(['timeout','120','taskset','-c','6',f'{ana.B}/{k}/x','time',str(q),str(reps),str(ns)],input=''.join(f'{c} {ana.B}/{k}/t/{t}\n' for _,c,t in ids),capture_output=True,text=True)
        o.write(''.join(f'{k}\t{l}\n' for l in z.stdout.splitlines()));o.flush();print(word,q,k,'rc',z.returncode,'load %.1f'%os.getloadavg()[0],'t %.0f'%(time.time()-t0),flush=True);return z.returncode!=0
    with open(out,'w') as o:
        for q in range(rounds):
            for k in (list(P) if q%2==0 else list(P)[::-1]):bad+=go(q,k,P[k],o,'run');n+=1
        G=collections.OrderedDict()
        for i in ana.again(C,ana.load(out)[0]):G.setdefault(i[0],[]).append(i)
        print('again: %d programs'%len(G))
        for q in range(rounds,2*rounds):
            for k in G:bad+=go(q,k,G[k],o,'again')
    print('time.py COMPLETE runs %d, failed %d, %.0f s'%(n,bad,time.time()-t0))
main()
