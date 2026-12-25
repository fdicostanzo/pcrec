# census.py BIN OUT: distinct corpus patterns, stamps under vm and default
import sys,re,json,subprocess
from concurrent.futures import ThreadPoolExecutor
W='/home/pcrec/projects/pcrec/worktrees/ceiling'
sys.path.insert(0,W+'/scripts')
import emit_sweep as es
B,OUT=sys.argv[1:3]
pats=sorted({p for *_,p in es.enumerate_corpus(B,W,60)},key=lambda x:x if isinstance(x,bytes) else x.encode('utf8','surrogateescape'))
def one(a):
    p,eng=a
    ex=['--engine=vm'] if eng=='vm' else []
    r=subprocess.run(['timeout','120',B,'-p','rx','--features','all',*ex,'-o','-','--pattern',p],capture_output=True)
    t=r.stdout
    g=lambda f:(lambda m:int(m[1]) if m else None)(re.search(rb'\.'+f+rb' = (-?\d+)',t))
    return (p if isinstance(p,str) else p.decode('latin1'),eng,r.returncode,g(b'subject_ceiling'),g(b'resume_frames'),g(b'trail_frames'),len(t))
with ThreadPoolExecutor(3) as ex: rows=list(ex.map(one,[(p,e) for p in pats for e in('def','vm')]))
json.dump(rows,open(OUT,'w'))
from collections import Counter
for e in('def','vm'):
    c=Counter(r[3] for r in rows if r[1]==e); print(e,len(pats),'none/ref',c[None],'zero',c[0],'stamped',sum(v for k,v in c.items() if k)); print(c.most_common(25))
