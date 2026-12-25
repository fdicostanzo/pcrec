#!/usr/bin/env python3
"""joinplan2, phase 3: is a legal pattern refused today for a limit, by default, although another choice the compiler could make itself compiles it?
  BASE=<pcrec> TESTS=.. BENCH=.. J=2 python3 -B holes.py      population: the corpus and pcrec-bench, and made-up large patterns (big())"""
import os,sys,re,subprocess,itertools,resource,collections as C
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import paths as P
ALT=[('--engine=vm',),('--unroll=1',),('--engine=vm','--unroll=1'),('-fno-prefilter',),('--engine=vm','--unroll=1','-fno-prefilter'),('-fno-long-lookaround-dfa',),('--tune=min-size',),('--tune=max-speed',),('--engine=dfa',)]
def lim():resource.setrlimit(resource.RLIMIT_AS,(6<<30,6<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def sh(k,o=()):
    try:r=subprocess.run(P.base(k)+list(o)+['-o','-','--pattern',k[0]],capture_output=True,timeout=90,preexec_fn=lim)
    except subprocess.TimeoutExpired:return 'timeout',''
    m=[l for l in r.stderr.decode('latin-1').split('\n') if 'error' in l or 'too large' in l or 'exceed' in l]
    return r.returncode,(m or r.stderr.decode('latin-1').split('\n'))[0]
def big():
    A=['a','(a)','(?:a|b)','(a|bc)','[ab]c?','(?>a|ab)','a(?=(b))b','\\w+,','(\\w+),','(?<=(a))b']
    for a,(x,y) in itertools.product(A,((7,1),(7,5),(7,7),(50,2),(200,2),(1000,1),(4000,1),(41,3),(41,4))):yield nest(a,x,y),''
    for n in(10,20,31,60):
        yield '(?<=[^a]{%d})a|(?<=[^b]{%d})b|(?<=[^c]{%d})c|d'%(n,n,n),'';yield '(?:[ab]*a[ab]{%d}|(x))c?d?e?f?'%n,'';yield '[ab]*a[ab]{%d}c?d?e?f?'%n,'';yield '([ab]*)a[ab]{%d}c?d?e?f?'%n,''
        yield '(?:\\p{L}{1,%d} ){3}'%n,'utf8';yield '(\\p{L}{1,%d} ){3}'%n,'utf8';yield '\\b\\w{%d}\\b.{0,%d}x'%(n,n),'utf8';yield '(?=(\\p{Lu}{%d}))\\w+'%n,'utf8'
    for n in(300,3000,8000):
        w='|'.join('w%dx%d'%(i,i*7919%1009) for i in range(n));yield '(?:%s)'%w,'';yield '(%s)+z'%w,'';yield '(?=(%s))w'%w,''
    for n in(100,1000,8000):yield '(a(b)?c){%d}\\1'%n,'';yield '(?<x>a|b(?&x)c)'+'(?&x)'*n,'';yield '(?:(a)|b){%d}(?=(c))'%n,'';yield '^(?:(a)|b){%d}$'%n,''
def nest(a,x,y):
    for _ in range(y):a='(?:%s){%d}'%(a,x)
    return a
def one(it):   # one argument of a command holds 128 KB: a longer pattern is not asked
    src,k=it
    if len(k[0])>120000:return src,None
    rc,m=sh(k)
    if rc==0:return src,None
    if rc!='timeout' and not re.search(r'too large|exceed|limit|budget|raise|internal|memory',m):return src,('syntax',)
    return src,(k[0].decode('latin-1'),k[2],m[:170],[' '.join(o) for o in ALT if sh(k,o)[0]==0])
if __name__=='__main__':
    import recount as RC
    X=[('corpus',k) for k in RC.population()]+[('made up',(p.encode(),'',e,False)) for p,e in dict.fromkeys(big())]
    with Pool(int(os.environ.get('J','2'))) as p:R=p.map(one,X,chunksize=4)
    for s in('corpus','made up'):
        q=[r for t,r in R if t==s];ref=[r for r in q if r and len(r)>1]
        h=[r for r in ref if r[3]]
        print(s,'patterns',len(q),'| refused for a limit',len(ref),'| of these, another choice compiles',len(h))
        for m,c in C.Counter(re.sub(r'\d+','N',r[2]) for r in ref).most_common():print('   refusal',c,m)
        for r in h:print('   HOLE',repr(r[0][:70]),r[1] or 'byte','|',r[2],'|',r[3])
    print('DONE')
