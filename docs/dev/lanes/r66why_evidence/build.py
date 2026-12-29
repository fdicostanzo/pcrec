"""r66why: builds the one-change variants of R-66's look and COUNTS (no timing).   build.py [KEY..]
Arms (every one from scratch/r66time/b/KEY, last night's texts; gcc -O2; C edits on zw.c, assembly edits on gcc's own output for zw.c):
  ta before     tb the same again (null arm)     zw after
 C:  cs  the same look written as a statement: `if (s[p] != b) { q = memchr(..); if (!q) return 0; p = q - s; }` (a hit moves nothing)
     cq  the look only where p has moved off the search's start (`p != search_from &&`): the way back after a rejected candidate
     cb  the same scope with no test: the first search is a bare memchr ahead of the loop, the look stays in the loop (PF sites of one shape only)
 S:  xn  after, its compare and jump replaced by one 5-byte nop: after's registers and places, no look
     xl  after, the load and compare kept, no jump          xj  after, the jump kept on a register compare that is never true, no load
     xf  after, the load is of subject[0], not of the position     xp  after, compare and jump moved down to just before the call
KEYS of the break-even sweep: f (PF row), l (landmark row), k (back row); texts of 256 KiB, HIT share p, `r` drawn at random, `c` a cycle of 20 units (can be guessed)."""
import os,random,re,shutil,subprocess,sys
sys.dont_write_bytecode=True
S='/var/tmp/pcrec-pcrec/scratch/r66time';B=S+'/b';O=S+'/why';H=os.path.dirname(os.path.abspath(__file__));LAY=24
ORD='o001 o003 o005 o015 o016 o017 o018 o019 o021 o022 o024 o025'.split();GAIN='c1 h1 h2 h3'.split();ASM='o003 o017 o016 o021'.split()
SW={'f':'o016','l':'s6','k':'s12'};P=[0,2,5,10,15,20,30,40,50,60,70,80,90,100]
LINE=re.compile(r'^(\s*)const void \*q = ((?:start < subject_length && )?subject\[(\w+)\] == (\d+)) \? subject \+ \w+ : (memchr\(.*\);)$',re.M)
def sh(*a):
    z=subprocess.run(a,capture_output=True,text=True)
    if z.returncode:raise SystemExit('FAILED %s\n%s'%(' '.join(a)[:300],z.stderr[:900]))
    return z.stdout
def ren(t,x):return re.sub(r'\bzw(?=_|\b)',x,t).replace('ZW_',x.upper()+'_')
def cs(t):
    def f(m):
        i,look,p,b,call=m.groups();return f'{i}const void *q;\n{i}if (!({look})) {{ q = {call}'
    t,n=LINE.subn(f,t);assert n
    # the two or three lines after it: the NULL test and the store go inside the block
    t,m=re.subn(r'(\{ q = memchr\(.*\);)\n(\s*if \(!q\) [^\n]*\n)(\s*\w+ = [^\n]*;\n)',r'\1\n\2\3        }\n',t)
    if m!=n:return None
    return t
def cq(t):return LINE.sub(lambda m:f'{m[1]}const void *q = {m[3]} != search_from && {m[2]} ? subject + {m[3]} : {m[5]}',t)
def cb(t):
    a='    for (;;) {\n        if (zw_forward_accepts(zw_forward_is_accepting, forward_state)) last_accept_position = scan_position;\n'
    m=re.search(r'        if \(forward_state == 0 && last_accept_position == \(size_t\)-1\) \{\n(.*?\n)        \}\n',t,re.S)
    if t.count(a)!=1 or not m or len(LINE.findall(m[1]))!=1 or not re.search(r'zw_forward_is_accepting\[\d+\] = \{\n\s*0,',t):return None
    z=LINE.sub(lambda q:f'{q[1]}const void *q = {q[5]}',m[1]).replace('            ','        ')
    return t[:m.end()].replace(a,'    {\n'+z+'    }\n    goto zw_past;\n'+a)+'zw_past:\n'+t[m.end():]
def asm(s,b):
    L=s.split('\n');i=[k for k,l in enumerate(L) if l.strip()==f'cmpb\t${b}, (%rdi)' and L[k+1].strip().startswith('je\t')];assert len(i)==1,i
    i=i[0];c,j=L[i],L[i+1];lea=next(l for l in L[i-1:i-4:-1] if '%rdi' in l);base=re.search(r'leaq\t0?\((%\w+),',lea)[1]
    call=next(k for k in range(i,i+14) if 'memchr@PLT' in L[k]);r=lambda *n:'\n'.join(L[:i]+list(n)+L[i+2:])
    return {'xn':r('\t.byte 0x0f,0x1f,0x44,0x00,0x00'),'xl':r(c,'\t.byte 0x66,0x90'),'xj':r(f'\tcmpb\t${b}, %al',j,'\tnop'),'xf':r(f'\tcmpb\t${b}, ({base})',j),
            'xp':'\n'.join(L[:i]+L[i+2:call]+[c,j]+L[call:])}
def sweep(kind):
    unit,gap,tail={'f':(b'ac',b';;;;;',b'ab'),'l':(b'b',b';;;;;;',b'ab'),'k':(b'\nc',b';;;;;',b'')}[kind];out=[]
    for how in'rc':
        for p in P:
            r=random.Random(f'{kind}{how}{p}');N=262144;t=bytearray(gap);cyc=[i<round(p/5) for i in range(20)];r.shuffle(cyc);k=0
            if how=='c' and p%5:continue
            while len(t)<N-16:t+=unit+(b'' if (cyc[k%20] if how=='c' else r.random()*100<p) else gap);k+=1
            out.append((f'{how}{p:03d}',bytes(t+gap+tail)))
    return out
def build(key):
    src=B+'/'+SW.get(key,key);d=f'{O}/{key}';os.makedirs(d+'/t',exist_ok=True);R=lambda f:open(f'{src}/{f}',encoding='latin1').read();W=lambda f,t:open(f'{d}/{f}','w',encoding='latin1').write(t)
    zc,zh=R('zw.c'),R('zw.h');V={'zw':zc}
    if key in ORD+GAIN:
        for n,f in(('cs',cs),('cq',cq),('cb',cb)):
            x=f(zc);
            if x:V[n]=x
            else:print(key,n,'not of this shape')
    elif key in SW and key!='k':V['cs']=cs(zc)
    for x in('ta','tb'):
        for e in'ch':shutil.copyfile(f'{src}/{x}.{e}',f'{d}/{x}.{e}')
        sh('gcc','-O2','-w','-c',f'{d}/{x}.c','-o',f'{d}/{x}.o')
    for x,t in V.items():
        W(x+'.c',ren(t,x));W(x+'.h',ren(zh,x));sh('gcc','-O2','-w','-c',f'{d}/{x}.c','-o',f'{d}/{x}.o')
    # how many looks, how many at the search's own start, how many find the byte
    c=LINE.sub(lambda m:f'{m[1]}r66_n++; r66_f += {m[3]} == search_from; r66_t += ({m[2]}); r66_b += {m[3]} != search_from && ({m[2]});\n{m[0]}',zc).replace('#include "zw.h"\n','#include "zw.h"\nextern long r66_n, r66_t, r66_f, r66_b;\n',1)
    W('cnt.c',c);sh('gcc','-O2','-w','-c',d+'/cnt.c','-o',d+'/cnt.o')
    if key in ASM:
        b=LINE.search(zc)[4]
        for x,t in asm(sh('gcc','-O2','-w','-S',d+'/zw.c','-o','-'),b).items():
            t=re.sub(r'\bzw(?=_)',x,t);W(x+'.s',t);sh('gcc','-c',f'{d}/{x}.s','-o',f'{d}/{x}.o');V[x]=t
    arms=['ta','tb']+list(V);T=[]
    if key in SW:
        for n,b in sweep(key):open(f'{d}/t/{n}','wb').write(b);T.append(n)
    else:
        for n in sorted(os.listdir(src+'/t')):shutil.copyfile(f'{src}/t/{n}',f'{d}/t/{n}');T.append(n)
    W('arms.h',''.join(f'A({x})\n' for x in arms));sh('gcc','-O2','-w','-I',d,'-c',H+'/drv.c','-o',d+'/drv.o')
    cd=open(H+'/drv.c').read().replace('int main(','long r66_n, r66_t, r66_f, r66_b;\nint main(',1).replace('pass(T[0].f);\n','pass(T[0].f);\n        r66_n = r66_t = r66_f = r66_b = 0; pass(zw_search); printf("%s\\tLOOKS\\t%ld\\t%ld\\t%ld\\t%ld\\t%ld\\n", nm, mt, r66_n, r66_t, r66_f, r66_b);\n',1)
    os.makedirs(d+'/c',exist_ok=True);W('c/cntdrv.c',cd);W('c/arms.h','A(ta)\nA(zw)\n');sh('gcc','-O2','-w','-I',d+'/c','-I',d,d+'/c/cntdrv.c',d+'/ta.o',d+'/cnt.o','-o',d+'/xc')
    for j in range(1,LAY+1):
        r=random.Random(f'{key}{j}');o=arms[:];r.shuffle(o);objs=[]
        for k,x in enumerate(o):
            W(f'p{k}.s','.text\n.p2align 6\n.skip %d, 0x90\n'%(16*((j+k)%4)+64*r.randrange(64)));objs+=[f'{d}/p{k}.s',f'{d}/{x}.o']
        sh('gcc',d+'/drv.o',*objs,'-o',f'{d}/x{j}')
    q=''.join(f'{d}/t/{t}\n' for t in T);z=subprocess.run([d+'/x1','count'],input=q,capture_output=True,text=True);lk=subprocess.run([d+'/xc','count'],input=q,capture_output=True,text=True)
    looks={l.split('\t')[0]:l.split('\t')[2:] for l in lk.stdout.splitlines() if '\tLOOKS\t' in l};out=[]
    for l in z.stdout.splitlines():
        t,a,ok,rc,m,ins=l.split('\t');out.append('\t'.join([key,t,a,ok,rc,m,ins]+looks[t][1:]))
    bad=z.returncode or lk.returncode or any('\tWRONG\t' in l for l in out) or len(out)!=len(T)*len(arms)
    print(key,'arms',' '.join(arms),'texts',len(T),'RED' if bad else 'ok',flush=True);return out,bool(bad)
if __name__=='__main__':
    ks=sys.argv[1:] or ORD+GAIN+list(SW);R=[];red=0
    for k in ks:o,b=build(k);R+=o;red+=b
    open(O+'/count.tsv','w').write('\n'.join(R)+'\n');print('BUILD COMPLETE',len(ks),'red',red);sys.exit(bool(red))
