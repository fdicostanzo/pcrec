"""walkfix R-11: main's last DFA of each family of lists, by bisection, where it is over today's limit (states x (byte classes + 24)), and ours.   edge.py PCREC SEED"""
import sys,re,subprocess,json
W=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path[:0]=[W]; import most
M='/var/tmp/pcrec-pcrec/scratch/walkfix/bin/main/pcrec'; N=sys.argv[1]
import random
SEED=int(sys.argv[2])
def words(f):
    r=random.Random(SEED); a,b=most.FAM[f]; w={}
    while len(w)<600: w.setdefault(r.choice(a)+''.join(r.choice(b) for _ in range(r.randint(1,3) if f=='Chinese' else r.randint(3,8))))
    return list(w)
most.words=words
def cells(o,p):
    r=subprocess.run([N,'-p','rx','--features','all',*o,'--engine=dfa','-o','-','--pattern',p],capture_output=True,text=True)
    m=re.search(r'has (\d+) cells',r.stderr); return int(m[1]) if m else None
for enc in ('byte','utf8'):
    for form in ('^.*(?:%s)','^[^,]*(?:%s)$','\\G.*?(?:%s)'):
        for f in most.FAM:
            o=['-e',enc]; n=int(most.most((M,o,f,form)).strip('+')); c=cells(o,form%'|'.join(most.words(f)[:n]))
            asked=globals().get('asked',0)+1
            if c: print(enc,form,f,n,c,'now',most.most((N,o,f,form)),flush=True)
print('EDGE DONE: %d of main\'s last DFAs asked'%asked)
