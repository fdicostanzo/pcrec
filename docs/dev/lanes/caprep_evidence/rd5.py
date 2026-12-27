import sys;sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/caprep');import sweep as W
src=open(W.S+'/rd3.py').read();exec(src[:src.index('def one(r)')])
def one(r):
    e,x={'L':('pcrec-harness',['--harness=vm-free-search']),'D':('pcrec',[]),'N':('pcrec',['--no-captures'])}[r['w']]
    b,_=W.run(W.R+'/build/'+e,r['k'],x);a,_=W.run(W.B1+'/build/'+e,r['k'],x);c=step(a) if r['eng']=='dfa' or r['w']=='L' else a
    s,q=W.cc(b),W.cc(c);SF=lambda z:sum(v for k,v in W.joins(z).items() if not k.startswith(('rx_match','rx__match')))
    return r['w'],r['eng'],q!=s,reload(s),reload(q),SF(s),SF(q),len(q.split('\n'))-len(s.split('\n')),r['k']
X=[r for r in A if r['r1'] and r['w']in'DL']
with ThreadPoolExecutor(6) as P:R=list(P.map(one,X))
for w in 'DL':
    for e in('dfa','vm'):
        Y=[q for q in R if q[0]==w and q[1]==e]
        if Y:print(w,e,'texts',len(Y),'bodies differ',sum(q[2] for q in Y),'reloads',sum(q[3] for q in Y),sum(q[4] for q in Y),'patterns joined in a search/iterator fn',sum(q[5]>0 for q in Y),sum(q[6]>0 for q in Y),'fewer/equal/more lines',sum(q[7]<0 for q in Y),sum(q[7]==0 and q[2] for q in Y),sum(q[7]>0 for q in Y),[q[8] for q in Y if q[6]>0][:4],[(q[8],q[4]) for q in Y if q[4]>q[3]][:4])
