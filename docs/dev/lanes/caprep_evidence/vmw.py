import pickle,collections,re,sys
sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/caprep');import sweep as W
from concurrent.futures import ThreadPoolExecutor
A=[r for r in pickle.load(open(W.S+'/o/full.pkl','rb')) if r['w']=='D' and r['eng']=='vm']
U='*(unsigned __PTRDIFF_TYPE__ *)&'
SF=('rx_prefilter','rx__search','rx_search','rx_search_in','rx__next','rx_next_n','rx_next','rx__find','rx_search_run','rx_search_deep')
def one(r):
    b,_=W.run(W.R+'/build/pcrec',r['k'],[]);c,n=re.subn(r'(?<![&\w])(capture_spans\[\w+\]\[1\]) = ',U+r'\1 = ',b)
    s,x=W.cc(b),W.cc(c);f=lambda q:sum(v for k,v in W.joins(q).items() if k.split('.')[0] in SF);l=lambda q:len(re.findall(r'\tmov[du]q?[au]?\t?\S*\(%\w+\), %xmm\d+\n(?:[^\n]*\n){0,2}\tmovups\t%xmm',q))
    return r['k'],n,f(s),f(x),x!=s,sorted(set(W.joins(s))|set())
with ThreadPoolExecutor(6) as P:R=list(P.map(one,A))
print('vm default',len(R),'with a join in a search or iterator function',sum(q[2]>0 for q in R),'after the same text in the VM writer',sum(q[3]>0 for q in R),'joins',sum(q[2] for q in R),sum(q[3] for q in R),'bodies differ',sum(q[4] for q in R))
print(collections.Counter(n for q in R for n in q[5]).most_common(12));print([q[0] for q in R if q[3]][:6])
