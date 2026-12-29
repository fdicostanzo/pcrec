"""growth.py BEFORE AFTER WORKDIR: gcc -O2's user instructions (millions) and the C bytes of the walk, at n, 2n, 4n, for each kind of run."""
import subprocess,sys,re,os
from concurrent.futures import ThreadPoolExecutor
B,A,S=sys.argv[1:4]; T='bcdefghij'
def opt(n):
    r=''
    for i in reversed(range(n)): r='(?:%s%s)?'%(T[i%9],r)
    return r
K=[('literal between two loops','folds',32,lambda n:'(a*)'+T*n+'(k*)',''),
('n any bytes','folds',64,lambda n:'(?s)^(a*)b.{%d}(k*)'%n,''),
('two-byte characters','folds',64,lambda n:'(a*)b(?:éü){%d}(k*)'%n,'u'),
('literal in a loop, a group at its start','folds',32,lambda n:'(?:(a)'+T*n+'|k)*x',''),
('a group in the middle, set on one branch','folds',32,lambda n:'(?:(a)|x)'+T*n+'(?:(b)|y)(k*)',''),
('literal entered half way','folds',32,lambda n:'(?:a'+T*n+'|X'+T*(n//2)+')(k*)',''),
('a literal of n groups between loops','folds',8,lambda n:'(k*)'+''.join('(%s)'%T[i%9] for i in range(n*4))+'(k*)',''),
('n loops with a literal of 9 between','stops at each loop',8,lambda n:('(a*)'+T)*n,''),
('a class of the same bytes as the loop','stops at the loop',16,lambda n:r'(\w+)\w{%d}(k*)'%n,''),
('the match may end after each byte','left: readings differ',32,lambda n:'(k*)'+opt(n)+'$',''),
('every second byte has a choice','left: joins',16,lambda n:'(a*)'+'b(?:c|dd)'*n+'(k*)',''),
('(a|b)*a(?:a|b){n}, r418 F3','left: choices',7,lambda n:'(a|b)*a(?:a|b){%d}'%n,'plus')]
def one(j):
    i,p,u,b,w=j; o='%s/g%d%s'%(S,i,w)
    r=subprocess.run([b,'--features','all','--engine=dfa','-p','rx','-o',o+'.c',*(['-e','utf8'] if u=='u' else []),'--pattern',p],capture_output=True,text=True)
    if r.returncode: return r.stderr[7:70]
    c=open(o+'.c').read(); m=re.search(r'(?s)__groups\(const.*?\n}\n',c); k=len(re.findall(r'\ns\d+:',m[0]))
    r=subprocess.run(['perf','stat','-x',',','-e','instructions:u','timeout','300','gcc','-O2','-w','-c',o+'.c','-o',o+'.o'],capture_output=True,text=True)
    return '%d M, %d st, %.1f KB'%(int(r.stderr.strip().split('\n')[-1].split(',')[0])//10**6,k,len(m[0])/1000)
J=[(x,f(n+(m//2 if u=='plus' else 0) if u=='plus' else n*m),u,b,w) for x,(k,_,n,f,u) in enumerate(K) for m in (1,2,4) for b,w in ((B,'b'),(A,'a')) for b,w in ((b,w+str(m)),)]
with ThreadPoolExecutor(6) as ex: R=list(ex.map(one,J))
for x,(k,d,n,f,u) in enumerate(K):
    r=R[6*x:6*x+6]; print(k,d,'n=%d'%n,'before: '+' | '.join(r[0::2]),'after: '+' | '.join(r[1::2]),sep='\t')
