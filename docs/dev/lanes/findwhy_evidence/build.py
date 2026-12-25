"""findwhy: texts, arms and programs for every distinct search.
 python3 build.py POP.tsv CENDIR OUT [hand]     env: PCREC, TRACE (a -DPCREC_CAND_TRACE build), J
 OUT/t/{prose,log,csrc,csv}  256 KB natural texts      OUT/b/<id>/{none,late,dense,near}  made texts      OUT/b/<id>/<ARM>.so
 OUT/man.tsv: id, stop, cmps, width, stop offset, stop set size, arms, texts kept, pattern"""
import ctypes,os,random,re,subprocess,sys
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import arms
POP,CEN,OUT=sys.argv[1:4]
ROOT=subprocess.run(['git','-C',os.path.dirname(os.path.abspath(__file__)),'rev-parse','--show-toplevel'],capture_output=True,text=True).stdout.strip()
SENT=(b"the quick brown fox jumps over a lazy dog and "*200)[:4096]
def natural():
    os.makedirs(OUT+'/t',exist_ok=True);N=262144
    git=lambda f:subprocess.run(['git','-C',ROOT,'show','87db89f93:'+f],capture_output=True,check=True).stdout
    w=lambda n,b:open(f'{OUT}/t/{n}','wb').write(b[:N])
    w('prose',git('docs/dev/dev_journal.md'));w('csrc',b''.join(git(f) for f in('src/ir/dfa.c','src/ir/nfa.c','src/gen/emit_dfa.c')))
    w('log',open('/home/pcrec/projects/pcrec-bench/bench/loglines/throughput/t-256k-hit.bin','rb').read())
    r=random.Random(7);n=['Smith','Garcia','Okafor','Lindqvist','Tanaka','Moreau'];c=['Boston','Lyon','Osaka','Lagos','Malmo','Austin'];o=[b'id,date,name,city,amount,change,mail\n']
    for i in range(6000):o.append(b'%d,2026-%02d-%02d,%s,%s,%d.%02d,%+.1f,%s%d@example.com\n'%(10000+i,r.randint(1,12),r.randint(1,28),r.choice(n).encode(),r.choice(c).encode(),r.randint(1,9999),r.randint(0,99),r.uniform(-9,9),r.choice(n).lower().encode(),r.randint(1,99)))
    w('csv',b''.join(o))
def matches(so,s):
    f=ctypes.CDLL(so).rx_search;f.argtypes=[ctypes.c_char_p,ctypes.c_size_t,ctypes.c_size_t,ctypes.c_void_p];c=(ctypes.c_ssize_t*128)();p=n=0
    while p<=len(s) and f(s,len(s),p,c)==1:n+=1;p=c[1] if c[1]>c[0] else c[0]+1
    return n
def sets(pat,fl,enc,out):
    a=[os.environ['TRACE'],'-p','rx','--features','all,bool-ops','--no-captures','-o',out]
    if 'i' in fl:a.append('-i')
    if 'u' in fl:a.append('--ucp')
    if enc.startswith('utf'):a+=['-e','utf8']
    r=subprocess.run(a+[b'--pattern',pat],capture_output=True,env=dict(os.environ,PCREC_KIT_PROOF_TRACE='1')).stderr
    for l in r.split(b'\n'):
        if l.startswith(b'COVERSET\tcover\t'):return [{int(x,16) for x in p.split(b',')} for p in l.split(b'\t')[4].split(b';')]
def one(r):
    i=r[0];d=f'{OUT}/b/{i}';os.makedirs(d,exist_ok=True)
    k,dd=(open(f'{CEN}/{i}.{x}.c').read() for x in 'kd')
    A=arms.arms(k,dd);ok=[]
    for a,s in A.items():
        s=re.sub(r'#include "%s\.[kd]\.h"'%i,lambda m:'#include "%s/%s.k.h"'%(CEN,i),s)
        open(f'{d}/{a}.c','w').write(s)
        if subprocess.run(['gcc','-O2','-w','-shared','-fPIC','-o',f'{d}/{a}.so',f'{d}/{a}.c']).returncode==0:ok.append(a)
    pat=r[13].encode().decode('unicode_escape').encode('latin-1');S=sets(pat,r[3],r[4],d+'/z.c')
    if not S:return [i,r[9],r[10],r[8],'?','?',','.join(ok),'',r[13]]
    rnd=random.Random(int(re.sub(r'\D','',i)));so=d+'/K.so'
    pick=lambda s:rnd.choice(sorted(s&set(range(33,127)) or s&set(range(32,127)) or s))
    wit=lambda:bytes(pick(s) for s in S)
    best=max((b' ',b'-',b'a',b'\n',b'',b'1'),key=lambda z:matches(so,b''.join(z+wit()+z for _ in range(40))))
    m=arms.find(k);off=-1;ss=0
    if m:
        ix=arms.IDX.search(m[2])[1];x=re.search(r'([+-]) (\d+)',ix);off=int(x[1]+x[2]) if x else 0;ss=sum(arms.truth(m[2]))
    elif r[9]!='walk':off=0
    stop=S[off] if 0<=off<len(S) else S[0]
    # a pair or a memchr may stop at any position: the text of no candidate avoids every position's bytes when it can
    allb=set().union(*S) if not m else stop
    alt=[b for b in b' eaozEZ0-.\n\x01\x7f\x80\xff' if b not in allb] or [b for b in range(256) if b not in stop]
    kept=[];keep=lambda n,t:(open(f'{d}/{n}','wb').write(t),kept.append(n))
    if alt:
        none=bytes(alt[0] if b in allb else b for b in SENT)
        if matches(so,none)==0:
            keep('none',none);l=none+best+wit()+best
            if matches(so,l)==1:keep('late',l)
    den=b''.join(best+wit()+best for _ in range(9000//(len(S)+2)))[:8192]
    if matches(so,den)>20:keep('dense',den)
    # near misses: a match with its LAST byte (the only byte's context, at width 1) wrong, packed
    def miss():
        w=wit();bad=[b for b in b'x-.a0 Z_\x01\xff' if b not in S[-1] and (len(S)<2 or b not in stop)] or [b for b in range(256) if b not in S[-1]]
        return w[:-1]+bytes([bad[0]]) if bad and len(S)>1 else None
    if miss():
        nr=b''.join(miss() for _ in range(8192//len(S)))
        if matches(so,nr)*20<8192//len(S):keep('near',nr)
    return [i,r[9],r[10],str(len(S)),str(off),str(ss),','.join(ok),','.join(kept),r[13]]
if __name__=='__main__':
    natural();L=[l.rstrip('\n').split('\t') for l in open(POP)][1:]
    with Pool(int(os.environ.get('J','3'))) as p,open(OUT+'/man.tsv','w') as o:
        for x in p.imap(one,L):o.write('\t'.join(x)+'\n');o.flush()
    print('built',len(L))
