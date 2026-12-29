import sys; E=sys.argv.pop(1); sys.path.insert(0,E); import big, random, runpy, os
r=random.Random(99); W='stone river maple order paid late north south delta gamma'.split()
prose=lambda n:' '.join(r.choice(W)+r.choice(['','','.',',']) for _ in range(n//6))[:n]
C=lambda k:'^(.*)'+',(.*)'*(k-1)+'$'
T='/var/tmp/pcrec-pcrec/scratch/crit-tagdesign/borrow.19a46086/'; f=lambda q,n:' '.join(bytes(x for x in open(T+q,'rb').read() if x<128).decode().split())[:n]; R=[]
for q in('APPROACH.md','docs/testing.md','CONTRIBUTING.md'):
  for n in(1280,5120,40000): R.append((q[-10:-3]+'-%d'%n,'',r'^(.+)\W(.+)\W(.+)\W(.+)$',f(q,n)))
big.rows=lambda:[(n,f,p.encode(),'v',(t+'\n').encode()) for n,f,p,t in R]
sys.argv=['instr.py']; runpy.run_path(E+'/instr.py',run_name='x')
