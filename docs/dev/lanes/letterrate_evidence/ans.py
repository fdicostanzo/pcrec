import json,os,subprocess,re,concurrent.futures as cf,collections,sys
S='/var/tmp/pcrec-pcrec/scratch/letterrate';B=S+'/borrow.5004a9d2/build/pcrec'
R=[json.loads(l) for l in open(S+'/census.jsonl')]
M=[r for r in R if r.get('pass') and r['pass'].get('scan')=='landmark-walk']
import glob
sys.path.insert(0,'/home/pcrec/projects/pcrec/worktrees/letterrate/scripts')
import emit_sweep as es
SUBJ=collections.defaultdict(set)
for f in glob.glob('/home/pcrec/projects/pcrec/worktrees/letterrate/tests/**/*.rxt',recursive=True):
    cur=None
    for l in open(f,'rb').read().decode('latin1').split('\n'):
        if l.startswith('pattern '):cur=l[8:];continue
        m=re.search(r'"((?:[^"\\]|\\.)*)"',l)
        if cur is not None and m:
            try:SUBJ[cur].add(es.decode_escape(m[1]))
            except Exception:pass
def key(p):return p.decode('latin1') if isinstance(p,bytes) else p
print('movers to judge',len(M),file=sys.stderr)
def toks(p,utf,cur_pat):
    t=p.decode('utf-8','replace') if utf else p.decode('latin1')
    ch=set(t)|set(' abc019-.x')
    out=[c for c in ch]
    out+=[c.swapcase() for c in ch]
    runs=re.findall(r'[A-Za-z0-9 _:@\-,/=]{2,}',t);out+=runs*4;out+=[r*2 for r in runs]
    enc='utf-8' if utf else 'latin1'
    res=[]
    res+=[s for s in SUBJ.get(cur_pat,()) if 0<len(s)<80]*3
    for x in out:
        try:b=x.encode(enc)
        except Exception:continue
        if 0<len(b)<80:res.append(b)
    return res[:500]
def run(a):
    n,r=a;d='%s/ans/%d'%(S,n);os.makedirs(d,exist_ok=True)
    p=r['pat'].encode('latin1');utf=r['enc']=='utf8';ic='i' in r['flags'];nc=r['mode']=='nc'
    for name,pas in (('base',0),('walk',1)):
        env=dict(os.environ);
        if pas:env['LR_PASS']='1'
        x=subprocess.run([B,'-p',name,'-e',r['enc'],'--features','all','-o',d+'/%s.c'%name]+(['-i'] if ic else [])+(['--no-captures'] if nc else [])+['--pattern',p],capture_output=True,env=env)
        if x.returncode:return (n,r,'CC-pcrec '+x.stderr.decode('latin1')[-100:])
    x=subprocess.run(['gcc','-O1','-w','-I',d,'-o',d+'/t',S+'/ans.c',d+'/base.c',d+'/walk.c','-lpcre2-8'],capture_output=True)
    if x.returncode:return (n,r,'CC '+x.stderr.decode('latin1')[-200:])
    open(d+'/pat','wb').write(p);open(d+'/tok','wb').write(b''.join(bytes([len(t)])+t for t in toks(p,utf,r['pat'])))
    try:x=subprocess.run(['/usr/bin/timeout','60',d+'/t',d+'/pat',d+'/tok',str(int(utf)),str(int(ic)),str(int(nc)),'3000'],capture_output=True,timeout=70)
    except subprocess.TimeoutExpired:return (n,r,'TIMEOUT')
    return (n,r,x.stdout.decode('latin1').strip() or 'rc=%d'%x.returncode)
out=open(S+'/ans.jsonl','w')
with cf.ThreadPoolExecutor(6) as ex:
    for n,r,res in ex.map(run,enumerate(M)): out.write(json.dumps([n,r['pat'],r['flags'],r['enc'],r['mode'],r['base']['why'],res])+'\n');out.flush()
out.close()
L=[json.loads(l) for l in open(S+'/ans.jsonl')]
print(collections.Counter(l[6].split()[0] for l in L))
ok=[l[6] for l in L if l[6].startswith('OK')]
print('with a match',sum(1 for s in ok if int(re.search(r'matches=(\d+)',s)[1])>0),'no pcre2',sum(1 for s in ok if 'pcre2=0' in s),'asks',sum(int(re.search(r'asks=(\d+)',s)[1]) for s in ok),'skipped',sum(int(re.search(r'skipped=(\d+)',s)[1]) for s in ok))
for l in [l for l in L if not l[6].startswith('OK')][:25]: print(l)
