"""ans.py A CFGA B CFGB: every pattern whose C differs between (A,CFGA) and (B,CFGB): B's answers vs libpcre2 at every start offset over
random subjects made of the pattern's own run/pieces, and counted loads at n,2n,4n of A and B over the regime units (dense in new first byte, old first byte, run, lookbehind)"""
import sys,re,os,tempfile,random; S='/var/tmp/pcrec-pcrec/scratch/looklocdes2/'; sys.path.insert(0,S); sys.path.insert(0,S+'N/tests/litscan')
from corp import *; import gate_growth as g; from concurrent.futures import ThreadPoolExecutor
A,ca,B,cb=sys.argv[1:5]; pre=sys.argv[5:]==['(?']
u8=cb!='byte' and cb!='fpf'
def strs(c):
    m=re.search(r'#define RX_REQ_RUN +"([^"]*)"',c); 
    run=m.group(1).split('@')[0].split('/')[0] if m else ''
    return bytes(int(re.match(r'\[?(..)',x).group(1),16) for x in re.findall(r'\[[^\]]*\]|[0-9a-f]{2}',run)) if run and 'none' not in run else b''
def mem(c): return [int(x) for x in re.findall(r'memchr\([^;]*?, *(\d+),',c)]
def one(p):
    r=comp(A,CFG[ca],p,['-o','-']); 
    with tempfile.TemporaryDirectory(dir=S) as d:
        os.mkdir(d+'/n'); os.mkdir(d+'/o')
        q=comp(B,CFG[cb],p,['-o',d+'/n/rx.c'])
        if r[0] or q[0]: return None
        comp(A,CFG[ca],p,['-o',d+'/o/rx.c'])
        a=open(d+'/o/rx.c',encoding='latin1').read(); b=open(d+'/n/rx.c',encoding='latin1').read()
        strip=lambda t:re.sub(r'(?m)^.*(BYTE_RATE|byte-rate|FINDINGS|ANALYSIS|analysis).*$','',t)
        if strip(a)==strip(b): return None
        pb=p if isinstance(p,bytes) else p.encode('utf-8','surrogateescape')
        run=strs(b) or strs(a); lits=sorted(set(re.findall(rb'[a-z0-9A-Z]',pb)))
        pcs=[run,run[:-1],run[1:],run[len(run)//2:],run+run,run+b'a',b' ',b'\n','é'.encode(),'日本語'.encode()]+[l for l in lits][:12]+[bytes([x]) for x in mem(b)[:1]+mem(a)[:1] if x<128]
        pcs=[x for x in pcs if x and b'\0' not in x and len(x)<18] or [b'a',b'b']
        if not u8: pcs+= [b'\xc3',b'\xff']
        cq=lambda s:'"%s"'%''.join('\\%03o'%x for x in s); res=[p,'?',[]]
        if b'\0' not in pb:
            opt='(PCRE2_UTF|PCRE2_MATCH_INVALID_UTF)' if u8 else '0'
            src=g.ANSWERS.replace('PIECES',', '.join(map(cq,pcs))).replace('PATTERN',cq(pb)).replace('OPTS',opt).replace('it < 1500','it < 600')
            open(d+'/a.c','w').write(src)
            k=subprocess.run(['gcc','-O1','-w','-I'+d+'/n',d+'/a.c',d+'/n/rx.c','-o',d+'/a','-lpcre2-8'],capture_output=True)
            if k.returncode: res[1]='nobuild'
            else:
                try:
                    k=subprocess.run([d+'/a','7'],capture_output=True,timeout=40); res[1]=k.stdout.decode('latin1').strip()[:150] if k.returncode!=3 else 'pcre2-refuses'
                except subprocess.TimeoutExpired: res[1]='timeout'
        try:
            for w in 'on': g.counter(S+'N',d+'/'+w)
            un=set()
            for x in (mem(b)[:1],mem(a)[:1]):
                if x and x[0]<128: un.add(bytes(x)+b'~')
            if run: un|={run+b'~',run[:max(1,len(run)//2)]+b'~',run[len(run)//2:]+b'~'}
            for u in sorted(un):
                for sfx in (b'~'+run,b''):
                    t={w:[g.loads(d+'/'+w,b'',u,2048*m,sfx)[1] for m in (1,2,4)] for w in 'on'}
                    gro={w:t[w][2]/max(t[w][0],1) for w in 'on'}
                    if gro['n']>4.6 : res[2].append((u,sfx!=b'',t['o'],t['n']))
        except subprocess.SubprocessError as e: res[2].append(('ERR',str(e)[:80]))
        return res
CL=['(?<=[%s]%s)%s'%(a,b,c) for a in ('àé','éa','日月','xy','éÉ','а-я') for b in ('','z','é','qz') for c in ('e','x\\d','(?:a.|.a)','é','[éè]t','e(?=é)','\\w+q','日')]
CL+=['(?<=qz)e','(?<=é)e','(?<=é)x','(?<=te)(?:z.|.z)','(?<=te)\\d*(?:z.|.z)','(?<=the )e[0-9]{1,3}xqz','(?<=foobarbaz)x.{0,3}quux','(?<=ab)ab[a-z]*q','(?<=\\x00\\x01)[a-z]+','((?<=qz)e)\\1','(?<=(foo))bar','(?<=x)qzjv[a-z]*\\d']
ps=CL if sys.argv[5:]==['CL'] else [p for p in corpus() if not pre or (b'(?' if isinstance(p,bytes) else '(?') in p]
with ThreadPoolExecutor(1) as ex: rs=[x for x in ex.map(one,ps) if x]
import collections
def cls(r):
    m=re.fullmatch(r'(\d+) (\d+)',r[1]); return 'ok' if m and int(m.group(2)) else 'ok-nohit' if m else 'DIFF' if r[1].startswith('DIFF') else r[1][:14]
print(sys.argv[2:],'movers',len(rs),collections.Counter(map(cls,rs)),'cells',sum(int(r[1].split()[0]) for r in rs if cls(r)[:2]=='ok'),'growing',sum(bool(r[2]) for r in rs),'growing only-new',sum(any(len(t)==4 and t[2][2]/max(t[2][0],1)<=4.6 for t in r[2]) for r in rs))
for r in rs:
    if cls(r)=='DIFF' or any(len(t)!=4 or t[2][2]/max(t[2][0],1)<=4.6 for t in r[2]): print(r)
