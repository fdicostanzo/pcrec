"""python3 fresh.py list|build: patterns NOT used to find the form (docs/dev/lanes/loopwhy_rule.md), built with today's pcrec, --no-captures."""
import sys,os,re,glob,hashlib,subprocess,itertools
from multiprocessing import Pool
D=os.path.dirname(os.path.abspath(__file__));W='/home/pcrec/projects/pcrec/worktrees/loopwhy';P=W+'/build/pcrec'
R='/var/tmp/pcrec-pcrec/scratch/u2time/run-e280d2219';OUT=D+'/fresh';mode=sys.argv[1]
sys.path.insert(0,D);sys.path.insert(0,D+'/tm');import arms,u2time_lib as L
os.makedirs(OUT+'/o',exist_ok=True)
CL=['[=]','[^a-z ]','[\\x20-\\x2f]','[k-t]','[5-9]','[G-Z]','[!?]','[,|]','[$_]','[a-z_]','[0-9.]','[A-Z0-9]','[=<>]','[gjpq]','[A-Z$0-9]','[\'"`]','[-+0-9]','[a-fA-F0-9]','[jkxzq]','[\\t ]','[&|^]','[\\x80-\\x8f\\xc2]','[/\\\\]','[A-Mm-z]']
SH=['%s[a-z]{3}','%s%s','\\b%s[0-9]','%s(?![a-z])','(?<![0-9])%s','%s.%s','%s[^a-z]{2}','%s{5}','(%s)$','%s\\b','%s{18}','(?m)%s$']
def one(a):
    k,(src,p)=a;o=f'{OUT}/o/f{k:05d}.c'
    try:rc=L.compile_c(P,'--no-captures',p,o)[0]
    except Exception:return None
    if rc:return None
    s=open(o,encoding='latin-1').read();m=arms.SITE.search(s)
    if not m:return None
    return k,src,p,re.sub(r'rx_mf\d+_','',m[0]),len(re.findall('<=|>=|==',m['e']))
def known():
    s=set()
    for f in(D+'/tm/u2time_pop.tsv',W+'/docs/dev/lanes/findwhy_evidence/pop.tsv',W+'/docs/dev/lanes/loopmend_evidence/sel.tsv',R+'/bundle/rows.tsv'):
        for l in open(f,encoding='latin-1'):
            for x in l.rstrip('\n').split('\t'):
                s.add(x)
                try:s.add(L.unesc(x).decode('latin-1'))
                except Exception:pass
    return s
if __name__=='__main__' and mode=='list':
    K=known();c=[];seen=set()
    for f in sorted(glob.glob(W+'/tests/**/*.rxt',recursive=True)):
        for l in open(f,encoding='latin-1'):
            if l.startswith('pattern ') and l[8:-1] not in seen and l[8:-1] not in K:seen.add(l[8:-1]);c.append(('corpus',l[8:-1].encode('latin-1')))
    for a,b in itertools.product(CL,SH):
        p=b.replace('%s',a)
        if p not in seen and p not in K:seen.add(p);c.append(('made',p.encode('latin-1')))
    print('candidates',len(c))
    old=set()
    for f in glob.glob(R+'/bundle/o/*.c'):
        for m in arms.SITE.finditer(open(f,encoding='latin-1').read()):old.add(re.sub(r'rx_mf\d+_','',m[0]))
    with Pool(3) as q:r=[x for x in q.imap(one,list(enumerate(c)),chunksize=16) if x]
    n0=len(r);S=set();o=[]
    for k,src,p,site,cm in r:
        if site in old or site in S:continue
        S.add(site);o.append((k,src,cm,p))
    print('with the loop',n0,'new loop text',len(o))
    o.sort(key=lambda x:hashlib.sha256(x[3]).hexdigest())
    pick=[x for x in o if x[1]=='corpus'][:60]+[x for x in o if x[1]=='made'][:140]
    with open(D+'/fresh.tsv','w',encoding='latin-1') as f:
        for k,src,cm,p in pick:f.write(f'f{k:05d}\t{src}\t{cm}\t{L.esc(p)}\n')
    import collections;print('picked',len(pick),collections.Counter((x[1],x[2]) for x in pick))
if __name__=='__main__' and mode=='texts':
    # natural texts other than the ones the form was found on, and the made texts by the timing bundle's own maker
    T=OUT+'/b0';os.makedirs(T+'/t',exist_ok=True);os.makedirs(T+'/tmp',exist_ok=True);os.makedirs(T+'/b',exist_ok=True)
    if not os.path.exists(T+'/o'):os.symlink(OUT+'/o',T+'/o')
    N=262144;rd=lambda *g:b''.join(open(f,'rb').read() for x in g for f in sorted(glob.glob(W+'/'+x)))
    src={'prose':rd('docs/spec/limits.md','docs/spec/rxt_format.md','docs/spec/measures.md','APPROACH.md','docs/testing.md'),'source':rd('src/ir/*.c','src/parse/*.c'),
         'log':rd('third_party/elastic-examples-apache-logs-*/apache_logs.txt')[600000:],'records':rd('third_party/ucd-16.0.0/UnicodeData.txt')[1100000:]}
    for n,b in src.items():assert len(b)>=N,(n,len(b));open(f'{T}/t/{n}','wb').write(b[:N])
    open(T+'/t/short','wb').write(b''.join(src[n][k*7000+300:k*7000+360] for k in range(36) for n in('prose','log','records','source'))[:8192])
    os.environ['TRACE']=R+'/trace/pcrec';os.environ['PCREC']=P;sys.argv=['x','x',T];import u2time_bundle as BU
    BU.ROOT=W;I=[l.rstrip('\n').split('\t') for l in open(D+'/fresh.tsv',encoding='latin-1')];n=0
    with open(D+'/fresh_texts.tsv','w') as f:
        for i,s_,cm,pe in I:
            pat=L.unesc(pe);k=BU.made(dict(id=i,args='--no-captures'),pat,open(f'{OUT}/o/{i}.c',encoding='latin-1').read());n+=len(k)
            f.write(i+'\t'+' '.join(['t/'+x for x in('prose','log','source','records','short')]+k)+'\n')
    print('texts for',len(I),'made',n)
