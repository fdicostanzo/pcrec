import sys,subprocess,os,hashlib
t,w=sys.argv[1:3]; sys.path.insert(0,t+'/tests/memfn'); import routing_shape as rs
IF='#if defined(__GNUC__) && !defined(__clang__)\n'
def sect(cc,src,d):
    os.makedirs(d,exist_ok=True); open(d+'/o.c','w').write(src)
    r=subprocess.run([cc,'-O2','-Wall','-Wextra','-Werror','-c','o.c','-o','o.o'],cwd=d,capture_output=True,text=True)
    if r.returncode: return 'ERR '+r.stderr[:200]
    return hashlib.sha1(subprocess.run(['objdump','-d','-r','--no-show-raw-insn','o.o'],cwd=d,capture_output=True).stdout).hexdigest()[:10]
for p,fl in [(r'[a-z]+[A-Z]',[]),(r'\p{L}+[.?!]',[]),(r'(?:^|b)[a-c]+\d',['-e','utf8']),(r'(?:a+)+b',['-i','--no-captures'])]:
    def emit(*x):
        d=w+'/e'; os.makedirs(d,exist_ok=True)
        subprocess.run([t+'/build/pcrec','--features','all','-p','rx',*fl,*x,'-o',d+'/o.c','--pattern',p],check=True,capture_output=True)
        return open(d+'/o.c').read(), open(d+'/o.h').read() if os.path.exists(d+'/o.h') else None
    s,h=emit(); L=s.splitlines(True); i=L.index(IF); blk=L[i:i+5]
    mac=IF+'#define RX_LMWALK do { '+blk[1].strip()+' } while (0)\n#else\n#define RX_LMWALK do { '+blk[3].strip()+' } while (0)\n#endif\n'
    n=''.join(L[:i])+'        RX_LMWALK;\n'+''.join(L[i+5:])
    k=n.index('static ') ; k=n.rfind('\n',0,k)+1
    n=n[:k]+mac+n[k:]
    for a,(src) in (('block',s),('macro',n),('force',emit('--memfn=walk-rotated')[0]),('deny',emit('--memfn=no-walk-rotated')[0])):
        for cc in ('gcc','clang'):
            d=w+'/'+a+cc
            os.makedirs(d,exist_ok=True)
            if h: open(d+'/o.h','w').write(h)
            print(p,a,cc,sect(cc,src,d), 'routing:',rs.check(src)[1])
