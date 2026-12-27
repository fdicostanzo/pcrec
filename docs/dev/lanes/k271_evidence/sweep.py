"""sweep.py TREE BIN OUT: over the corpus, 8 arms: cells whose default artifact is not the switch's (movers) or whose first run ended; the counted work, and instructions of both."""
import sys,subprocess,os,re,threading
from concurrent.futures import ThreadPoolExecutor
T,B,OUT=sys.argv[1:4];sys.path.insert(0,T+'/scripts');import emit_sweep as E
pats=sorted({p[-1] for p in E.enumerate_corpus(T+'/build/pcrec',T,30)});pats=[p for p in pats if b'\0' not in p]
ARMS=[('byte',[]),('utf8',['-e','utf8']),('byte-nocap',['--no-captures']),('utf8-nocap',['-e','utf8','--no-captures']),('byte-dfa',['--engine=dfa']),('utf8-dfa',['-e','utf8','--engine=dfa'])]
env=dict(os.environ,PCREC_DFA_BUILD_TRACE='1');loc=threading.local()
def perf(a,p):
    q=subprocess.run(['perf','stat','-x,','-e','instructions:u','--',T+'/build/pcrec','-p','rx','--features','all','-o','/dev/null']+a+['--pattern',p],capture_output=True)
    return int(re.search(rb'(\d+),,instructions',q.stderr)[1])
def one(j):
    n,a,p=j
    q=subprocess.run([B,'-p','rx','--features','all','-o','-','--harness=one-pass-caret']+a+['--pattern',p],capture_output=True,timeout=300,env=env)
    fr=[l.decode() for l in q.stderr.split(b'\n') if l.startswith(b'FIRSTRUN')]
    r=subprocess.run([T+'/build/pcrec','-p','rx','--features','all','-o','-']+a+['-fno-one-pass-caret','--pattern',p],capture_output=True,timeout=300)
    strip=lambda b:re.sub(rb'pcrec[^\n]*one-pass[^\n]*','',b) if 0 else b
    moved=q.stdout!=r.stdout
    if not moved and not fr: return None
    # first run's counts: CUM lines up to the second attempt=0
    c=q.stderr.decode('latin1').split('DFABUILD\tattempt=0')
    cum=[l.split('\t')[1:] for l in (c[1] if len(c)>1 else '').split('\n') if l.startswith('CUM')]
    return n,p,moved,'; '.join(' '.join(f.split('\t')[2:]) for f in fr),cum,perf(a,p),perf(a+['-fno-one-pass-caret'],p),r.returncode,q.returncode
with ThreadPoolExecutor(4) as ex, open(OUT,'w') as f:
    for r in ex.map(one,[(n,a,p) for n,a in ARMS for p in pats]):
        if r:
            n,p,mv,fr,cum,i1,i0,r0,r1=r
            print(n,int(mv),fr or '-',i1,i0,r1,r0,'|'.join(','.join(c) for c in cum),repr(p)[2:-1],sep='\t',file=f,flush=True)
print('== sweep COMPLETE')
