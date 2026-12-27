"""census.py TREE OUT: how many distinct corpus patterns' C moves when each kit memchr writer looks at its first byte (trial build, env LOOK),
by encoding, captures on/off and with the one-pass lever; a mover is 'anchor' when the scan table says the pattern holds a start anchor."""
import sys,os,re,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
T,OUT=sys.argv[1:3];sys.path.insert(0,T+'/scripts');import emit_sweep as E
hb=T+'/build/pcrec-harness'
r=E.enumerate_corpus(T+'/build/pcrec',T,30)
pats=r[0] if isinstance(r,tuple) else r
pats=sorted({p if isinstance(p,(str,bytes)) else p[-1] for p in pats})
pats=[p for p in pats if b'\0' not in p]
print(len(pats),'distinct patterns',flush=True)
BASE=[('byte',[]),('utf8',['-e','utf8']),('byte-nocap',['--no-captures']),('utf8-nocap',['-e','utf8','--no-captures']),
      ('byte-nocap-lever',['--no-captures','--harness=one-pass-caret']),('utf8-nocap-lever',['-e','utf8','--no-captures','--harness=one-pass-caret'])]
def go(a,p,look):
    e=dict(os.environ);e.pop('LOOK',None)
    if look:e['LOOK']=look
    q=subprocess.run([hb,'-p','rx','--features','all','-o','-']+a+['--pattern',p],capture_output=True,env=e,timeout=60)
    return q.stdout if q.returncode==0 else None
def one(j):
    n,a,p=j;b=go(a,p,None)
    if b is None:return n,p,None,0,'',''
    s=subprocess.run([hb,'-p','rx','--features','all','-o','-','--harness=scan-choice']+a+['--pattern',p],capture_output=True).stderr
    anch=any(l.split(b'\t')[-1]!=b'no-anchor' for l in s.splitlines() if l.startswith(b'SCANCHOICE'))
    st=lambda k:(re.search(rb'_%s "([^"]*)"'%k,b) or [b'',b'-'])[1].decode()
    m=[]
    if b.count(b'memchr('):
        for w in('pf','fn','win'):
            if go(a,p,w)!=b:m.append(w)
    return n,p,m,anch,st(b'DFA_SCAN')+'/'+st(b'DFA_PREFILTER'),st(b'VM_PREFILTER')
C=collections.Counter()
with open(OUT,'w') as f,ThreadPoolExecutor(8) as ex:
    for n,p,m,anch,st,vm in ex.map(one,[(n,a,p) for n,a in BASE for p in pats],chunksize=1):
        if m is None:C[n,'refused']+=1;continue
        C[n,'compiled']+=1
        for w in m:C[n,w,'anchor' if anch else 'none']+=1;C[n,w,st]+=1
        if m:C[n,'any','anchor' if anch else 'none']+=1;f.write('\t'.join([n,','.join(m),str(int(anch)),st,vm,p if isinstance(p,str) else repr(p)])+'\n')
for k in sorted(C,key=str):print(*k,C[k],sep='\t')
