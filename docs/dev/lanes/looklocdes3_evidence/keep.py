"""keep.py: the second byte's test. Arms N (switch set: today's C), S (SPAN), K (SPAN, the byte that led today kept as REQUIRED). byte mode and utf8 with (b)."""
import sys,os,re,pickle,itertools,random,math,glob; Z='/var/tmp/pcrec-pcrec/scratch/looklocdes3/'; sys.path.insert(0,Z); import pair,subprocess
from concurrent.futures import ThreadPoolExecutor
T=pair.T
def comp(enc,env,p):
    a=['-e','byte'] if enc=='byte' else ['-e','utf8']+T
    b=p.encode('utf8','surrogateescape') if isinstance(p,str) else p
    if b'\0' in b: return None,b''
    try: r=subprocess.run([pair.P,'--features','all','-p','rx']+a+['-o','-','--pattern',b],capture_output=True,timeout=60,env=dict(os.environ,PROTO_ROW='1',**env))
    except subprocess.TimeoutExpired: return None,b''
    return (r.stdout if r.returncode==0 else None),r.stderr
A={'N':dict(PROTO_DENY='1'),'S':{},'K':dict(PROTO_KEEP='1')}
C=[p for p in pickle.load(open('/var/tmp/pcrec-pcrec/scratch/looklocdes2/corpus.pkl','rb')) if ('(?' in p if isinstance(p,str) else b'(?' in p)]
LB=['(?<=key=)','(?<=id=)','(?<=item )','(?<=price: )','(?<=qz)','(?<=")','(?<=user=)','(?<=> )']; HD=['on','up','host','done','error','t','[ab]c']; MD=['[a-z ]*','\\w*','[^\\n]*','.*','.{0,9}']; TL=[',',';','#','!','x',' -','z','"']
G=[a+b+c+d for a in LB for b in HD for c in MD for d in TL]
if __name__=='__main__':
    out={}
    for pop,P in(('corpus',C),('generated',G)):
        for enc in('byte','ub'):
            def one(p):
                n,_=comp(enc,A['N'],p); s,es=comp(enc,A['S'],p); k,ek=comp(enc,A['K'],p)
                return p,n is not None,n!=s,s!=k,b'PROTO keep' in ek,(re.findall(rb'PROTO row (\S+)',es) or [b'-'])[-1].decode(),(re.findall(rb'keep (\d+)',ek) or [b'0'])[-1]
            with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,P))
            out[pop,enc]=R; print(pop,enc,'compiled',sum(r[1] for r in R),'SPAN moves',sum(r[2] for r in R),'keep fires',sum(r[4] for r in R),'keep changes C',sum(r[3] for r in R),flush=True)
            if pop=='corpus': print([r[0] for r in R if r[3]][:12])
    pickle.dump(out,open(Z+'keep.pkl','wb'))
