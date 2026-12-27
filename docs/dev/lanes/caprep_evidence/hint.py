"""caprep: a HINT, not a timing: the iterator with today's stores, with repair 1, and with the end also returned in a register."""
import re,subprocess,statistics as st,random
S='/var/tmp/pcrec-pcrec/scratch/caprep';B1=S+'/borrow.ee6e45d4';B2=S+'/borrow.5ac2fdba';W='/home/pcrec/projects/pcrec/worktrees/caprep'
def gen(exe,a,p,env):
    subprocess.run([exe,'--harness=vm-free-search','-p',a,'--features','all','-o',f'{S}/h/{a}.c','--pattern',p],check=True,env=env);return open(f'{S}/h/{a}.c').read()
import os
for p,unit in (('(dog|cat|bird|fish)','dog cat bird fish '),('(a(b(c)d)e)','abcde '),('((?<=foo)bar)','foobar ')):
    A={}
    A['a0']=gen(B1+'/build/pcrec-harness','a0',p,{**os.environ,'PROTO_R1':'off'})
    A['a1']=gen(B1+'/build/pcrec-harness','a1',p,{**os.environ,'PROTO_R1':'all'})
    x=gen(B1+'/build/pcrec-harness','a2',p,{**os.environ,'PROTO_R1':'all'})
    i=x.index('static int a2_prefilter(');j=x.index('\n}\n',i);b=x[i:j]
    end=re.search(r'\[0\]\[1\] = \(ptrdiff_t\)([^;]*);',b)[1]
    b=b.replace('static int','static size_t',1).replace('return 1;','return (size_t)(%s) + 1;'%end)
    x=x[:i]+b+x[j:]
    x=x.replace('return a2_prefilter(subject, subject_length, search_from, capture_spans);','return a2_prefilter(subject, subject_length, search_from, capture_spans) != 0;')
    k=x.index('    r = a2_search_run(s, n, lo, c, run);');q=x[k:x.index('    return 1;\n',k)]
    x=x.replace(q,'    size_t e = a2_prefilter(s, n, lo, c);\n    if (!e) return 0;\n    e--; (void)r; (void)run;\n    *lop = e > (size_t)c[0][0] ? a2__next_pos(s, n, e - 1) : a2__next_pos(s, n, (size_t)c[0][0]);\n',1)
    open(S+'/h/a2.c','w').write(x)
    arms=['a0','a1','a2']
    if 'foo' in p:
        gen(B2+'/build/pcrec-harness','a3',p,dict(os.environ));y=open(S+'/h/a3.c').read()
        y=re.sub(r'(\[\d\])\[1\] = \(ptrdiff_t\)',lambda m:m[0],y)
        y=re.sub(r'capture_spans\[(\d)\]\[1\] = ',r'*(unsigned __PTRDIFF_TYPE__ *)&capture_spans[\1][1] = ',y);open(S+'/h/a3.c','w').write(y);arms.append('a3')
    m='#include <stdio.h>\n#include <string.h>\n#include <stdlib.h>\n#include <time.h>\n'+''.join('#include "%s.h"\n'%a for a in arms)
    m+='static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}\nint main(void){static char s[4200];size_t n=0;const char*u="%s";while(n+strlen(u)<4096){strcpy(s+n,u);n+=strlen(u);}\n'%unit
    for a in arms:
        m+='{double b=1e18;long h=0;for(int r=0;r<15;r++){double t=now();for(int k=0;k<400;k++){rx_iter it=RX_ITER_INIT((const unsigned char*)s,n);ptrdiff_t o[64*8][2];size_t q;while((q=%s_next_n(&it,o,64)))for(size_t i=0;i<q;i++)h+=o[i*%s_NCAPS][1];}t=(now()-t)/400;if(t<b)b=t;}printf("%s %%.0f %%ld  ",b,h);}\n'%(a,a.upper(),a)
    m+='{long h=0;(void)h;}puts("");return 0;}\n'
    open(S+'/h/m.c','w').write(m)
    r=collections={a:[] for a in arms}
    for t in range(9):
        o=arms[:];random.Random(t).shuffle(o)
        subprocess.run(['gcc','-O2','-w','-I',S+'/h',S+'/h/m.c',*(f'{S}/h/{a}.c' for a in o),'-o',S+'/h/x'],check=True)
        for a,v,h in re.findall(r'(a\d) (\d+) (\d+)',subprocess.run([S+'/h/x'],capture_output=True,text=True,check=True).stdout):r[a].append(int(v));H=h
    print(p,{a:(round(st.mean(v)),min(v),max(v)) for a,v in r.items()},flush=True)
