"""count.py BIN SET LO HI: attempts per run and rows after a FINAL attempt, on a TRACE build; any internal error or invariant line."""
import sys,os,re,subprocess,collections,importlib.util
from concurrent.futures import ThreadPoolExecutor
B,which,lo,hi=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../k285b_evidence/sweep.py')).read()
src=src[src.index('U = ['):src.index('def job(i)')]
G={}; exec('import random\n'+src,G)
get={'ship':G['SHIP'].__getitem__,'fz':G['fz'],'big':G['big'],
     'pre':lambda i:((lambda po:('(?:^|x)'+po[0],po[1]))(G['fz'](i)))}[which]
env=dict(os.environ,PCREC_DFA_BUILD_TRACE='1')
def one(i):
    p,o=get(i)
    try: r=subprocess.run(['timeout','120',B,'-p','rx','-o','/dev/null','--features','all',*o,'--pattern',p],capture_output=True,env=env)
    except Exception as e: return i,0,[],str(e)
    e=r.stderr.decode('utf8','replace')
    a=[int(x) for x in re.findall(r'^DFABUILD\tattempt=(\d+)',e,re.M)]
    bad=[l for l in e.split('\n') if 'CANDORACLE' in l or 'internal error' in l]
    return i,max(a or [0])+1,re.findall(r'^CANDTRACE\tfallback\t\S+\t(\S+)',e,re.M),bad
H=collections.Counter(); best=(0,); nb=0; rows=collections.Counter()
with ThreadPoolExecutor(int(os.environ.get('P','4'))) as ex:
    for i,n,rw,bad in ex.map(one,range(lo,hi,int(os.environ.get('STEP','1')))):
        H[n]+=1; best=max(best,(n,i)); rows.update(rw)
        if bad: nb+=1; print('BAD',i,get(i),bad[:2]) if nb<8 else None
print('COUNT DONE',which,hi-lo,'max attempts in a run',best,'bad',nb,'over 40:',sum(v for k,v in H.items() if k>40)); print(dict(rows)); print(get(best[1])[1],get(best[1])[0][:120])
