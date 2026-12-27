"""What a repair costs where the search wins.   repair.py VARIANT.. : the page's 54 patterns in each encoding, find-all over the three ordinary texts at 64 KiB, the changed artifact in the twin arm
VARIANT as one.py's ("peek", "thread", "peek ;; thread"; a pattern the change does not touch keeps the search as it is). 6 layouts (the residue and the slot vary), 3 samples each. env J, LAY
SET=over: instead, every cell the frozen run called OVER or OPEN, each with its limit"""
import collections,os,random,statistics as st,subprocess,sys,time
from multiprocessing.pool import ThreadPool
sys.dont_write_bytecode=True;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../carettime_evidence'];import ana,one
S=one.S+'/repair';B=one.B;L=int(os.environ.get('LAY','6'));A=['{ "today", ta_search, ta_match }','{ "twin", tb_search, tb_match }','{ "new", zw_search, zw_match }']
C=[c for c in ana.cells().values() if c.grp=='listed' and c.call=='A' and c.text in('ord-spec.65536','ord-source.65536','ord-log.65536') and c.state=='ok' and c.kind!='gave up']
OV=os.environ.get('SET')=='over'
if OV:D_=ana.load(ana.S+'/time.tsv')[0];A_=ana.cells();C=[A_[i] for i in ana.again(A_,D_)]
K=sorted({c.key for c in C})
def make(k,v,o):
    d=f'{S}/{o}/{k}';os.makedirs(d,exist_ok=True);s=f'{B}/{k}';z=open(s+'/zw.c',encoding='latin1').read();done=[]
    for p in v.split(' ;; '):
        try:z=one.change(z,p);done.append(p)
        except (AssertionError,TypeError,ValueError):pass
    r=lambda x:one.re.sub(r'\bzw(?=_|\.h)','tb',one.re.sub(r'\bZW_','TB_',x));t=time.time()
    open(d+'/tb.c','w',encoding='latin1').write(r(z));open(d+'/tb.h','w',encoding='latin1').write(r(open(s+'/zw.h',encoding='latin1').read()))
    q=subprocess.run(['timeout','90','gcc','-O2','-w','-c',d+'/tb.c','-o',d+'/tb.o'],capture_output=True,text=True);t1=time.time()-t
    if q.returncode:return k,'no build',q.stderr[:120],0,0
    t=time.time();subprocess.run(['gcc','-O2','-w','-c',s+'/zw.c','-o',d+'/zw.o'],check=True);t0=time.time()-t
    src=open(H+'/../carettime_evidence/drv.c').read()
    for j in range(L):
        g=j%3;open(f'{d}/drv{g}.c','w').write(src.replace(', '.join(A),', '.join(A[g:]+A[:g])))
        for x in('ta','tb','zw'):open(f'{d}/{x}{j}.s','w').write('.text\n.p2align 6\n.skip %d, 0x90\n'%(16*(j%4)+64*random.Random(f'{k}{j}{x}').randrange(256)))
        subprocess.run(['gcc','-O2','-w','-I',s,f'{d}/drv{g}.c',f'{d}/ta{j}.s',s+'/ta.o',f'{d}/tb{j}.s',d+'/tb.o',f'{d}/zw{j}.s',s+'/zw.o','-o',f'{d}/x{j}'],check=True,capture_output=True)
    sz=lambda f:sum(map(int,subprocess.run(['size',f],capture_output=True,text=True).stdout.splitlines()[1].split()[:2]))
    return k,'+'.join(done) or 'untouched','',t1/t0,sz(d+'/tb.o')/sz(s+'/zw.o')
for v in sys.argv[1:]:
    o=v.replace(' ;; ','+').replace(':','-')
    with ThreadPool(int(os.environ.get('J','4'))) as p:M={r[0]:r for r in p.map(lambda k:make(k,v,o),K,1)}
    R=collections.defaultdict(lambda:collections.defaultdict(list));bad=0
    for k in K:
        if M[k][1]=='no build':continue
        for j in range(L):
            z=subprocess.run(['timeout','60','taskset','-c','6',f'{S}/{o}/{k}/x{j}','time',str(j),'3','300000'],input=''.join(f'{c.call} {B}/{k}/t/{c.text}\n' for c in C if c.key==k),capture_output=True,text=True)
            for l in z.stdout.splitlines():_,c_,t,a,fl,cy,*_=l.split('\t');bad+=int(fl)&1;R[(k,c_,t) if OV else (k,t)][a].append(float(cy))
    print('==',v,'|',dict(collections.Counter(m[1] for m in M.values())),'| answers moved',bad)
    if OV:
        w=collections.Counter()
        for c in sorted(C,key=lambda c:(c.kind,c.pat,c.enc)):
            i=(c.key,c.call,c.text)
            if i in R:n,x=(st.mean(R[i][a])/st.mean(R[i]['today']) for a in('new','twin'));w['over' if x>ana.limit(c) else 'within']+=1;print('  %-13s %s %s %-20s limit %6.2f  new %6.2f  changed %6.2f %s  %s'%(c.named or c.kind,c.enc,c.call,c.text,ana.limit(c),n,x,'OVER' if x>ana.limit(c) else '    ',c.pat[:44]))
        print('  ',dict(w))
    for e in(() if OV else ('byte','utf8')):
        for t in('spec','source','log'):
            I=[(c.key,c.text) for c in C if c.enc==e and c.text=='ord-%s.65536'%t and (c.key,c.text) in R];f=lambda a,b:[st.mean(R[i][a])/st.mean(R[i][b]) for i in I];n=f('new','today');x=f('twin','today');y=f('twin','new')
            print('  %-4s %-6s %2d patterns, of today: new %.3f, changed %.3f (largest %.2f, %.2f) | changed over new: median %.2f, 5th %.2f, 95th %.2f, largest %.2f'%(e,t,len(I),st.median(n),st.median(x),max(n),max(x),st.median(y),ana.pct(y,.05),ana.pct(y),max(y)))
    q=[m for m in M.values() if m[3]];print('  gcc time over the new one: median %.1f, largest %.1f; size median %.2f, largest %.2f'%(st.median(m[3] for m in q),max(m[3] for m in q),st.median(m[4] for m in q),max(m[4] for m in q)),flush=True)
    for m in M.values():
        if m[1]=='no build':print('  ',m[:3])
