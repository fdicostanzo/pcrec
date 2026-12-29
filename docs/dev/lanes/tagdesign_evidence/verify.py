"""every group of every match, the model against libpcre2 10.46.   verify.py big|pop|cases|random|pieces   (env J processes, IDENT, PLANT)
big: big.py's patterns, their texts whole and line by line, and 3,000 mutated lines. pop: the 375 patterns of tagcensus with a moving
group. cases: the spike's 70 hard ones. Subjects of pop and cases: fixcap_fact's, and 3,000 random strings over the pattern's own letters."""
import os,sys,random,struct,subprocess,csv,hashlib
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(H+'/../../../..');sys.path.insert(0,H)
import tagmodel as M,gen,big
from gen import tdfa
S=os.environ.get('OUT','/var/tmp/pcrec-pcrec/scratch/tagdesign/v');csv.field_size_limit(1<<24)
PRE='#include <stddef.h>\n#include <string.h>\n#define PCREC_UNSET ((ptrdiff_t)-1)\n'
def wr(f,subs):
    with open(f,'wb') as o:o.write(b''.join(struct.pack('I',len(x))+x for x in subs))
def one(a):
    name,flags,pat,utf,subs=a;d='%s/%s'%(S,hashlib.sha256(repr((name,flags,pat,utf)).encode()).hexdigest()[:12]);os.makedirs(d,exist_ok=True)
    try:
        m=M.Mach(pat,flags,utf);cc=gen.code(m)
        try:ct=gen.table(m)
        except gen.No:ct=None
    except (gen.No,tdfa.Unsupported,tdfa.TooBig,RecursionError) as e:return name,pat,'SKIP %s %s'%(type(e).__name__,e),None
    fs=[]
    for n,t in(('code',cc),('table',ct)):
        if t:
            open(f'{d}/{n}.c','w').write(PRE+t+f'void fin_{n}(const unsigned char*b,size_t n,size_t S,size_t E,ptrdiff_t(*c)[2]){{tagged_finish(b,n,S,E,c);}}\n');fs.append(f'{d}/{n}.c')
    z=subprocess.run(['gcc','-O1','-w',f'-DNG={m.nc+1}']+(['-DHAVE_TABLE'] if ct else [])+fs+[H+'/vdrv.c','-lpcre2-8','-o',d+'/v'],capture_output=True,text=True)
    if z.returncode:return name,pat,'GCC '+z.stderr[:300],None
    open(d+'/p','wb').write(pat);wr(d+'/s',subs)
    op=(8 if 'i' in flags else 0)|(0x20 if 's' in flags else 0)|(0x80 if 'x' in flags else 0)|(0x400 if 'm' in flags else 0)|(0x80000 if utf else 0)|(0x20000 if 'u' in flags else 0)
    try:z=subprocess.run([d+'/v',str(op),d+'/p',d+'/s'],capture_output=True,timeout=300)
    except subprocess.TimeoutExpired:return name,pat,'TIMEOUT',None
    return name,pat,z.stdout.decode('latin-1').strip() or 'rc %d'%z.returncode,m.facts()
def jobs(k):
    if k=='big':
        for n,f,p,o,t in big.rows():
            r=random.Random(n);L=t.split(b'\n');al=bytes(set(t));mu=[]
            for _ in range(3000):
                x=bytearray(r.choice(L))[:400]
                for _ in range(r.randrange(1,5)):
                    i=r.randrange(len(x)+1)
                    if r.random()<.5:x[i:i+1]=bytes([r.choice(al)])
                    elif r.random()<.5:x[i:i]=bytes([r.choice(al)])
                    else:x[i:i+r.randrange(6)]=b''
                mu.append(bytes(x))
            yield n,f,p,False,[t]+[x[:4000] for x in L]+mu
        return
    if k=='pieces':                              # the two large patterns whose copies the damaged lines of `big` never reach: subjects built from the pattern's own pieces
        r=random.Random(5);R={x[0]:x for x in big.rows()}
        for n,L in(('py-trace',['File "','a','", line ','1','23',', in ','f','"',' ','\n']),('iso8601-moment',['2024','-','01','02','W','12','T',' ',':','30','.5','+','05','Z','+002024','\n','123'])):
            n,f,p,o,t=R[n];yield n,f,p,False,[''.join(r.choice(L) for _ in range(r.randint(3,16))).encode() for _ in range(200000)]+([''.join(r.choice(x) for x in(['','\n',' '],['2024-','+002024-'],['01-02','W12','W12-3','123','12'],['T',' ',''],['12','12:30','12:30:45','12:30:45.5',''],['+05','-0530','+05:30','Z',' Z','  Z',''],['','\n','\nZ','x'])).encode() for _ in range(20000)] if n[0]=='i' else [])
        return
    if k=='random':                              # patterns drawn from a small grammar: loops, options, nested groups over a, b and .
        r=random.Random(int(os.environ.get('SEED','1')))
        def g(d):
            q=r.randrange(9 if d else 3)
            return r.choice('ab') if q<2 else '.' if q==2 else '('+g(d-1)+')' if q<5 else g(d-1)+g(d-1) if q<7 else '(?:'+g(d-1)+'|'+g(d-1)+')' if q==7 else '(?:'+g(d-1)+')'+r.choice(['*','+','?','*?','+?','??','{1,3}','{2}'])
        for i in range(int(os.environ.get('N','1500'))):
            p=g(6)
            while not 6<len(p)<60 or '(' not in p.replace('(?:',''):p=g(6)
            yield 'r%d'%i,'',p.encode(),False,[bytes(r.choice(b'aabbc') for _ in range(r.randrange(0,14))) for _ in range(1500)]
        return
    import fixcap_fact as F
    if k=='cases':
        import cases;R=[(n,p,f,False,al) for n,p,f,al in cases.CASES]
    else:R=[(r['name'],r['pattern_esc'].encode('latin-1').decode('unicode_escape').encode('latin-1'),r['flags'],r['enc']=='utf8',None) for r in csv.DictReader(open(H+'/../tagcensus_evidence/count.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE) if r['tracked']=='1']
    for n,p,f,u,al in R:
        r=random.Random(n)
        try:s=list(F.subjects(p,f,u,r))
        except Exception:s=[]
        try:lit=sorted(set(F.literal_bytes(F.parse(p,f,u)[0])))[:8]
        except Exception:lit=[]
        lit=[c for c in lit if c<128] or sorted(set(c for c in p if chr(c).isalnum()))[:6] or [97,98]
        lit=(list(al.encode() if isinstance(al,str) else al) if al else lit);ex=[32,48,10,120]
        s+=[bytes(r.choice(lit+(ex if i%3==0 else [])) for _ in range(r.randint(0,20))) for i in range(3000)];yield n,f,p,u,s
if __name__=='__main__':
    k=sys.argv[1];n=bad=skip=ref=0;tot=[0,0,0]
    with Pool(int(os.environ.get('J','2'))) as P:
        for name,pat,res,fx in P.imap(one,jobs(k)):
            n+=1;l=res.splitlines()[-1]
            if fx is None:skip+=1
            elif l.startswith('refused'):ref+=1
            elif not l.startswith('subjects') or any(int(x)for x in[l.split()[i+1] for i,q in enumerate(l.split()) if q.endswith('-bad')]):bad+=1
            else:
                q=l.split();tot[0]+=int(q[1]);tot[1]+=int(q[3]);tot[2]+=int(q[5])
            print(name,pat.decode('latin-1')[:120].replace('\n','\\n'),res.replace('\n',' | '),'' if fx is None else 'states=%(states)d regs=%(regs)d copies=%(copies)d'%fx,sep='\t');sys.stdout.flush()
    print('TOTAL patterns',n,'skipped',skip,'refused by libpcre2 itself',ref,'with a wrong answer',bad,'| clean ones: subjects %d matches %d groups set %d'%tuple(tot))
