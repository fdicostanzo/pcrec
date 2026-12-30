#!/usr/bin/env python3
"""tieback: at a size limit put just above what the smallest other choice needs, is the default compile still refused?
Every size row of fit_rungs[] is made to matter on ordinary patterns. Two compilers with both byte limits lowered to 1000 at build time
(the options only raise); L1 also gives up a DFA after 400 set elements, so that every larger pattern arrives by "too many states" first.
  LOW=<L0 or L1> BASE=build/pcrec TRIAL=build/pcrec TESTS=tests BENCH=.../pcrec-bench/bench J=2 python3 -B ways.py > OUT.tsv
A row: kind of limit, the smallest other choice, its size, the default's size, pattern, encoding, the retry rows taken, the refusal.   build: see ways.sh"""
import os,sys,re,subprocess,resource,collections as C
from multiprocessing import Pool
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(D,'../capdesign_evidence'))
P=os.environ['LOW'];BIG='100000000'
ALT=[('-fno-prefilter',),('-fno-prefilter-collapse',),('--engine=vm',),('--harness=no-alt-island',),('-fno-landmark-walk',),
 ('--harness=no-anchored-dfa',),('--harness=no-premul-table',),('-fno-long-lookaround-dfa',),('-fno-req-handoff',),('-fno-one-pass-caret',),
 ('--engine=vm','--harness=no-alt-island','-fno-req-handoff'),('--harness=no-anchored-dfa','--harness=no-premul-table','-fno-landmark-walk')]
UNR=[('--unroll=1',),('--engine=vm','--unroll=1','--harness=no-alt-island','-fno-req-handoff')]
SLACK=400
def lim():resource.setrlimit(resource.RLIMIT_AS,(3<<30,3<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(10)
def run(k,o,total=BIG,code=BIG):
    pat,fl,enc,bo=k
    a=[P,'--features','all,bool-ops' if bo else 'all','-p','rx','--warn-emit-bytes=1','--max-emit-bytes='+str(total),'--max-emit-code-bytes='+str(code)]
    if 'i' in fl:a.append('-i')
    if 'u' in fl:a.append('--ucp')
    if enc in('utf8','utf-8'):a+=['-e','utf8']
    try:r=subprocess.run(a+list(o)+['-o','/dev/null' if 0 else '-','--pattern',pat],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=60,preexec_fn=lim)
    except subprocess.TimeoutExpired:return 'timeout','timeout'
    e=r.stderr.decode('latin-1')
    m=re.findall(r'large artifact: (\d+) bytes of emitted C source \((\d+) of code',e)   # the last: a compound's parts warn first
    if r.returncode==0 and m:return (int(m[-1][0]),int(m[-1][1])),''
    rows=[l.split('\t')[3].split()[0] for l in e.split('\n') if l.startswith('CANDTRACE\tfallback')]   # the retry rows, to the first refusal
    rows=rows[:rows.index('refuse')+1] if 'refuse' in rows else rows
    why=[l for l in e.split('\n') if l.startswith('pcrec: ') and ': warning:' not in l and ': note:' not in l]
    return None,','.join(rows)+'\t'+(why or [''])[-1][:110]
def one(it):
    k,tag=it
    if len(k[0])>100000:return []
    d,e=run(k,())
    if d in(None,'timeout'):return [('NODEFAULT',)]
    T=[(o,run(k,o)[0]) for o in ALT]
    T=[(o,t) for o,t in T if t and t!='timeout'];out=[('ASKED',)]
    for i,kind in((0,'source'),(1,'code')):
        best=min(T,key=lambda x:x[1][i],default=None)
        if not best:continue
        L=max(best[1][i]+SLACK,1000)
        if L>=d[i]:continue
        out.append(('TIGHT',kind))
        r,msg=run(k,(),total=L) if i==0 else run(k,(),code=L)
        if r is None:out.append(('HOLE',kind,' '.join(best[0]),best[1][i],d[i],k[0].decode('latin-1').encode('unicode_escape').decode(),enc_of(k),tag[0],msg))
        elif r=='timeout':out.append(('TIMEOUT',kind,k[0].decode('latin-1')))
    return out
def enc_of(k):return (k[2] or 'byte')+k[1]
if __name__=='__main__':
    import recount as RC
    X=list(RC.population().items());c=C.Counter()
    with Pool(int(os.environ.get('J','2'))) as p:
        for r in p.imap_unordered(one,X,chunksize=8):
            for t in r:
                if t[0] in('HOLE','TIMEOUT'):print('\t'.join(map(str,t)),flush=True)
                c[t[:2] if t[0]=='TIGHT' else (t[0],t[1],t[8].split('\t')[0],t[2]) if t[0]=='HOLE' else t[:1]]+=1
    print('#',len(X),'patterns');[print('#',n,*t) for t,n in sorted(c.items())]
