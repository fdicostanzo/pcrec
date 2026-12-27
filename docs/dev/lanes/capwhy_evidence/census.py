"""capwhy: how many of the splitting corpus patterns have each shape.   census.py   (writes census.tsv beside it; run under scripts/boxlock)
Population: capu4d3_evidence/same.py's (tests/**/*.rxt, one row a pattern, encoding and options), kept where the lever stamps RX_VM_SEARCH "dfa"."""
import collections,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));R=H.split('/docs/')[0];sys.path.insert(0,R+'/tests/captures');sys.dont_write_bytecode=True
import split_check as C
F=C.F;X=R+'/build/pcrec-harness'
class Q(C.T):
    def __init__(s):s.t_cc=60
t=Q();pop={}
for rel,row in F.emit_sweep.corpus_rows(R+'/build/pcrec',F.ROOT,60):
    p=F.emit_sweep.decode_escape(row['pattern']);fl=row['flags']
    if b'\0' not in p:pop[('u' if row['encoding'].startswith('utf') else '')+('i' if 'i' in fl else '')+('p' if 'u' in fl else ''),p]=1
st=lambda x,k:(re.search(r'\n#define RX_%s "([^"]*)"'%k,x) or [0,'-'])[1]
def pre(x):
    m=re.search(r'\nstatic int rx_prefilter\([^;]*?\)\n\{',x);return x[m.end():x.index('\n}\n',m.end())]
def one(k):
    a=t.art(X,k[0],k[1],[C.LEVER])
    if not isinstance(a,C.Art) or '\n#define RX_VM_SEARCH "dfa"' not in a.text:return None
    on=a.text;o=t.art(X,k[0],k[1],[]).text;n=t.art(X,k[0],k[1],['--no-captures']).text;b=pre(on)
    s=subprocess.run(['gcc','-O2','-w','-S','-o','-','-x','c','-'],input=on,capture_output=True,text=True,encoding='latin-1')
    assert not s.returncode,(k,s.stderr[:300])
    f=re.search(r'\nrx_prefilter:\n(.*?)\n\t\.size',s.stdout,re.S) or re.search(r'\nrx_search:\n(.*?)\n\t\.size',s.stdout,re.S)
    pair=bool(re.search(r'\tmov(?:ups|aps|dqu)\t%xmm\d+, (?:0)?\(%r\w+\)',f[1]))
    w=re.search(r'while \((\w+_c)(?: \+ \d+)? < \w+_n && !\((.*?)\)\) \w+_c\+\+;(?= if \()',b)
    return dict(pair=pair,cmp=len(re.findall(r'<=|>=|==|<|>',w[2])) if w else 0,scan_on=st(on,'DFA_SCAN'),scan_off=st(o,'DFA_SCAN'),scan_nc=st(n,'DFA_SCAN'),
      next_on=st(on,'DFA_PREFILTER'),next_off=st(o,'DFA_PREFILTER'),primed=bool(re.search(r'= rx_prime_fwd\(',b)),look=bool(re.search(r'subject\)?\[(?:cand|rx_mf\d+_c) - \d+\] ==',on)),k=k,back=bool(re.search(r'handoff_position -= \d',b)),two=bool(re.search(r'_ha < rx_mf\d+_c',b)))
with ThreadPoolExecutor(8) as P:R=[r for r in P.map(one,pop) if r]
c=lambda f:sum(1 for r in R if f(r))
with open(H+'/census.tsv','w') as w:
    w.write('options\tpattern\tpair\tcompares\tscan on\tscan off\tscan no captures\tnext on\tnext off\tprimed\tskip looks behind\n')
    for r in R:w.write('\t'.join([r['k'][0] or '-',r['k'][1].decode('latin-1').encode('unicode_escape').decode(),*(str(int(r[x]) if isinstance(r[x],bool) else r[x]) for x in('pair','cmp','scan_on','scan_off','scan_nc','next_on','next_off','primed','look'))])+'\n')
print('corpus',len(pop),'split',len(R))
print('group 0 written by one 16-byte store',c(lambda r:r['pair']))
print('byte loop with a compare chain, by compares',sorted(collections.Counter(r['cmp'] for r in R if r['cmp']).items()))
print('start state primed from a lookbehind',c(lambda r:r['primed']),'| and entered from the required-run skip',c(lambda r:r['primed'] and r['next_on']=='handoff'),'| whose skip compares the bytes behind',c(lambda r:r['primed'] and r['next_on']=='handoff' and r['look']))
print('landmark walk without captures, not with the split',c(lambda r:r['scan_nc']=='landmark-walk'!=r['scan_on']),'| landmark walk with the split',c(lambda r:r['scan_on']=='landmark-walk'))
print('scan on / today',collections.Counter((r['scan_on'],r['scan_off']) for r in R).most_common())
print('another scan or skip than today',c(lambda r:(r['scan_on'],r['next_on'])!=(r['scan_off'],r['next_off'])))
print('start backed up from the needed byte',c(lambda r:r['back']),'| two memchr streams',c(lambda r:r['two']))
