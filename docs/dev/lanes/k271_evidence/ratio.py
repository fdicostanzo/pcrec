"""ratio.py BIN HBIN FILE OUT ENC..: instructions of the default compile and of the switch's, how the first run ended, whether the artifact differs."""
import sys,subprocess,re
from concurrent.futures import ThreadPoolExecutor
B,H,F,OUT=sys.argv[1:5];ENC=sys.argv[5:] or ['utf8']
def run(a,p):
    q=subprocess.run(['timeout','90','perf','stat','-x,','-e','instructions:u','--',B,'-p','rx','-o','-']+a+['--pattern',p],capture_output=True)
    m=re.search(rb'(\d+),,instructions',q.stderr);return (int(m[1]) if m else -1),q.stdout,q.returncode
def one(j):
    e,p=j;i1,o1,r1=run(['-e',e],p);i0,o0,r0=run(['-e',e,'-fno-one-pass-caret'],p)
    h=subprocess.run(['timeout','90',H,'-p','rx','-e',e,'--harness=one-pass-caret','-o','/dev/null','--pattern',p],capture_output=True).stderr.decode('latin1')
    fr='; '.join(' '.join(l.split('\t')[2:]) for l in h.split('\n') if l.startswith('FIRSTRUN')) or '-'
    m=re.search(rb'define RX_ENGINE_SEL "([^"]*)',o1);m0=re.search(rb'define RX_ENGINE_SEL "([^"]*)',o0)
    return i1/max(i0,1),i1,i0,r1,r0,int(o1!=o0),fr,(m[1].decode() if m else '-'),(m0[1].decode() if m0 else '-'),e,p
J=[(e,l.rstrip('\n')) for e in ENC for l in open(F)]
with ThreadPoolExecutor(4) as ex,open(OUT,'w') as f:
    for r in ex.map(one,J):print('%.2f'%r[0],*r[1:],sep='\t',file=f,flush=True)
print('== ratio COMPLETE')
