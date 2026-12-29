"""what groups add: states of the finish against the same machine without groups, before and after merging; what pcrec's own interning rule makes,
and what it would make if two views were one state only when their marks agree too (r412 F3 as ruled).   ratio.py: big.py's 28, tagcensus's 375, 3,000 anchored random"""
import os,sys,signal
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import tagmodel as M,pops
from gen import tdfa,No
class Slow(Exception):pass
def slow(*a):raise Slow()
def one(x):
    n,f,p,u,_=x;signal.signal(signal.SIGALRM,slow);signal.alarm(100)
    try:a=M.Mach(p,f,u,retry=False);b=M.Mach(p,f,u,tagged=False,retry=False);r=M.Mach(p,f,u)
    except (No,tdfa.Unsupported,tdfa.TooBig,RecursionError,Slow):signal.alarm(0);return n,p,None
    try:i=M.interned(a.nfa,False),M.interned(a.nfa,True)
    except(tdfa.TooBig,Slow):i=(0,0)
    signal.alarm(0)
    a,b,r=a.facts(),b.facts(),r.facts();return n,p,(a['states'],b['states'],a['raw'],b['raw'],r['states'],r['raw'],a['regs'],a['maxops'])+i
if __name__=='__main__':
    with Pool(int(os.environ.get('J','8'))) as P:
        print('pattern','states with groups','without','raw with','raw without','with the retry\'s start','raw','registers','widest step','pcrec\'s rule','the same, views split by marks',sep='\t')
        for n,p,x in P.imap(one,pops.get('big')):print(n,*x,sep='\t',flush=True)
        for k,a in(('pop',(0,0)),('anchored',(77,3000))):
            A=list(P.imap(one,pops.get(k,*a),4));L=[(x,p) for n,p,x in A if x];print('left out (outside the parser, too big, over 100 s)',k,len(A)-len(L));q=sorted((x[0]/max(1,x[1]),x[0],x[1],p.decode('utf8','replace')[:60]) for x,p in L);r=sorted(x[6] for x,p in L);v=sorted(((x[9]/x[8],x[8],x[9],p.decode('utf8','replace')[:60]) for x,p in L if x[8]))
            print(k,len(L),'| raw equal with and without',sum(x[2]==x[3] for x,p in L),'| merged: same',sum(x[0]==x[1] for x,p in L),'median %.2f p90 %.2f'%(q[len(q)//2][0],q[len(q)*9//10][0]),'worst',q[-3:],'sum',sum(x[0] for x,p in L),'against',sum(x[1] for x,p in L))
            print('  retry start: patterns with more raw states',sum(x[5]>x[3] for x,p in L),'sum',sum(x[5] for x,p in L),'against',sum(x[3] for x,p in L),'| registers: none',sum(y==0 for y in r),'median',r[len(r)//2],'p90',r[len(r)*9//10],'max',r[-1],'| widest step',max(x[7] for x,p in L))
            print('  pcrec\'s rule with the views split by marks: patterns with more states',sum(y[0]>1 for y in v),'of',len(v),'sum',sum(y[2] for y in v),'against',sum(y[1] for y in v),'worst',v[-3:])
