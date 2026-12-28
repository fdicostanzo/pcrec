import sys;sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/caprep');import sweep as W
src=open(W.S+'/rd3.py').read();exec(src[:src.index('def one(r)')])
def var(t,n):
    i=t.find('int rx__step(')
    if i<0:return t
    j=t.index('\n}\n',i);b=t[i:j];P='(ptrdiff_t)'+U+'c[0][1]'
    if n==0:pass
    if n==1:b=b.replace('c[0][1]',P)
    if n==2:b=b.replace('c[0][1] > c[0][0]','c[0][0] < c[0][1]').replace('c[0][1]',P)
    if n==3:b=b.replace('if (r != 1) return r;\n','if (r != 1) return r;\n    end = %s;\n'%P).replace('c[0][1] > ','end > ').replace('(size_t)c[0][1]','(size_t)end').replace('    int r;\n','    int r;\n    ptrdiff_t end;\n',1).replace('if (len >= 0) goto rx_matched;','if (len >= 0) { end = %s; goto rx_matched; }'%P)
    if n==4:b=b.replace('c[0][1] > c[0][0]',U+'c[0][1] > (size_t)c[0][0]').replace('(size_t)c[0][1]',U+'c[0][1]')
    return t[:i]+b+t[j:]
def one(r):
    b,_=W.run(W.R+'/build/pcrec',r['k'],[]);a,_=W.run(W.B1+'/build/pcrec',r['k'],[]);s=W.cc(b);o=[]
    for n in range(5):
        q=W.cc(var(a,n));o.append((q!=s,reload(q),sum(v for k,v in W.joins(q).items() if not k.startswith(('rx_match','rx__match'))),len(q.split('\n'))-len(s.split('\n'))))
    return r['k'],o
X=[r for r in A if r['r1'] and r['w']=='D' and r['eng']=='dfa'][::9]
with ThreadPoolExecutor(6) as P:R=list(P.map(one,X))
for n in range(5):print(n,len(R),'differ',sum(q[1][n][0] for q in R),'reload',sum(q[1][n][1] for q in R),'joins',sum(q[1][n][2] for q in R),'lines',sum(q[1][n][3] for q in R),'longer',sum(q[1][n][3]>0 for q in R))
