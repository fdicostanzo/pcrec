"""PAIR through rev 3's verdict classes with KEEP on both sides and table (b) by --analysis on both; the byte-mode movers; named cells"""
import sys,math,collections; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); sys.path.insert(1,'/home/pcrec/projects/pcrec/worktrees/looklocdes4/docs/dev/lanes/looklocdes3_evidence'); sys.path.insert(2,'/var/tmp/pcrec-pcrec/scratch/looklocdes3'); sys.dont_write_bytecode=True
from lab import *; import verdict3 as V, pair as Q
def sh(f,s): d=open(f,'rb').read(); return 100*sum(d.count(bytes([x])) for x in s)/len(d) if s else 100.
strip=lambda c:re.sub(rb'(?m)^.*(FINDINGS|findings).*$',b'',c)
def cell(kind,c,p,f,A='N:G',B='PAIR:G'):
    x,y=comp(A,c,p),comp(B,c,p)
    if strip(x[1])==strip(y[1]): return None
    s0,s1=Q.scanset(x[1]),Q.scanset(y[1]); a,b_=cost(A,c,p,f),cost(B,c,p,f); r=max(b_[0],1e-4)/max(a[0],1e-4)
    return (kind,sh(f,s0),sh(f,s1),len(s0) or 256,len(s1) or 256,s0==s1,r,r,a[1]==b_[1]),p,f.split('/')[-1]
O=[(p,f) for n in('MAIN','PHRASE') for p,f,_ in pickle.load(open('/var/tmp/pcrec-pcrec/scratch/looklocdes3/pair2_%s.pkl'%n,'rb'))]
P=[x for x in (cell('pop','ub',p,f) for p,f in O) if x]
C=pickle.load(open(D+'corpus.pkl','rb')); M=[p for p in C if (lambda x,y:x[0]==0 and x[1]!=y[1])(comp('N:G','byte',p),comp('PAIR:G','byte',p))]
Z=R+'run/z/t/'; BM=[x for x in (cell('pop','byte',p,Z+f) for p in M for f in('a_english','a_csource','a_apache')) if x]
for l,X in(('660 searches',P),('byte movers',BM)):
    k=[(V.klass(*c[0][1:6]),c) for c in X]; g=math.exp(sum(math.log(c[0][6]) for c in X)/len(X))
    print(l,'cells that move',len(X),dict(collections.Counter(a for a,_ in k)),'mean x%.3f'%g,'lose',dict(collections.Counter(a for a,c in k if c[0][6]>1.05)))
    print('  row 4 candidates',[(a,round(c[0][6],3),c[1:]) for a,c in k if c[0][6]>1.05 and a in('same','rarer','old-dense')])
N=[('real','byte',b'a[\x18]b' if 0 else [p for p in M if b(p).startswith(b'a[')][0],Z+'a_csource'),('real','byte',[p for p in M if b'(?<=ax)' in b(p)][0],Z+'a_english')]
for p in ('(ab|cd)e','[st]op','(?i)ab(?-i:c)','(?i:t)he'):
    for f in('a_english','a_csource'): N.append(('real','byte',p,Z+f))
for p in('(ab|cd)e','(?:x|y)op'): N.append(('random','byte',p,'/var/tmp/pcrec-pcrec/scratch/looklocdes2/t/s_byte_randprint'))
for u,p in((b'e~','(ab|cd)e'),(b'c~','(ab|cd)e'),(b'aCcA ','(ab|cd)e')):
    f=D+'tmp/cr_'+u.hex(); open(f,'wb').write(u*(1048576//len(u))); N.append(('crafted','byte',p,f))
for x in N:
    y=cell(*x)
    print(x[2],x[1],x[3].split('/')[-1],None if y is None else (V.klass(*y[0][1:6]),'O %.2f N %.2f x%.2f'%(y[0][1],y[0][2],y[0][6])))
print('movers',M)
AL=[p[0] for p in P]+[p[0] for p in BM]+[y[0] for y in map(lambda x:cell(*x),N) if y]
print('verdict with the named cells:',V.verdict(AL))
