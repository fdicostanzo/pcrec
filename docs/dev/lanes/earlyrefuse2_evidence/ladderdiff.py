#!/usr/bin/env python3
"""ladderdiff.py BASE MINE ONEX WORK SEED N [PROCS] (lane earlyrefuse2, review r274 F1): patterns built so an artifact lands near the low limits (30000 code, 60000 total).
BASE = the low-limit build of 0a1546290; MINE = the same limits, stop at 3x, printing rows; ONEX = stop at 1x, trace build
(mkrow.sh beside this file builds MINE and ONEX; BASE is the same three -D limits on the base tree).
Compares acceptance and the artifact's bytes; counts the rows taken by a run that had already stopped an attempt early."""
import sys,os,random,subprocess,re,collections
from concurrent.futures import ThreadPoolExecutor
BASE,MINE,ONEX,WORK=sys.argv[1:5]; SEED,N=int(sys.argv[5]),int(sys.argv[6]); PROCS=int(sys.argv[7]) if len(sys.argv)>7 else 1
def words(r,n):
    return sorted({''.join(r.choice('abcdefghij') for _ in range(r.choice((3,4,5,6,8)))) for _ in range(n)})
def body(r):
    k=r.randrange(9)
    if k<3: return '(a|b)'
    if k==3: return r.choice(['(?:ab|c)','([ab]c|d)','(?:a|ab)','(a|ab)','(?:(?=a)a|b)'])
    if k<7: return r.choice(['(','(?:'])+'|'.join(words(r,r.choice((8,20,40,80,150))))+')'
    if k==7: return '(?>a|ab)'
    return '(a|b\\d)'
def nest(r):
    p=body(r)
    for _ in range(r.randrange(1,6)):
        q='{%d}'%r.choice((3,5,9,17,17,33,41,41)) if r.random()<.75 else r.choice(['{0,9}','{2,}','{1,17}','{8,12}'])
        if r.random()<.12: q+='+'
        elif r.random()<.1: q+='?'
        p=r.choice(['(%s%s)','(?:%s%s)','(?:%s%s)','(?:%s%s|y)'])%(p,q)
    return p
def fill(r):
    k=r.randrange(4); n=r.randrange(1,60)
    return [ '(?:a|bc)d'*n, '(x|yz)w'*(n//2), 'q*r'*n, '(?:'+'|'.join(words(r,2*n))+')'][k]
def pattern(r):
    p=nest(r)
    k=r.randrange(8)
    if k in(0,1): p+=r.choice(['needle','xyzzy','Z','qqq'])
    elif k==2: p+=fill(r)+r.choice(['needle',''])
    elif k==3: p=fill(r)+p
    elif k==4: p='(?:aa|a){%d,%d}+'%(r.choice((2,4,8)),r.choice((12,20,33)))+r.choice(['a','','b'])+'b'+r.choice(['',p])
    elif k==5: p=r.choice(['x','(?i)','\\b','^','(?<=a)'])+p+r.choice(['$','\\b','needle',''])
    elif k==6: p='(?:'+'|'.join(words(r,r.choice((60,150,300))))+')'+r.choice(['Z','needle','(?1)?',''])+r.choice([p,''])
    return p
def flags(r):
    f=[]
    if r.random()<.65: f.append('--engine=vm')
    if r.random()<.5: f.append('--tune=%d'%r.choice((-2,-1,1,2,2)))
    if r.random()<.12: f+=['-e','utf8']
    if r.random()<.12: f.append('--size-cap=refuse')
    if r.random()<.08: f.append('--no-captures')
    if r.random()<.08: f.append('-fprefilter')
    if r.random()<.06: f.append('-fno-prefilter-collapse')
    return f
def run(b,p,f,o):
    for x in (o,o[:-2]+'.h'):
        if os.path.exists(x): os.remove(x)
    try: r=subprocess.run(['prlimit','--as=2500000000','/usr/bin/gnutimeout','90',b,'-p','rx','--features','all',*f,'-o',o,'--pattern',p],capture_output=True)
    except OSError as e: return 'OS',None,str(e)
    e=r.stderr.decode('latin1'); t=None
    if r.returncode==0: t=open(o,'rb').read()+(open(o[:-2]+'.h','rb').read() if os.path.exists(o[:-2]+'.h') else b'')
    return r.returncode,t,e
def notes(e): return [l for l in e.splitlines() if l.startswith('pcrec: ') and ('note' in l or 'warning' in l)]
def last(e):
    l=[x for x in e.splitlines() if x.startswith('pcrec: ') and 'note' not in x[:14] and 'warning' not in x[:16]]
    return l[-1][:160] if l else e[-160:]
def one(i):
    r=random.Random(SEED*1000003+i); p=pattern(r); f=flags(r); d=f'{WORK}/{i%PROCS if PROCS>1 else 0}.{i}'; os.makedirs(d,exist_ok=True); o=d+'/rx.c'
    out=[]
    # the K=1 artifact's own size, then a limit within a window of it
    m=run(BASE,p,f+['--unroll=1','--max-emit-code-bytes=2000000','--max-emit-bytes=4000000','--warn-emit-bytes=1'],o)
    z=re.search(r'(\d+) bytes of emitted C source \((\d+) of code',m[2]); g=list(f)
    if z and r.random()<.85:
        if r.random()<.85: g.append('--max-emit-code-bytes=%d'%max(30000,int(z[2])-r.choice((-60,0,100,250,400,700,1200,2500,5000)) - r.randrange(-80,120)))
        if int(z[1])>50000 or r.random()<.3: g.append('--max-emit-bytes=%d'%max(60000,int(z[1])-r.randrange(-300,1500)))
    a=run(BASE,p,g,o); rows=[]
    for nm,b in (('3x',MINE),('1x',ONEX)):
        c=run(b,p,g,o); rs=re.findall(r'^ROW (\S+) (\d) (\d) (\d)$',c[2],re.M); rows.append(rs); bad=None
        if a[0]!=c[0]: bad='ACCEPT'
        elif a[1]!=c[1]: bad='BYTES'
        elif 'internal error' in c[2] and 'internal error' not in a[2] or 'CANDORACLE' in c[2]: bad='INTERNAL'
        elif a[0]==0 and notes(a[2])!=notes(c[2]): bad='NOTES'
        if bad: out.append(f'{bad} {nm} i={i} base={a[0]} mine={c[0]} {g} {p!r} :: {last(a[2])} :: {last(c[2])}')
    for x in os.listdir(d): os.remove(d+'/'+x)
    os.rmdir(d)
    return a[0],rows,out
if __name__=='__main__':
    os.makedirs(WORK,exist_ok=True); acc=collections.Counter(); cnt={'3x':collections.Counter(),'1x':collections.Counter()}; resc=collections.Counter(); bad=0
    with ThreadPoolExecutor(PROCS) as ex:
        for n,(rc,rows,out) in enumerate(ex.map(one,range(N)),1):
            acc[rc]+=1
            for nm,rs in zip(('3x','1x'),rows):
                seen=False
                for row,now,st,early in rs:
                    if st=='1' and early=='1': cnt[nm][row]+=1; seen=True
                if seen and rc==0: resc[nm]+=1
            for l in out: bad+=1; print(l,flush=True)
            if n%500==0: print(f'-- {n} patterns, {bad} differences, accepted after a stop {dict(resc)}, rows 3x {dict(cnt["3x"])} 1x {dict(cnt["1x"])}',flush=True)
    print('patterns',N,'base rc',dict(acc),'accepted after an early stop',dict(resc))
    for nm in cnt: print('rows after a stop',nm,dict(cnt[nm]))
    print(f'== ladderdiff COMPLETE: {N} patterns, {bad} differences')
