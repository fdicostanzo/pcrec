"""pair.py MAIN|ASCII|BYTE|PLAIN: the pair rule's counts (pair_rule.txt). Writes pair_<pop>.tsv; one row a cell."""
import sys,os,re,random,hashlib,subprocess,unicodedata,glob,pickle
from concurrent.futures import ThreadPoolExecutor
Z='/var/tmp/pcrec-pcrec/scratch/looklocdes3/'; X='/var/tmp/pcrec-pcrec/scratch/looklocdes2/'; CV='/var/tmp/pcrec-pcrec/scratch/langtext/cv/'
P=Z+'P/build/pcrec'; T=['-I',X+'an','--analysis','u8flat']
U={'none':(['-e','utf8'],'0'),'F0':(['-e','utf8']+T,'0'),'F2':(['-e','utf8']+T,'2'),'P3':(['-e','utf8']+T,'3'),'P4':(['-e','utf8']+T,'4')}
BY={'F0':(['-e','byte'],'0'),'F2':(['-e','byte'],'2'),'P3':(['-e','byte'],'3'),'P4':(['-e','byte'],'4')}
def comp(arm,p):
    a,e=arm; b=p.encode('utf8','surrogateescape') if isinstance(p,str) else p
    if b'\0' in b: return None
    try: r=subprocess.run([P,'--features','all','-p','rx']+a+['-o','-','--pattern',b],capture_output=True,timeout=60,env=dict(os.environ,PROTO_PAIR=e))
    except subprocess.TimeoutExpired: return None
    return r.stdout if r.returncode==0 else None
strip=lambda c:re.sub(rb'(?m)^.*(FINDINGS|findings|REQ_WHY).*$',b'',c)
def scanset(c):
    m=re.search(rb'#define RX_REQ_RUN +"([^"@]*)@(\d+)(?:/([0-9a-f]*))?"',c)
    if m:
        k=int(m[2]); pos=re.findall(rb'\[[^\]]*\]|[0-9a-f]{2}',m[1]); q=pos[k]
        if q[:1]!=b'[':
            v=int(q,16); mk=int(m[3][2*k:2*k+2],16) if m[3] else 255
            return {b for b in range(256) if b&mk==v&mk}
        s=q[1:-1].decode(); out=set()
        for a,z in re.findall(r'([0-9a-f]{2})(?:-([0-9a-f]{2}))?',s): out|=set(range(int(a,16),int(z or a,16)+1))
        return out
    return {int(x) for x in re.findall(rb'memchr\([^;]*?, *(\d+),',c)[:1]}
def exe(c):
    h=hashlib.sha256(strip(c)).hexdigest()[:20]; e=Z+'x/'+h
    if not os.path.exists(e):
        d=Z+'x/d_%s_%d'%(h,random.getrandbits(40)); os.makedirs(d); open(d+'/rx.c','wb').write(c); open(d+'/rx.h','w').close()
        subprocess.run(['nice','gcc','-O2','-w','-include',d+'/rx.c','-I'+d,'-o',d+'/e',Z+'fa.c'],check=True); os.rename(d+'/e',e)
    return e
def ins(e,f,R):
    r=subprocess.run(['nice','perf','stat','-e','instructions:u','-x,',e,f,str(R)],capture_output=True,text=True,timeout=60)
    if r.returncode: raise RuntimeError(r.stdout[:80]+r.stderr[:80])
    return int(r.stderr.split(',')[0]),r.stdout.strip()
def cut(b,n=1<<18):
    b=b[:n]
    while True:
        try: b.decode(); return b
        except UnicodeDecodeError: b=b[:-1]
def lines(l):
    fs=sorted(f for f in glob.glob(CV+l+'__*.txt') if 'addresses' not in f and 'singleword' not in f) if l=='fr' else [CV+l+'__sentence-collector.txt']
    return [x for f in fs for x in open(f,encoding='utf8',errors='replace').read().split('\n') if x.strip()]
def words(l,ok,n,seed):
    L=lines(l); w=sorted({x for s in L[1::2] for x in re.findall(r'[^\W\d_]{4,9}',s) if ok(x)}); w=[x for x in w if all(unicodedata.category(c)[0]=='L' for c in x)]
    f=Z+'t/'+l; b=cut('\n'.join(L[0::2]).encode())
    if not os.path.exists(f): open(f,'wb').write(b)
    return random.Random(seed).sample(w,min(n,len(w))),f
def asc():
    out={}
    N=X+'N/'; rd=lambda *g:b'\n'.join(open(f,'rb').read() for q in g for f in sorted(glob.glob(N+q))); f=lambda b:bytes(c for c in b if c<128)[:1<<18]
    for k,b in dict(english=f(rd('README.md','CONTRIBUTING.md','docs/guide/*.md')),apache=f(rd('third_party/elastic*/apache_logs.txt')),csource=f(rd('src/gen/emit_dfa.c'))).items():
        p=Z+'t/a_'+k
        if not os.path.exists(p): open(p,'wb').write(b)
        out[k]=p
    return out
def phrases(l,ok,n,seed):
    words(l,lambda x:True,1,1); w=sorted({x for s in lines(l)[1::2] for x in re.findall(r'(?<!\w)[^\W\d_]{3,9} [^\W\d_]{3,9}(?!\w)',s) if ok(x)})
    return random.Random(seed).sample(w,n),Z+'t/'+l
def cells(pop):
    LG='cs pl tr pt de fr es vi ru el uk'.split()
    if pop=='PHRASE': return U,[('(?i)'+w,f) for l in LG for ws,f in [phrases(l,lambda x:not x.isascii(),20,1232)] for w in ws]
    if pop in('APH','APHB'): return (U if pop=='APH' else BY),[('(?i)'+w,f) for w in phrases('en',lambda x:x.isascii(),20,1232)[0] for f in asc().values()]
    if pop=='MAIN': return U,[('(?i)'+w,f) for l in 'cs pl tr pt de fr es vi ru el uk'.split() for ws,f in [words(l,lambda x:not x.isascii(),40,1231)] for w in ws]
    if pop=='PLAIN': return U,[(w,f) for l in 'cs pl tr pt de fr es vi ru el uk'.split() for ws,f in [words(l,lambda x:True,20,1223)] for w in ws]
    ws,_=words('en',lambda x:x.isascii(),40,1231); A=asc()
    if pop=='ASCII': return U,[('(?i)'+w,f) for w in ws for f in A.values()]
    if pop=='BYTEW': return BY,[('(?i)'+w,f) for w in ws for f in A.values()]
    mv=pickle.load(open(Z+'bytemov2.pkl','rb')); return BY,[(p,f) for p in mv for f in A.values()]
def main(pop):
    arms,C=cells(pop)
    def one(c):
        p,f=c; r={}
        try:
            for a in arms:
                s=comp(arms[a],p)
                if s is None: return (p,f,'refused')
                r[a]=(scanset(s),exe(s))
            b=open(f,'rb').read(); memo={}; o={}
            for a,(s,e) in r.items():
                if e not in memo: z=ins(e,f,0)[0]; q,t=ins(e,f,2); memo[e]=((q-z)/2/len(b),t)
                o[a]=(memo[e][0],memo[e][1],100*sum(b.count(bytes([x])) for x in s)/len(b),len(s),e[-20:])
            return (p,f,o)
        except Exception as x: return (p,f,'error '+str(x)[:100])
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,C))
    pickle.dump(R,open(Z+'pair2_%s.pkl'%pop,'wb')); print(pop,len(R),'refused/error',sum(isinstance(r[2],str) for r in R),{r[2] for r in R if isinstance(r[2],str)})
if __name__=='__main__':
    for p in sys.argv[1:]: main(p)
