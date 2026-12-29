"""minimized states with groups against without, big.py's patterns and tagcensus's 375.   ratio.py"""
import os,sys,csv
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import tagmodel as M,big
from gen import tdfa,No
def one(n,f,p,u):
    try:a=M.Mach(p,f,u).facts();b=M.Mach(p,f,u,tagged=False).facts()
    except (No,tdfa.Unsupported,tdfa.TooBig,RecursionError):return None
    return a['states'],b['states'],a['raw'],b['raw'],a['regs'],a['maxops']
print('pattern','states with groups','without','raw with','raw without','registers','widest step',sep='\t')
for n,f,p,o,t in big.rows():print(n,*one(n,f,p,False),sep='\t')
L=[]
for r in csv.DictReader(open(H+'/../tagcensus_evidence/count.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE):
    if r['tracked']!='1':continue
    x=one(r['name'],r['flags'],r['pattern_esc'].encode('latin-1').decode('unicode_escape').encode('latin-1'),r['enc']=='utf8')
    if x:L.append(x+(r['pattern_esc'][:60],))
q=sorted((a/b,a,b,p) for a,b,*_,p in L);print('population',len(L),'raw equal',sum(x[2]==x[3] for x in L),'states: same',sum(x[0]==x[1] for x in L),'median ratio %.2f p90 %.2f max %.2f'%(q[len(q)//2][0],q[len(q)*9//10][0],q[-1][0]),q[-3:],'sum with',sum(x[0] for x in L),'without',sum(x[1] for x in L))
r=sorted(x[4] for x in L);print('registers: none',sum(x==0 for x in r),'median',r[len(r)//2],'p90',r[len(r)*9//10],'max',r[-1],'| widest step max',max(x[5] for x in L))
