import sys,re,subprocess,json,collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/pcrec/projects/pcrec/worktrees/needbyte/scripts')
import emit_sweep as E
b,out=sys.argv[1:3]
T='/home/pcrec/projects/pcrec/worktrees/needbyte'
pats=sorted({x[2] for x in E.enumerate_corpus(b,T,60)})
print(len(pats),type(pats[0]))
K=["REQ_BYTE","REQ_RUN","REQ_WHY","DFA_SCAN","DFA_PREFILTER","ENGINE","DFA_START","REQ_USE"]
def one(a):
    p,enc=a
    try: r=subprocess.run(['nice',b,'-p','rx','--features','all','-e',enc,'-o','-','--pattern',p],capture_output=True,timeout=60)
    except Exception as e: return None
    if r.returncode: return None
    t=r.stdout.decode('latin1')
    d={k:(m.group(1) if (m:=re.search(r'#define RX_%s\s+"?([^"\n]*)'%k,t)) else None) for k in K}
    d['p']=p.decode('latin1') if isinstance(p,bytes) else p.encode('utf-8','surrogateescape').decode('latin1'); d['enc']=enc
    import hashlib; d['h']=hashlib.sha1(r.stdout).hexdigest()
    return d
with ThreadPoolExecutor(3) as ex: res=[r for r in ex.map(one,[(p,e) for e in('byte','utf8') for p in pats]) if r]
json.dump(res,open(out,'w'))
c=collections.Counter((r['enc'],r['REQ_WHY'],r['DFA_SCAN'],r['DFA_PREFILTER']) for r in res if r['REQ_WHY']=='dominated')
for k,v in sorted(c.items(),key=str): print(v,k)
