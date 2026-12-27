"""movers.py TREE OLDTREE OUT: over the distinct corpus patterns, exit code + C + messages: the switch's build against the old default (must be equal),
the new default against the old build under its lever (must be equal), and the patterns the new default moves."""
import sys,subprocess,collections,re
from concurrent.futures import ThreadPoolExecutor
T,O,OUT=sys.argv[1:4];sys.path.insert(0,T+'/scripts');import emit_sweep as E
pats=sorted({p[-1] for p in E.enumerate_corpus(T+'/build/pcrec',T,30)});pats=[p for p in pats if b'\0' not in p]
ARMS=[('byte',[]),('utf8',['-e','utf8']),('byte-nocap',['--no-captures']),('utf8-nocap',['-e','utf8','--no-captures']),('byte-vm',['--engine=vm']),('byte-dfa',['--engine=dfa'])]
def go(b,a,p):
    q=subprocess.run([b,'-p','rx','--features','all','-o','-']+a+['--pattern',p],capture_output=True,timeout=120)
    er=b'\n'.join(l for l in q.stderr.split(b'\n') if not l.startswith(b'FIRSTRUN'))
    return q.returncode,q.stdout,er
def one(j):
    n,a,p=j
    new=go(T+'/build/pcrec',a,p);off=go(T+'/build/pcrec',a+['-fno-one-pass-caret'],p)
    old=go(O+'/build/pcrec',a,p);lev=go(O+'/build/pcrec-harness',a+['--harness=one-pass-caret'],p)
    sc=lambda x:(re.search(rb'DFA_SCAN "([^"]*)"',x[1]) or [b'',b'-'])[1].decode()
    return n,p,off==old,new==lev,new!=old,sc(old),sc(new),old[0],new[0]
C=collections.Counter()
with open(OUT,'w') as f,ThreadPoolExecutor(8) as ex:
    for n,p,same,lev,mv,a,b,ro,rn in ex.map(one,[(n,a,p) for n,a in ARMS for p in pats]):
        C[n,'patterns']+=1;C[n,'compile']+=rn==0
        if not same:C[n,'OFF IS NOT OLD']+=1;f.write('OFF\t%s\t%r\n'%(n,p))
        if not lev:C[n,'ON IS NOT THE LEVER']+=1;f.write('LEVER\t%s\t%r\n'%(n,p))
        if mv:C[n,'moved']+=1;C[n,'moved',a+' > '+b]+=1;f.write('MOVED\t%s\t%s\t%s\t%d\t%d\t%r\n'%(n,a,b,ro,rn,p))
for k in sorted(C,key=str):print(*k,C[k],sep='\t')
