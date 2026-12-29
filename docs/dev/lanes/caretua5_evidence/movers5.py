"""movers5.py TREE OLDBIN: over the distinct corpus patterns: exit code + C + messages of TREE's build against OLDBIN (lane/caretua4), default and with the switch."""
import sys,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
T,O=sys.argv[1:3];sys.path.insert(0,T+'/scripts');import emit_sweep as E
pats=sorted({p[-1] for p in E.enumerate_corpus(T+'/build/pcrec',T,30)});pats=[p for p in pats if b'\0' not in p]
ARMS=[('byte',[]),('utf8',['-e','utf8']),('byte-nocap',['--no-captures']),('utf8-nocap',['-e','utf8','--no-captures']),('byte-vm',['--engine=vm']),('byte-dfa',['--engine=dfa'])]
def go(b,a,p):
    q=subprocess.run([b,'-p','rx','--features','all','-o','-']+a+['--pattern',p],capture_output=True,timeout=120);return q.returncode,q.stdout,q.stderr
def one(j):
    n,a,p=j;return n,p,go(T+'/build/pcrec',a,p)==go(O,a,p)
C=collections.Counter()
J=[(n+s,a+x,p) for n,a in ARMS for s,x in (('',[]),(' switch',['-fno-one-pass-caret'])) for p in pats]
with ThreadPoolExecutor(4) as ex:
    for n,p,same in ex.map(one,J):
        C[n,'patterns']+=1;C[n,'DIFFERENT']+=not same
        if not same:print('DIFF',n,p,flush=True)
for k in sorted(C):print(*k,C[k],sep='\t')
print('== movers5 COMPLETE')
