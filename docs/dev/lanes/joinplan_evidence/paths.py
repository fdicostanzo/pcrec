#!/usr/bin/env python3
"""joinplan: every whole path of the start table, per distinct corpus and bench pattern.
A path is what the probe compiler (probe.diff, trace build) chooses with some rows of cand_rows[] struck (JP_BAN). From each path
every row it uses that is a CHOICE (not a fact, not the last resort) is struck in turn; the set of struck rows is the key.
  BASE=<probe pcrec> TESTS=tests BENCH=.../pcrec-bench/bench J=2 CAP=300 python3 -B paths.py OUT.jsonl [EVERY-NTH]"""
import hashlib,json,os,re,resource,subprocess,sys
from multiprocessing import Pool
D=os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('TRIAL',os.environ['BASE'])
sys.path.insert(0,os.path.join(D,'../capdesign_evidence'))
B=os.environ['BASE'];CAP=int(os.environ.get('CAP','300'))
# a row that states a fact, or is its slot's last resort, or that a ruling fixes (contract), is not a choice
FACT={'char-step','empty','composite','window-none','presence-none','untestable','emitted','width-none','scan-from-startpos','next-none',
 'exact','clamped','retry-anchored','fixed','bot','attempt-gstart','vm-anchored','vm-gstart','all','reverse-pass','search-from','nomatch','report',
 'ceiling','min-width'}
# the plain row is only true once the bounded one above it said no: they are struck together
PAIR={'run-pinned-bounded':['run-pinned'],'offset-set-bounded':['offset-set'],'first-memchr-bounded':[],'memchr-bounded':['memchr'],
 'byte-class-bounded':['byte-class'],'handoff-reentry':['handoff'],'first-class-bounded':[]}
def base(k):
    pat,fl,enc,bo=k
    a=[B,'--features','all,bool-ops' if bo else 'all','-p','rx']
    if 'i' in fl:a.append('-i')
    if 'u' in fl:a.append('--ucp')
    if enc in('utf8','utf-8'):a+=['-e','utf8']
    return a
def code(t):
    t=re.sub(r'/\*.*?\*/','',t,flags=re.S);t=re.sub(r'//.*','',t)
    return re.sub(r'^\s*#define RX_.*$','',t,flags=re.M)
# a jump row is struck by its own public flag, so the compiler's other readings of the world without it agree
def run(k,ban,opts=(),time=False,text=False):
    env=dict(os.environ);env['JP_BAN']=','.join(sorted(ban))
    if any(b.startswith('handoff') for b in ban):opts=tuple(opts)+('-fno-req-handoff',)
    if time:env['JP_TIME']='1'
    try:r=subprocess.run(base(k)+list(opts)+['-o','-','--pattern',k[0]],capture_output=True,timeout=60,env=env)
    except subprocess.TimeoutExpired:return {'rc':'timeout'}
    e=r.stderr.decode('latin-1').split('\n');o={'rc':r.returncode}
    if time:
        o['b']=[l.split('\t')[1:] for l in e if l.startswith('JPBUILD')]
        o['nb']=sum(l.startswith('JPBEGIN') for l in e)
        o['fb']=[l.split('\t')[2:] for l in e if l.startswith('CANDTRACE\tfallback')]
    if r.returncode:
        o['err']=next((l for l in e if l and (l.startswith('CANDORACLE') or not l.startswith(('CAND','JP','MF')))),'')[:160];return o
    # only the last attempt's records count
    cut=max([i for i,l in enumerate(e) if l.startswith('CANDTRACE\tfallback')]+[-1]);e=e[cut+1:]
    p=set();a=set()
    for l in e:
        f=l.split('\t')
        if f[0]=='CANDROW':p.add((f[1],f[3]))
        elif f[0]=='CANDPATH':a|={c.split('@')[0] for c in f[4].split(',')};o['m']=f[1]+'/'+f[2]+'/'+f[3]
    o['p']=sorted(x for x in p if x[0] in a)
    t=r.stdout.decode('latin-1');o['h']=hashlib.sha1(code(t).encode('latin-1')).hexdigest()[:12]
    if text:o['t']=t
    return o
def walk(k,time=True):
    first=run(k,(),time=time)
    if first['rc']!=0:return first,[]
    seen={frozenset()};todo=[(frozenset(),first)];out=[]
    while todo:
        ban,o=todo.pop(0);out.append((sorted(ban),o))
        if o['rc']!=0:continue
        for sl,row in o['p']:
            if row in FACT or (row=='verify-at' and o['m'].split('/')[0]!='dfa'):continue
            b=ban|{row}|set(PAIR.get(row,()))
            if b in seen:continue
            seen.add(b)
            if len(seen)>CAP:first['capped']=1;return first,out+[(sorted(x[0]),x[1]) for x in todo]
            todo.append((b,run(k,b)))
    return first,out
def one(it):
    i,(k,(src,name))=it
    f,o=walk(k)
    return json.dumps({'i':i,'src':src,'name':name,'fl':k[1],'enc':k[2] or 'byte','bo':bool(k[3]),'p':k[0].decode('latin-1'),
      'first':{x:f[x] for x in f if x!='p'},'paths':[[b,{x:q[x] for x in q if x in('rc','p','h','m','err')}] for b,q in o]})
if __name__=='__main__':
    import recount as RC
    pop=list(enumerate(RC.population().items()));n=int(sys.argv[2]) if len(sys.argv)>2 else 1
    with Pool(int(os.environ.get('J','2'))) as p,open(sys.argv[1],'w') as f:
        for l in p.imap(one,pop[::n],chunksize=4):f.write(l+'\n');f.flush()
    print('DONE population',len(pop),'taken',len(pop[::n]))
