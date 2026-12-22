"""cen.py B cfg,cfg [ENV=1 ...]: movers of build B against M (C text), by choice row, engine, re-entry; writes cen_<tag>_<cfg>.tsv"""
import sys,re,collections,os; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes2')
from corp import *; from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1]; cf=sys.argv[2]; envs=dict(a.split('=') for a in sys.argv[3:] if '=' in a); tag=os.path.basename(os.path.dirname(os.path.dirname(B)))+''.join(sorted(envs))
A=S+'N/build/pcrec'; pats=[p for p in corpus() if (b'(?' if isinstance(p,bytes) else '(?') in p]
E=dict(os.environ,PROTO_ROW='1',**envs)
def st(t):
    g=lambda k:(re.findall(r'#define RX_'+k+r' +(.*)',t) or [''])[0].strip('"')
    return dict(run=g('REQ_RUN'),byte=g('REQ_BYTE'),ho=g('REQ_HANDOFF'),eng=g('ENGINE'),pf=g('DFA_PREFILTER'),scan=g('DFA_SCAN'),why=g('REQ_WHY'),mem=re.findall(r'memchr\([^;]*?, *(\d+),',t))
def one(a):
    p,x=a; c=comp(A,x,p,['-o','-']); d=comp(B,x,p,['-o','-'],E)
    if c[0] or d[0]: return p,None,None,(c[0]==0)!=(d[0]==0),''
    row=re.findall(rb'PROTO row (\S+)',d[2]); row=row[-1].decode() if row else 'not-asked'
    if c[1]==d[1]: return p,st(c[1].decode('latin1')),None,False,row
    return p,st(c[1].decode('latin1')),st(d[1].decode('latin1')),False,row
for n in cf.split(','):
    with ThreadPoolExecutor(1) as ex: rs=list(ex.map(one,[(p,CFG[n]) for p in pats]))
    ok=[r for r in rs if r[1]]; mv=[r for r in ok if r[2]]
    print('==',tag,n,'compiled',len(ok),'verdict moves',sum(r[3] for r in rs),'movers',len(mv))
    print('  row of every compile',dict(collections.Counter(r[4] for r in ok)))
    def kind(r):
        return ('dfa' if r[2]['eng']=='dfa' else 'vm+pf' if r[2]['pf'] else 'vm')
    print('  movers by (engine,row)',dict(collections.Counter((kind(r),r[4]) for r in mv)))
    ho=lambda s:s['pf']=='handoff'
    d=[r for r in mv if kind(r)=='dfa']
    print('  dfa: re-enter before',sum(ho(r[1]) for r in d),'after',sum(ho(r[2]) for r in d),'lost',[r[0] for r in d if ho(r[1]) and not ho(r[2])][:6],'scan moved',sum(r[1]['scan']!=r[2]['scan'] for r in d))
    print('  first memchr byte moves',sum(r[1]['mem'][:1]!=r[2]['mem'][:1] for r in mv),'engine moves',sum(r[1]['eng']!=r[2]['eng'] for r in mv))
    with open(S+'cen_%s_%s.tsv'%(tag,n),'w') as f:
        for r in mv: print(r[0],r[4],kind(r),*(['%s@%s'%(s['run'],s['ho'])+' b='+s['byte']+' pf='+s['pf']+' m='+','.join(s['mem']) for s in r[1:3]]),sep='\t',file=f)
    sys.stdout.flush()
