"""pre.py BASE NEW LO HI: random patterns behind (?:^|x) (a one-pass search), at lowered limits: refusals and their advice, and
how many ship without a prefilter where an explicit factor ships with one (the count for 'should the second run choose')."""
import sys,os,re,subprocess,collections,threading,hashlib
from concurrent.futures import ThreadPoolExecutor
B,N,lo,hi=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
D=sys.argv[5]; os.makedirs(D,exist_ok=True)
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../k285b_evidence/sweep.py')).read()
G={}; exec('import random\n'+src[src.index('AT = ['):src.index('def job(i)')],G)
def run(b,p,o):
    f='%s/%d.c'%(D,threading.get_ident())
    r=subprocess.run(['timeout','60',b,'-p','rx','-o',f,'--features','all',*o,'--pattern',p],capture_output=True)
    e=r.stderr.decode('utf8','replace')
    if r.returncode==0:
        c=open(f).read(); st=dict(re.findall(r'#define RX_(ENGINE_SEL|VM_PREFILTER|UNROLL_K|ENGINE) (.*)',c))
        return 'ok',hashlib.md5(c.encode()).hexdigest(),st
    return ('INTERNAL' if 'internal error' in e else 'rc%d'%r.returncode),e.strip().split('\n')[-1],{}
def one(i):
    p,o=G['fz'](i); p='(?:^|x)'+p; C=collections.Counter(); X=[]
    o=[x for x in o if not x.startswith('--unroll')]
    if i%3==0 and '--size-cap=refuse' not in o: o=o+['--size-cap=refuse']
    b,n=run(B,p,o),run(N,p,o)
    C['%s->%s %s'%(b[0],n[0],'same' if b==n else 'diff')]+=1
    if b!=n and 0: X.append(('MOVED',i,o,p[:80],b[1][-150:],n[1][-150:]))
    m=re.search(r'try --unroll=(\d)',n[1])
    if m:
        ok=run(N,p,o+['--unroll='+m[1]])[0]=='ok'; C['advice '+('true' if ok else 'FALSE')]+=1
        if not ok: X.append(('FALSE ADVICE',i,o,p,n[1][-150:]))
    elif n[0]=='rc1' and 'too large' in n[1]:
        ks=[k for k in (1,2,3,4,6) if run(N,p,o+['--unroll=%d'%k])[0]=='ok']
        C['no advice, '+('a factor fits' if ks else 'none fits')]+=1
        if ks: X.append(('NOT ADVISED',i,o,p,ks,n[1][-150:]))
    elif n[0]=='ok' and n[2].get('VM_PREFILTER')=='"none"' and n[2].get('ENGINE_SEL')=='"size-cap-retry"':
        ks=[k for k in (1,2,3,4,6) if (lambda r:r[0]=='ok' and r[2].get('VM_PREFILTER')=='"hybrid"')(run(N,p,o+['--unroll=%d'%k]))]
        C['ships without prefilter, '+('a factor keeps it' if ks else 'no factor keeps it')]+=1
        if ks:
            k2=[k for k in ks if (lambda r:r[0]=='ok' and r[2].get('VM_PREFILTER')=='"hybrid"')(run(N,p,o+['--unroll=%d'%k,'-fno-one-pass-caret']))]; X.append(('KEEP ONLY IN ONE PASS' if not k2 else 'KEEP ALSO WITHOUT IT',i,o,p,ks,k2))
    return C,X
T=collections.Counter(); shown=collections.Counter()
with ThreadPoolExecutor(int(os.environ.get('P','6'))) as ex:
    for C,X in ex.map(one,range(lo,hi)):
        T+=C
        for x in X:
            shown[x[0]]+=1
            if (shown[x[0]]<=1 or x[0]=='NOT ADVISED'): print(x)
print('PRE DONE',hi-lo,dict(T),dict(shown))
