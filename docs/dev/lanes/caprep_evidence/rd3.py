import pickle,collections,re,sys
sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/caprep');import sweep as W
from concurrent.futures import ThreadPoolExecutor
A=pickle.load(open(W.S+'/o/full.pkl','rb'));T=lambda d:sum(d.values())
U='*(unsigned __PTRDIFF_TYPE__ *)&'
def reload(s):
    L=s.split('\n');n=0
    for i,l in enumerate(L):
        m=re.match(r'\tmovq\t%\w+, (\S*\(%\w+\))$',l)
        if m and '%rsp' not in m[1] and any(re.match(r'\tmovq\t'+re.escape(m[1])+', %',q) for q in L[i+1:i+4]):n+=1
    return n
def step(t):
    i=t.find('int rx__step(');
    if i<0:return t
    j=t.index('\n}\n',i);b=t[i:j];return t[:i]+b.replace('c[0][1]','(ptrdiff_t)'+U+'c[0][1]')+t[j:]
def one(r):
    e,x=('pcrec-harness',['--harness=vm-free-search']) if r['w']=='L' else ('pcrec',[])
    b,_=W.run(W.R+'/build/'+e,r['k'],x);a,_=W.run(W.B1+'/build/'+e,r['k'],x);c=step(a)
    s=[W.cc(t) for t in (b,a,c)];return r,[reload(q) for q in s],[T(W.joins(q)) for q in s],s[2]!=s[0],len(s[1].split('\n'))-len(s[0].split('\n')),len(s[2].split('\n'))-len(s[0].split('\n'))
X=[r for r in A if r['w']in'DL' and r['c1']]
with ThreadPoolExecutor(6) as P:R=list(P.map(one,X))
for w in 'DL':
    Y=[q for q in R if q[0]['w']==w];print(w,len(Y),'reload total base/all/all+step',[sum(q[1][i] for q in Y) for i in range(3)],'patterns with more reloads than base: all',sum(q[1][1]>q[1][0] for q in Y),'all+step',sum(q[1][2]>q[1][0] for q in Y),'joins',[sum(q[2][i] for q in Y) for i in range(3)],'bodies differ all+step',sum(q[3] for q in Y),'line delta sums',sum(q[4] for q in Y),sum(q[5] for q in Y))
    print([ (q[0]['k'],q[1]) for q in Y if q[1][1]>q[1][0]][:8]);print([ (q[0]['k'],q[1]) for q in Y if q[1][2]>q[1][0]][:8])
