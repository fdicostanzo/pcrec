"""loopmend: makes the bundle.  PCREC=.. TRACE=(a -DPCREC_CAND_TRACE build) python3 -B build.py BUNDLE-DIR
 BUNDLE/{run.sh,drv.c} copied; list.tsv: id, texts; p/<id>.c both programs (-DLM_ROW is the row); t/<natural, short, cold>; b/<id>/<made>
 $E/man.tsv: id, compares, bucket, half, window width, texts, flags, pattern, bytes grown (text+constants, gcc -O2)"""
import ctypes,os,random,re,shutil,subprocess,sys
from multiprocessing import Pool
E=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.abspath(E+'/../../../..');sys.path.insert(0,E)
import arms,pop0
OUT=sys.argv[1];P=os.environ['PCREC'];TR=os.environ['TRACE'];TMP=OUT+'.tmp';BASE='986adde73'
NAT=('prose','log','source','records');SENT=(b"the quick brown fox jumps over a lazy dog and "*200)[:4096]
BAN=re.compile(rb'frank|dicostanzo|claude|pcrec@|/home/|/Users/|[\w.]+@[\w.]+\.\w+|192\.168|100\.69|duxevents',re.I)
def natural():
    N=262144;git=lambda f:subprocess.run(['git','-C',ROOT,'show',BASE+':'+f],capture_output=True,check=True).stdout
    def w(n,b):
        b=b''.join(l for l in b.splitlines(True) if not BAN.search(l));assert len(b)>=N,(n,len(b));open(f'{OUT}/t/{n}','wb').write(b[:N]);return b
    p=w('prose',b''.join(git('docs/spec/'+f) for f in('match_api.md','tuning.md')))
    w('source',b''.join(git('memfn/src/'+f) for f in('compose.c','finder.c','generic.c','formhash.c','window_ren.c','ofsskip.c','kit.h')))
    l=w('log',git('third_party/elastic-examples-apache-logs-bc53b584/apache_logs.txt')[300000:])
    r=w('records',git('third_party/ucd-16.0.0/UnicodeData.txt'))
    s=b''.join(b[k*9000+500:k*9000+560] for k in range(40) for b in(p,l,r))[:8192]          # 256 subjects of 8..40 bytes, cut in the driver
    for n in('short','cold'):open(f'{OUT}/t/{n}','wb').write(s)
def matches(f,s):
    c=(ctypes.c_ssize_t*128)();p=n=0
    while p<=len(s) and f(s,len(s),p,c)==1:n+=1;p=c[1] if c[1]>c[0] else c[0]+1
    return n
def sets(pat,fl):
    r=subprocess.run([TR,*pop0.args(fl),'-o',f'{TMP}/{os.getpid()}.z','--pattern',pat],capture_output=True,env=dict(os.environ,PCREC_KIT_PROOF_TRACE='1')).stderr
    for l in r.split(b'\n'):
        if l.startswith(b'COVERSET\tcover\t'):return [{int(x,16) for x in p.split(b',')} for p in l.split(b'\t')[4].split(b';')]
def one(r):
    i,_,fl,n,off,ss,bk,half,pe=r;pat=pe.encode().decode('unicode_escape').encode('latin-1');d=f'{OUT}/b/{i}';os.makedirs(d,exist_ok=True)
    text=subprocess.run([P,*pop0.args(fl),'-o','-','--pattern',pat],check=True,capture_output=True).stdout.decode('latin-1')
    src,L=arms.both(text);src+=f'\n#ifdef LM_ROW\nconst unsigned char *lm_table = {L["h"]}st;\n#endif\n'
    open(f'{OUT}/p/{i}.c','w',encoding='latin-1').write(src)
    sz=[]
    for a in('','-DLM_ROW'):
        o=f'{TMP}/{i}{a}.o';subprocess.run(['gcc','-O2','-w',*([a] if a else []),'-c','-o',o,f'{OUT}/p/{i}.c'],check=True)
        q=subprocess.run(['size','-A',o],capture_output=True,text=True).stdout;sz.append(sum(int(l.split()[1]) for l in q.splitlines() if l.startswith(('.text','.rodata'))))
    so=f'{TMP}/{i}.so';subprocess.run(['gcc','-O2','-w','-shared','-fPIC','-o',so,f'{OUT}/p/{i}.c'],check=True)
    g=ctypes.CDLL(so).rx_search;g.argtypes=[ctypes.c_char_p,ctypes.c_size_t,ctypes.c_size_t,ctypes.c_void_p]
    S=sets(pat,fl);stop={x for x in range(256) if L['truth'][x]};non=set(range(256))-stop;rnd=random.Random(i)
    ok=lambda s:sorted(s&set(range(33,127)) or s&set(range(32,127)) or s);kept=[];keep=lambda n,b:(open(f'{d}/{n}','wb').write(b),kept.append(n))
    if S:
        wit=lambda:bytes(rnd.choice(ok(s)) for s in S);sep=(b' ',b'-',b'a',b'\n',b'',b'1',b'x',b',');mc=lambda s:matches(g,s)
        cs=[(mc(b''.join(a+wit()+z for _ in range(40))),a,z) for a in sep+(b'0x',b'::') for z in sep+(b'h',b'(',b':',b'@')];best=max(cs,key=lambda c:c[0])[1:]
        alt=[b for b in b' eaozEZ0-.\n\x01\x7f\x80\xff' if b in non] or sorted(non)
        if alt:
            t=bytes(alt[0] if b in stop else b for b in SENT)
            if mc(t)==0:
                keep('none',t)
                for _ in range(20):
                    l=t+best[0]+wit()+best[1]
                    if mc(l)==1:keep('late',l);break
        den=b''.join(best[0]+wit()+best[1] for _ in range(9000//(len(S)+2)))[:8192]
        if mc(den)>20:keep('dense',den)
        # near: the stop byte found, the window or the condition beside it failing, packed
        o=int(off);cand=[]
        if len(S)>1:
            for k in range(len(S)-1,-1,-1):
                bad=[b for b in b'x-.a0 Z_\x01\xff' if b not in S[k]]
                if k!=o and bad:cand.append(b''.join((lambda w:w[:k]+bytes([bad[0]])+w[k+1:])(wit()) for _ in range(8192//len(S))))
        for a in sep+(b'0x',):
            for z in sep:cand.append(b''.join(a+wit()+z for _ in range(8192//(len(S)+len(a+z))))[:8192])
        fails=lambda t:sum(b in stop for b in t)
        cand=[t for t in cand if fails(t)>=len(t)//8 and mc(t)*20<fails(t)]
        if cand:keep('near',max(cand,key=fails))
    if non:keep('freq.set',bytes([min(len(ok(stop)),255)])+bytes(ok(stop)[:255])+bytes(ok(non)))
    T=['t/'+x for x in NAT+('short','cold')]+kept
    return i,n,bk,half,str(len(S) if S else 0),' '.join(T),fl,pe,str(sz[1]-sz[0])
if __name__=='__main__':
    for x in('t','p','b'):os.makedirs(f'{OUT}/{x}',exist_ok=True)
    os.makedirs(TMP,exist_ok=True);natural();R=[l.rstrip('\n').split('\t') for l in open(E+'/sel.tsv')][1:]
    for x in('run.sh','drv.c','README.txt'):shutil.copy(f'{E}/bundle/{x}',OUT)
    with Pool(int(os.environ.get('J','4'))) as p:L=p.map(one,R,chunksize=2)
    open(E+'/man.tsv','w').write(''.join('\t'.join(x)+'\n' for x in L));open(OUT+'/list.tsv','w').write(''.join(f'{x[0]}\t{x[5]}\n' for x in L))
    print('patterns',len(L),{t:sum(t in x[5].split() for x in L) for t in('none','late','dense','near','freq.set')})
    for b in('ctl','3','4','5','6','7'):print(b,'near',sum('near' in x[5].split() for x in L if x[2]==b),'grown',sorted(int(x[8]) for x in L if x[2]==b)[::6])
