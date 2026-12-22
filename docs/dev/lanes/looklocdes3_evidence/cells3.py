"""cells3.py: rev 3's timing files (each by commit and path, or by generator, with its sha256), named cells and predictions by counts, and SPAN's population."""
import sys,os,subprocess,hashlib,random,glob,math,pickle; Z='/var/tmp/pcrec-pcrec/scratch/looklocdes3/'; sys.path.insert(0,Z); import pair,keep
from verdict3 import klass,verdict
from concurrent.futures import ThreadPoolExecutor
CM='98e1a5253'; G='/home/pcrec/projects/pcrec'
def gs(p): return subprocess.run(['git','-C',G,'show',CM+':'+p],capture_output=True,check=True).stdout
def ls(d): return subprocess.run(['git','-C',G,'ls-tree','-r','--name-only',CM,d],capture_output=True,text=True,check=True).stdout.split()
F={}; A={}
def put(k,b,a): F[k]=b; A[k]=a
put('english',b'\n'.join(gs(p) for p in ['README.md','CONTRIBUTING.md']+sorted(x for x in ls('docs/guide') if x.endswith('.md') and x.count('/')==2)),'git: README.md CONTRIBUTING.md docs/guide/*.md')
put('csource',gs('src/gen/emit_dfa.c')[:1<<20],'git: src/gen/emit_dfa.c, first 1 MiB')
ap=[x for x in ls('third_party') if x.endswith('apache_logs.txt')][0]; put('apache',gs(ap)[:1000000],'git: '+ap+', first 1,000,000')
sy=[x for x in ls('third_party') if x.endswith('synthetic_log_lines.txt')][0]; put('synthlog',gs(sy)[:1<<20],'git: '+sy)
put('json',gs('docs/dev/optloop/wf/wf_census.json')[:1<<20],'git: docs/dev/optloop/wf/wf_census.json, first 1 MiB')
T0='/var/tmp/pcrec-pcrec/scratch/looklocdes2/t/s_byte_'
for k in('keyvalue','random','randprint'): put(k,open(T0+k,'rb').read(),'spanreg.py texts(), seed 1221')
LG='am ar cs de el en es fa fr he hi ja ka km ko lo mr my pl pt ru si ta te th tr uk ur vi zh-CN zh-HK zh-TW'.split()
for l in LG: put('cv-'+l,pair.cut('\n'.join(pair.lines(l)[0::2]).encode()),'Common Voice 7a8ddd6eb server/data/%s, even lines, 256 KiB'%l)
u=lambda b:(b*(1<<20))[:(1<<20)//len(b)*len(b)]
for k,b in {'c-q':b'q~','c-z':b'z~','c-e':b'e~','c-e-acute':'é~'.encode(),'c-nearmiss':b'Content-Length: ~','c-status':b'status=~','c-keyon':b'key=on '}.items(): put(k,u(b),'%r repeated to 1 MiB'%b)
for k,b in F.items(): open(Z+'c/'+k,'wb').write(b)
D=dict(PROTO_PAIR='2',PROTO_DENY='1'); S=dict(PROTO_PAIR='2',PROTO_R8='2',PROTO_KEEP='1')
def comp(a,e,p):
    r=subprocess.run([pair.P,'--features','all','-p','rx']+a+['-o','-','--pattern',p.encode('utf8','surrogateescape') if isinstance(p,str) else p],capture_output=True,env=dict(os.environ,**e)); assert r.returncode==0,(p,r.stderr[:200]); return r.stdout
B=['-e','byte']; U=['-e','utf8']+pair.T; H=B+['--engine=vm','-fprefilter']
EV=[r'(?<=user=)\w+','(?<=status=)failed','(?<=item )done',r'(?<=id=)\d+','(?<=ab)c','(?<=ab)(?i:cdef)','(?<=nop)st','(?<=key=)[a-z]+',r'(?<=Content-Length: )\d','(?<=level=)error',r'(?<=host=)\w+',r'(?<=price: )\d+',r'(?<=Mr\. )[A-Z]\w+','(?<=Content-Type: )text',r'(?<=\$)\d+']
SP=[(B,p,t) for p,t in [('(?<=status=)failed','english apache keyvalue keyvalue/L c-status'),('(?<=key=)[a-z]+','csource keyvalue'),('(?<=item )done','english apache'),('(?<=ab)c','english english/L randprint'),(rb'(?<=\xc3\xa9a)bc','random'),(r'(?<=abc)\d','english csource'),
 (r'((?<=qz)e)\1','english c-e c-z'),(r'(?<=Content-Length: )\d','csource c-nearmiss'),('(?<="kind": ")compile','json'),('(?<="engine": ")vm','json'),('(?<=: )true','json apache'),('(?<=key=)on[a-z ]*,','english keyvalue c-keyon'),('(?<=foo)(?i)bar','english'),('(?<=(?i:ab))done','apache randprint')]]+[(H,r'(?<=abc)\d','english csource')]
SU=[(U,p,t) for p,t in [('(?<=status=)failed','keyvalue cv-de'),('(?<=é)e','cv-fr cv-ja c-e-acute'),('(?<=item )done','english apache'),(r'((?<=qz)e)\1','c-e c-z'),('(?<=ab)c','randprint')]]
TB=[(U,p,t) for p,t in [('(?<=é)e','cv-fr cv-de c-e c-e-acute'),('café','cv-fr english'),('Straße','cv-de'),('porzuć','cv-pl'),('Москва','cv-ru'),('ตลาด','cv-th'),('日本語','cv-ja'),('x86_64','english keyvalue'),('second','english'),('error','keyvalue randprint'),('foo[a-z]+bar','english english/L'),(r'\b[a-z]{8}\b','english'),('(?i)hallábamo','cv-es'),('(?i)Beğendiği','cv-tr'),('(?i)pójdzie','cv-pl'),('(?i)panną','cv-pl'),('(?i)récupère','cv-fr')]]
def cost(c,f,n,L):
    e=pair.exe(c)
    if L:
        o=e+'.L'
        if not os.path.exists(o):
            d=Z+'x/l_%d'%random.getrandbits(40); os.makedirs(d); open(d+'/rx.c','wb').write(c); open(d+'/rx.h','w').close(); subprocess.run(['gcc','-O2','-w','-include',d+'/rx.c','-I'+d,'-o',o,Z+'fl.c'],check=True)
        e=o
    z=pair.ins(e,f,0)[0]; x,t=pair.ins(e,f,2); return (x-z)/2/n,t
KIND=lambda t:'random' if t[:4]=='rand' else 'crafted' if t[:2]=='c-' else 'real'
def row(a,b,p,t,show=True,kind=None):
    f=t.split('/')[0]; X=F[f]; x,y=cost(a,Z+'c/'+f,len(X),'/L' in t),cost(b,Z+'c/'+f,len(X),'/L' in t); s=[pair.scanset(c) or set(range(256)) for c in(a,b)]; O,N=[100*sum(X.count(bytes([q])) for q in w)/len(X) for w in s]; r=y[0]/max(x[0],1e-9)
    c=(kind or KIND(f),O,N,len(s[0]),len(s[1]),s[0]==s[1],r,r,x[1]==y[1])
    if show: print('| `%s` | %s | %.2f to %.2f | %s | %.2f |'%(p if isinstance(p,str) else p.decode('latin1'),t,O,N,klass(*c[1:6]),r),flush=True)
    return c,x[0]
g=lambda v:math.exp(sum(map(math.log,v))/len(v))
cor=[q if isinstance(q,str) else q for q in pickle.load(open(Z+'fin_movers.pkl','rb'))['byte']]; mvu=pickle.load(open(Z+'fin_movers.pkl','rb'))['ub']
def pop(a,MV,fs):
    J=[]
    for p in [q for q in MV if isinstance(q,bytes)]+EV:
        n,s=comp(a,D,p),comp(a,S,p)
        if n!=s: J+=[(n,s,p,t) for t in fs]
    with ThreadPoolExecutor(3) as ex: R=list(ex.map(lambda j:row(*j,show=False,kind='random' if j[3][:4]=='rand' else 'pop'),J))
    return [c for c,x in R if x>=.001]
def end(nm,C,Q):
    q=[c[6] for c in Q if c[0]=='pop']; print('=> %s: population %d cells, gain %d, lose %d, mean x%.2f; verdict by counts: %s'%(nm,len(q),sum(x<.95 for x in q),sum(x>1.05 for x in q),g(q),verdict(C+Q)),flush=True)
R5='english csource apache synthlog keyvalue json randprint'.split()
for nm,L,MV,fs in(('SPAN byte',SP,cor,R5+['random']),('SPAN utf8',SU,mvu,R5+['cv-ru','cv-ja'])):
    print('##',nm); C=[row(comp(a,D,p),comp(a,S,p),p,t)[0] for a,p,ts in L for t in ts.split()]; end(nm,C,pop(L[0][0],MV,fs))
print('## TABLE'); C=[row(comp(['-e','utf8'],D,p),comp(U,D,p),p,t)[0] for a,p,ts in TB for t in ts.split()]
h=lambda b:hashlib.sha256(b).hexdigest()
for k,b in F.items(): print('FILE',k,len(b),h(b),A[k])
