import sys; E=sys.argv.pop(1); sys.path.insert(0,E); import big, random, runpy, os
r=random.Random(99); W='stone river maple order paid late north south delta gamma'.split()
prose=lambda n:' '.join(r.choice(W)+r.choice(['','','.',',']) for _ in range(n//6))[:n]
C=lambda k:'^(.*)'+',(.*)'*(k-1)+'$'
T='/var/tmp/pcrec-pcrec/scratch/crit-tagdesign/borrow.19a46086/'; X=' '.join(bytes(x for x in open(T+'docs/testing.md','rb').read() if x<128).decode().split())[:40000]; R=[('W12','','^(.+)'+r'\W(.+)'*11+'$',X),('az8','','(.*)'+'[a-z](.*)'*7,X),('s3','',r'^(.+)\s+(.+)\s+(.+)$',X)]
big.rows=lambda:[(n,f,p.encode(),'v',(t+'\n').encode()) for n,f,p,t in R]
sys.argv=['instr.py']; runpy.run_path(E+'/instr.py',run_name='x')
