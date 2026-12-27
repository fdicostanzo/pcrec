"""One change to a COPY of the one-pass artifact, timed beside today's and the unchanged one.
   one.py KEY VARIANT CALL:TEXT[,CALL:TEXT..]     KEY = a folder of scratch/carettime/b; the variant takes the `twin` arm of the carettime driver
VARIANT  same              the artifact under another name (null)
         branch[:M..]      machine M (forward reverse anchored landmark lmverify; default all) carries its state by a BRANCH: switch (state) { case k: state = k (opaque) }
         few:M=7,9+M=4,46  machine M: the same with plain compares, for the named states only
         branchdep[:M..]   the same switch and the same jumps, then the loaded state is put back in the chain (and $0; add): the control
         thread[:M..]      machine M keeps its state in the PROGRAM COUNTER, the form today's artifact has: one copy of the loop body a state, goto *targets_k[class]
         hold[:M..]        the step writes the state only when it CHANGES: n = step(..); if (n != state) state = n (the compare is opaque, or gcc puts the loaded value back): no copy of the loop
         end-N             no reverse pass: the start is the end less N (only where every match has that length)
         peek              every `const void *q = memchr(E, B, N)` first looks at the byte at E itself: a hop of no distance is then a predicted branch, not a call's result
         flag:A,B          -DA .. no source change
         sed:FROM=>TO      one textual change (FROM must occur; ALL occurrences)
Prints cycles a byte, ratio to today, cycles an instruction. env: REPS (7) ROUNDS (3) NS (300000) CFLAGS CORE (6)"""
import os,re,subprocess,sys,statistics as st,tempfile
B='/var/tmp/pcrec-pcrec/scratch/carettime/b';S='/var/tmp/pcrec-pcrec/scratch/caretwhy';H=os.path.dirname(os.path.abspath(__file__))
def table(c,name):
    m=re.search(r'\b%s\[\d*\] = \{([^}]*)\}'%name,c);return sorted({int(x) for x in m[1].replace('\n',' ').split(',') if x.strip()}) if m else None
def brace(c,i):
    n=0
    for j in range(i,len(c)):
        n+=(c[j]=='{')-(c[j]=='}')
        if c[j]=='}' and not n:return j
def thread(c,m):
    """the loop of machine m, one copy a state"""
    sv=m+'_state';P='zw_'+m;unit=re.search(r'%s_step\(const[^)]*\)\n\{ return transitions\[s( \* (\d+))? \+ cl\]; \}'%P,c)
    tab=[int(x) for x in re.search(r'\b%s_next_state\[\d*\] = \{([^}]*)\}'%P,c)[1].replace('\n',' ').split(',') if x.strip()]
    if unit[2]:N=int(unit[2]);u=1
    else:
        g=[int(x) for x in re.findall(r'%s_row\(%s_state s\) \{ return s / (\d+)'%(P,P),c)]
        if g:N=g[0]
        else:N=max(int(x) for x in re.search(r'\b%s_byte_class\[256\] = \{([^}]*)\}'%P,c)[1].replace('\n',' ').split(',') if x.strip())+1
        u=N
    assert len(tab)%N==0,(len(tab),N);S=len(tab)//N;at=c.index('%s_step(%s_next_state'%(P,P));i=c.rindex('for (;;) {',0,at);o=i+9;e=brace(c,o);body=c[o+1:e]
    st=re.search(r'\b%s = %s_step\(%s_next_state, (\w+), (.*)\);'%(sv,P,P),body);view,cls=st[1],st[2]
    dead='if (%s_is_dead(%s)) break;'%(P,sv);assert dead in body
    pre,post=body.split(st[0]);mid,tail=post.split(dead,1);tail=re.sub(r'^\s*//.*','',tail)
    mid=re.sub(r'if \(!%s_is_stop\(%s\)\) continue;.*'%(P,sv),'',mid)
    tail=tail.replace('%s_scan_edge:;'%P,'').replace('goto %s_scan_views;'%P,'');pre=pre.replace('%s_scan_views:;'%P,'')
    c=c.replace('static inline __attribute__((always_inline)) int zw__find(','static __attribute__((noinline)) int zw__find(')   # a labels table cannot be inlined
    i=c.rindex('for (;;) {',0,c.index('%s_step(%s_next_state'%(P,P)));e=brace(c,i+9)
    pre=re.sub(r'\b%s = (.*?);'%sv,r'goto *%s_V[(\1) / %d];'%(P,u),pre)                                                             # a seed inside the head: past the head of that state
    tail=re.sub(r'\b%s = (.*?);'%sv,r'goto *%s_V[(\1) / %d];'%(P,u),tail)
    a,b=pre.split('%s_state %s = '%(P,view),1) if view!=sv else ('',pre);pre=a+'%s_v%%d:;\n'%P+('%s_state %s = '%(P,view)+b if view!=sv else b)
    out=['goto *%s_L[%s / %d];\n'%(P,sv,u)]
    lab=lambda x:'&&%s_done'%P if x<0 or x==65535 else '&&%s_l%d'%(P,x//u)
    for k in range(S):
        f=lambda t:re.sub(r'\b%s\b'%sv,'((%s_state)%d)'%(P,k*u),t).replace('break;','goto %s_done;'%P)
        same='' if view==sv else 'if (__builtin_expect(%s != %d, 0)) { %s_state n_ = %s_step(%s_next_state, %s, %s_c); if (%s_is_dead(n_)) goto %s_done; goto *%s_L[n_ / %d]; }\n'%(view,k*u,P,P,P,view,P,P,P,P,u)
        out.append('%s_l%d: {\n%s\n%s\n%s_c = %s;\n%s\n%sgoto *%s_T[%d][%s_c];\n}\n'%(P,k,f(tail),f(pre).replace('_v%d:','_v'+str(k)+':'),P,cls,f(mid),same,P,k,P))
    decl='static const void *const %s_V[%d] __attribute__((unused)) = {%s};\n'%(P,S,','.join('&&%s_v%d'%(P,k) for k in range(S)))+'static const void *const %s_L[%d] = {%s};\nstatic const void *const %s_T[%d][%d] = {%s};\nunsigned %s_c;\n'%(P,S,','.join('&&%s_l%d'%(P,k) for k in range(S)),P,S,N,',\n'.join('{'+','.join(lab(x) for x in tab[k*N:k*N+N])+'}' for k in range(S)),P)
    c=c[:i]+'{\n'+decl+''.join(out)+'}\n%s_done:;\n'%P+c[e+1:]
    return re.sub(r'if \(%s_is_stop\(%s\)\) goto %s_scan_edge;.*'%(P,sv,P),'',c)
def change(c,v):
    if ' ;; ' in v:
        for x in v.split(' ;; '):c=change(c,x)
        return c
    if v=='same' or v.startswith('flag'):return c
    if v.startswith('sed:'):
        a,b=v[4:].split('=>');assert a in c,a;return c.replace(a,b)
    if v.startswith('end-'):
        at=c.index('zw_reverse_step(zw_reverse_next_state');i=c.rindex('for (;;) {',0,at);e=brace(c,i+9);return c[:i]+'match_start_position = match_end_position - %d;'%int(v[4:])+c[e+1:]
    if v=='peek':
        c,k=re.subn(r'const void \*q = memchr\((subject \+ \w+), (\d+), ',r'const void *q = *(\1) == \2 ? (const void *)(\1) : memchr(\1, \2, ',c);assert k,'no memchr';return c
    if v.startswith('thread'):
        ms=v.partition(':')[2];n=0
        for m in (ms.split('+') if ms else ['forward','reverse','anchored','landmark','lmverify']):
            if 'zw_%s_next_state['%m in c:c=thread(c,m);n+=1
        assert n;return c
    if v.startswith('few:'):
        for x in v[4:].split('+'):
            m,ks=x.split('=');ks=[int(k) for k in ks.split(',')];f='static inline __attribute__((always_inline)) unsigned br_%s(unsigned v)\n{\n    unsigned r;\n'%m+''.join('    if (v == %d) { __asm__("movl $%d, %%0" : "=r"(r)); return r; }\n'%(k,k) for k in ks)+'    return v;\n}\n'
            c,k=re.subn(r'(\b%s_state = )(zw_%s_step\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\));'%(m,m),r'\1br_%s(\2);'%m,c);assert k
            i=c.index('#include "zw.h"')+len('#include "zw.h"\n');c=c[:i]+f+c[i:]
        return c
    if v.startswith('hold'):
        ms=v.partition(':')[2];n=0
        for m in (ms.split('+') if ms else ['forward','reverse','anchored','landmark','lmverify']):
            pat=re.compile(r'\b%s_state = (zw_%s_step\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\));'%(m,m));view='%s_view_state'%m
            c,k=pat.subn(lambda q:'{ zw_%s_state n_ = %s; unsigned e_ = n_ != %s_state; __asm__("" : "+r"(e_)); if (__builtin_expect(e_, 0)) { %s_state = n_; __asm__("" : "+r"(%s_state)); } }'%(m,q[1],m,m,m),c);n+=k
        assert n,'nothing changed';return c
    kind,_,ms=v.partition(':');ms=ms.split('+') if ms else ['forward','reverse','anchored','landmark','lmverify'];n=0
    for m in ms:
        t=table(c,'zw_%s_next_state'%m)
        if t is None:continue
        sg='short zw_%s_next_state'%m in c and 'unsigned short zw_%s_next_state'%m not in c
        f='static inline __attribute__((always_inline)) unsigned br_%s(unsigned v)\n{\n    unsigned r;\n    switch (v) {\n'%m
        vals=[x for x in t if x!=65535 and x>=0]
        f+=''.join('    case %d: __asm__("movl $%d, %%0" : "=r"(r)); break;\n'%(x,x) for x in vals)+'    default: r = v; break;\n    }\n'
        if kind=='branchdep':f+='    __asm__("andl $0, %0" : "+r"(v)); r += v;\n'
        f+='    return r;\n}\n'
        pat=re.compile(r'(\b%s_state = )(zw_%s_step\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\));'%(m,m));c,k=pat.subn(r'\1br_%s(\2);'%m,c);n+=k
        i=c.index('#include "zw.h"')+len('#include "zw.h"\n');c=c[:i]+f+c[i:]
    assert n,'nothing changed';return c
def build(key,v,cf=()):
    d=tempfile.mkdtemp(prefix=key+'.',dir=S);s=f'{B}/{key}';c=change(open(s+'/zw.c',encoding='latin1').read(),v)
    r=lambda x:re.sub(r'\bzw(?=_|\.h)','tb',re.sub(r'\bZW_','TB_',x))
    open(d+'/tb.c','w',encoding='latin1').write(r(c));open(d+'/tb.h','w',encoding='latin1').write(r(open(s+'/zw.h',encoding='latin1').read()))
    fl=['-O2','-w',*cf,*os.environ.get('CFLAGS','').split()]
    subprocess.run(['gcc',*fl,'-c',d+'/tb.c','-o',d+'/tb.o'],check=True)
    subprocess.run(['gcc','-O2','-w','-I',s,H+'/../carettime_evidence/drv.c',s+'/ta.o',d+'/tb.o',s+'/zw.o','-o',d+'/x'],check=True);return d
def time(key,d,cells):
    R={};T=open(d+'/time.out','w')
    for q in range(int(os.environ.get('ROUNDS','3'))):
        z=subprocess.run(['timeout','60','taskset','-c',os.environ.get('CORE','6'),d+'/x','time',str(q),os.environ.get('REPS','7'),os.environ.get('NS','300000')],input=''.join(f'{c} {B}/{key}/t/{t}\n' for c,t in cells),capture_output=True,text=True)
        assert z.returncode==0,z.returncode;T.write(z.stdout)
        for l in z.stdout.splitlines():
            _,c,t,a,fl,cy,ins,mi,ns=l.split('\t');assert not int(fl)&1,'ANSWER MOVED';R.setdefault((c,t),{}).setdefault(a,[]).append((float(cy),float(ins),float(mi)))
    return {i:{a:tuple(st.median(z) for z in zip(*v)) for a,v in m.items()} for i,m in R.items()}
if __name__=='__main__':
    key,v,cs=sys.argv[1:4];cells=[tuple(x.split(':')) for x in cs.split(',')]
    d=build(key,v,['-D'+x for x in v[5:].split(',')] if v.startswith('flag:') else ());R=time(key,d,cells)
    for (c,t),m in R.items():
        n=os.path.getsize(f'{B}/{key}/t/{t}');a=m['today'];w=lambda x:'%8.2f c/B %6.2fx ins %6.2fx %.2f c/i %5.0f miss'%(x[0]/n,x[0]/a[0],x[1]/a[1],x[0]/x[1],x[2])
        print('%s %-22s %s %-20s today %6.2f c/B | new %s | changed %s'%(key,v[:60],c,t,a[0]/n,w(m['new']),w(m['twin'])),flush=True)
