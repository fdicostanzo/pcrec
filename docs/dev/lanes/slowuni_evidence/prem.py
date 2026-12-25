#!/usr/bin/env python3
"""prem.py BIN FAMILY[,FAMILY] [N,N,..] : instructions:u (perf stat) and peak memory of one compile per size, x per doubling.

BIN is tests/growth/growth_driver.c linked with a libpcrec.a:
  gcc -O2 -g -Ilib -Isrc tests/growth/growth_driver.c build/libpcrec.a -lpthread -lm -o BIN
(for the ASan column, -O1 -fsanitize=address,leak and the library of build-asan/).  SCRATCH: an existing directory for the
pattern files.  ENG: 0 auto (default), 1 dfa, 2 vm.  TO: seconds for each compile.  Run it under scripts/watchdog -m."""
import subprocess,sys,os,re,tempfile
S=os.environ['SCRATCH']
def chain(T): return ''.join('(?<g%d>a(?&g%d))'%(i,i+1) for i in range(1,T))+'(?<g%d>b)'%T
def ring(T): return '(?:'+''.join('(?<g%d>a(?&g%d)?)'%(i,i%T+1) for i in range(1,T+1))+')'
def rring(T): return ''.join('(?<g%d>a(?&g%d)?)'%(i,(i-2)%T+1) for i in range(1,T+1))
U='[\\p{L}\\p{N}]'
F0={ # name: (gen, sizes, raise)
 'uni':(lambda n:U*n,[500,1000,2000,4000,8000,16000,32000,64000,131069],1),
 'lit':(lambda n:'a'*n,[1000,2000,4000,8000,16000],1),
 'z_cls':(lambda n:'[ab]'*n,[1000,2000,4000,8000,16000],1),
 'aab':(lambda n:'(a)a'+'b'*n+'x',[1000,2000,4000,8000],1),
 'lb':(lambda n:'(?:ab(?<=ab))'*n,[250,500,1000,2000],0),
 'lb1':(lambda n:'(?:ab(?<=ab))'*n,[250,500,1000,2000],1),
 'la':(lambda n:'(?:ab(?=ab))'*n,[250,500,1000,2000],0),
 'cnt':(lambda n:'(?:ab(?<=ab)){%d}'%n,[250,500,1000,2000],0),
 'chain':(chain,[1000,2000,4000,8000],0),
 'ring':(ring,[1000,2000,4000,8000],0),
 'rring':(rring,[1000,2000,4000,8000],0),
}
F=F0
import itertools
def cls(i):
    # a distinct irregular byte class per i: 8 member letters chosen by i's bits over 16 separated letters
    L='acegikmoqsuwyACEGIKMOQSUWY'
    return '['+''.join(L[b] for b in range(20) if ((i*2654435761>>4)&0xfffff)>>b&1)+'0]'
F.update({
 'dcls':(lambda n:''.join(cls(i) for i in range(1,n+1)),[500,1000,2000,4000],1),
 'dclsp':(lambda n:''.join('(?:'+cls(i)+'+x)' for i in range(1,n+1)),[500,1000,2000,4000],1),
 'dgrp':(lambda n:''.join('('+cls(i)+')' for i in range(1,n+1)),[500,1000,2000,4000],1),
 'lad':(lambda n:'(?:a(?=a{0,%d}b))*'%n,[250,500,1000,2000],1),
 'lawide':(lambda n:'x(?=.{%d})'%n,[1000,2000,4000,8000],1),
 'lbw':(lambda n:'(?<=a{%d})b'%n,[1000,2000,4000,8000],1),
 'lbd':(lambda n:''.join('(?:x%dy(?<=x%dy))'%(i,i) for i in range(n)),[250,500,1000,2000],1),
 'lad2':(lambda n:''.join('(?:x%dy(?=x%dy))'%(i,(i+1)%n) for i in range(n)),[250,500,1000,2000],1),
 'neg':(lambda n:'(?:ab(?!ab))'*n,[250,500,1000,2000],1),
 'negb':(lambda n:'(?:[ab]c(?<!ab))'*n,[250,500,1000,2000],1),
 'altlb':(lambda n:'|'.join('(?<=a%db)c%d'%(i,i) for i in range(n)),[250,500,1000,2000],1),
 'altla':(lambda n:'|'.join('c%d(?=a%db)'%(i,i) for i in range(n)),[250,500,1000,2000],1),
 'lablong':(lambda n:'(?:ab(?=abababab))'*n,[250,500,1000,2000],1),
 'wb':(lambda n:r'(?:ab\b.)'.replace('\\\\','\\')*n,[500,1000,2000,4000],1),
 'lit8':(lambda n:'(?:ab|cd)'*n,[1000,2000,4000,8000],1),
 'opt':(lambda n:'a?'*n+'b',[500,1000,2000,4000],1),
 'star':(lambda n:'(?:[ab]*c)'*n,[500,1000,2000,4000],1),
 'n09':(lambda n:'[0-9]*[a-z]'*n,[500,1000,2000,4000],1),
 'altw':(lambda n:'|'.join('w%dz'%i for i in range(n)),[1000,2000,4000,8000],1),
 'altcls':(lambda n:'|'.join(cls(i)+'x%d'%i for i in range(1,n+1)),[250,500,1000,2000],1),
})
def perm(T,kind):
    import random
    o=list(range(1,T+1))
    if kind=='rev': o.reverse()
    if kind=='rnd': random.Random(5).shuffle(o)
    return o
def rk(T,kind):
    # g_i needs g_(i+1); the last one is b or a call of g1: one component, widths T, T-1, ... 1
    b={i:'(?<g%d>a(?&g%d))'%(i,i+1) for i in range(1,T)}; b[T]='(?<g%d>b|a(?&g1))'%T
    return '(?(DEFINE)'+''.join(b[i] for i in perm(T,kind))+')(?&g1)'
def star2(T):
    # every g_i may call the hub, the hub calls g1; the chain fwd
    b=['(?<g%d>a(?&g%d)|aaa(?&h)(?&h))'%(i,i+1) for i in range(1,T)]+['(?<g%d>b)'%T]
    return '(?(DEFINE)(?<h>aaaa(?&g1))'+''.join(b)+')(?&g1)'
def slow(T,rev=True):
    b=['(?<g%d>b|aaa(?&g%d))'%(T,T-1)]+['(?<g%d>aaa(?&g%d)|a(?&g%d))'%(i,i-1,i+1) for i in range(T-1,1,-1)]+['(?<g1>a(?&g2))']
    if not rev: b.reverse()
    return '(?(DEFINE)'+''.join(b)+')(?&g%d)'%T
def waves(T):
    m=T//2
    P=['(?<p%d>b|aaa(?&p%d)|(?&t%d))'%(0,1,m)]+['(?<p%d>aaa(?&p%d)|a(?&p%d))'%(i,i+1,i-1) for i in range(1,m)]+['(?<p%d>a(?&p%d))'%(m,m-1)]
    h='(?<t0>'+'|'.join('a{%d}(?&p%d)'%(2*(m-k)+1,k) for k in range(m,0,-1))+')'
    t=['(?<t%d>a(?&t%d))'%(j,j-1) for j in range(1,m+1)]
    return '(?(DEFINE)'+''.join(P)+h+''.join(t)+')(?&p0)'
F.update({
 'slowr':(slow,[100,200,400],1),
 'rfwdr':(lambda n:rk(n,'fwd'),[100,200,400,800],1),
 'waves':(waves,[500,1000,2000,4000],0),
 'slow':(slow,[500,1000,2000,4000],0),
 'slowf':(lambda n:slow(n,False),[500,1000,2000,4000],0),
 'rfwd':(lambda n:rk(n,'fwd'),[1000,2000,4000,8000],0),
 'rrev':(lambda n:rk(n,'rev'),[1000,2000,4000,8000],0),
 'rrnd':(lambda n:rk(n,'rnd'),[1000,2000,4000,8000],0),
 'rhub':(star2,[1000,2000,4000,8000],0),
})
bin=sys.argv[1]; feats='all'
for f in sys.argv[2].split(','):
    g,sz,rz=F[f]; p0=None
    if len(sys.argv)>3: sz=[int(x) for x in sys.argv[3].split(',')]
    for n in sz:
        pf='%s/pat_%s_%d'%(S,f,os.getpid()); open(pf,'w').write(g(n))
        r=subprocess.run(['nice','timeout',os.environ.get('TO','60'),'perf','stat','-x,','-e','instructions:u','/usr/bin/time','-f','RSS %M CPU %U',bin,'one','0','0',str(rz),feats,os.environ.get('ENG','0'),pf],capture_output=True,text=True)
        ins=re.search(r'^(\d+),,instructions',r.stderr,re.M); rs=re.search(r'RSS (\d+) CPU ([\d.]+)',r.stderr)
        i=int(ins.group(1))/1e6 if ins else 0; m=int(rs.group(1))/1024 if rs else 0
        print('%-6s n=%-7d %9.0fM ins %s  %7.0f MB %s  cpu %s  %s'%(f,n,i,'x%.2f'%(i/p0[0]) if p0 else '     ',m,'x%.2f'%(m/p0[1]) if p0 else '     ',rs.group(2) if rs else '?',(r.stdout.strip() or 'rc=%d'%r.returncode)[-110:]),flush=True)
        p0=(i or 1,m or 1); os.unlink(pf)
