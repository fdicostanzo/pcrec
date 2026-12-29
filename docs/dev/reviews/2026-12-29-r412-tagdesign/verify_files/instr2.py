import sys; E=sys.argv.pop(1); sys.path.insert(0,E); import big, random, runpy, os
r=random.Random(99); W='stone river maple order paid late north south delta gamma'.split()
prose=lambda n:' '.join(r.choice(W)+r.choice(['','','.',',']) for _ in range(n//6))[:n]
C=lambda k:'^(.*)'+',(.*)'*(k-1)+'$'
R=[('commas-12','m',C(12),','*4000),('commas-12-csv40','m',C(12),','.join(r.choice(W) for _ in range(40))),('commas-32','m',C(32),','*4000)]
for n in (320,1280,5120): R.append(('W4-%d'%n,'m',r'^(.+)\W(.+)\W(.+)\W(.+)$',prose(n)))
big.rows=lambda:[(n,f,p.encode(),'v',(t+'\n').encode()) for n,f,p,t in R]
sys.argv=['instr.py']; runpy.run_path(E+'/instr.py',run_name='x')
