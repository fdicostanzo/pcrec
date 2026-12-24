import json,sys,subprocess,os,re,random,tempfile,ctypes as C
import re._parser as sp, re._constants as sc
from concurrent.futures import ThreadPoolExecutor
S='/var/tmp/pcrec-pcrec/scratch/needbyte'
base,new,A,B,out=sys.argv[1:6]
L=C.CDLL('libpcre2-8.so.0'); L.pcre2_compile_8.restype=C.c_void_p; L.pcre2_match_data_create_from_pattern_8.restype=C.c_void_p
L.pcre2_get_ovector_pointer_8.restype=C.POINTER(C.c_size_t)
def pc(p,u8):
    e=C.c_int();o=C.c_size_t(); r=L.pcre2_compile_8(p,C.c_size_t(len(p)),C.c_uint32(0x00080000 if u8 else 0),C.byref(e),C.byref(o),None)
    return r and (C.c_void_p(r),C.c_void_p(L.pcre2_match_data_create_from_pattern_8(C.c_void_p(r),None)))
def pm(c,s,at=0,opt=0):
    rc=L.pcre2_match_8(c[0],s,C.c_size_t(len(s)),C.c_size_t(at),C.c_uint32(opt),c[1],None)
    if rc<=0: return None
    v=L.pcre2_get_ovector_pointer_8(c[1]); return v[0],v[1]
def gen(t,rng):
    o=''
    for op,a in t:
        op=str(op)
        if op=='LITERAL': o+=chr(a)
        elif op=='NOT_LITERAL': o+='b' if a!=98 else 'c'
        elif op=='ANY': o+=rng.choice('ab1 ')
        elif op=='IN':
            pool=[c for c in 'abcxyz019_ -.@;XYZ\n' if re.match('['+''.join('')+']' if 0 else '.',c,re.S) and inn(a,ord(c))]
            for x in a:
                if str(x[0])=='LITERAL': pool.append(chr(x[1]))
                if str(x[0])=='RANGE': pool.append(chr(x[1][0]))
            o+=rng.choice(pool or ['a'])
        elif op in('MAX_REPEAT','MIN_REPEAT','POSSESSIVE_REPEAT'):
            lo,hi,b=a; n=rng.randint(lo,min(int(hi),lo+3))
            for _ in range(n): o+=gen(b,rng)
        elif op=='SUBPATTERN': o+=gen(a[-1],rng)
        elif op=='ATOMIC_GROUP': o+=gen(a,rng)
        elif op=='BRANCH': o+=gen(rng.choice(a[1]),rng)
        elif op=='ASSERT' and a[0]<0: o+=gen(a[1],rng)
    return o
def inn(a,c):
    neg=False;hit=False
    for x in a:
        k=str(x[0])
        if k=='NEGATE': neg=True
        elif k=='LITERAL': hit|=x[1]==c
        elif k=='RANGE': hit|=x[1][0]<=c<=x[1][1]
        elif k=='CATEGORY':
            n=str(x[1]); ch=chr(c); w=ch.isalnum() or ch=='_'
            hit|={'CATEGORY_DIGIT':ch.isdigit(),'CATEGORY_NOT_DIGIT':not ch.isdigit(),'CATEGORY_WORD':w,'CATEGORY_NOT_WORD':not w,'CATEGORY_SPACE':ch.isspace(),'CATEGORY_NOT_SPACE':not ch.isspace()}[n]
    return hit!=neg
W='the quick brown fox jumps over 12 lazy dogs, and then (as ever) it rests; see page 47 of vol. 3 = done\n'
def units(p,u8,rng):
    c=pc(p,u8)
    if not c: return None,None
    T=[]
    try: t=sp.parse(p.decode('utf8' if u8 else 'latin1'))
    except Exception: t=None
    lits=re.sub(rb'\\[a-zA-Z]|[\\()\[\]{}?*+|^$.]',b' ',p).replace(b' ',b'') or b'a'
    for i in range(900):
        if t and i%3: 
            try: s=gen(t,rng).encode('utf8' if u8 else 'latin1','replace')
            except Exception: s=b''
        else: s=bytes(rng.choice(lits+b'a x') for _ in range(rng.randint(1,10)))
        s=rng.choice([b'',b'',b' ',b'x',b'a',b'\n'])+s
        m=pm(c,s)
        if m: T.append((m[1]-m[0],s))
        if len(T)>40: break
    return c,[s for _,s in T]
def fa(c,s):
    n=at=0
    while at<=len(s):
        m=pm(c,s,at)
        if not m: break
        n+=1; at=m[1] if m[1]>m[0] else m[1]+1
        while at<len(s) and s[at]&0xc0==0x80: at+=1
    return n
a={(r['enc'],r['p']):r for r in json.load(open(A))}; b={(r['enc'],r['p']):r for r in json.load(open(B))}
mv=sorted(k for k in a if k in b and a[k]['h']!=b[k]['h'])
D=tempfile.mkdtemp(dir=S)
def one(ix):
    i,k=ix; enc,ps=k; p=ps.encode('latin1'); u8=enc=='utf8'; rng=random.Random(i)
    exe=[]
    for t,bn in enumerate((base,new)):
        c=f'{D}/{i}{t}.c'
        r=subprocess.run([bn,'-p','rx','--features','all','-e',enc,'-o',c,'--pattern',p],capture_output=True)
        g=subprocess.run(['nice','gcc','-O2','-w','-D_GNU_SOURCE','-DRX_U8=%d'%u8,f'-DART="{c}"','-o',c[:-2],S+'/one.c'],capture_output=True)
        if r.returncode or g.returncode: return (k,'build')
        exe.append(c[:-2])
    c,us=units(p,u8,rng)
    q=a[k]['REQ_BYTE']; q=bytes([int(q)]) if q and q.isdigit() else None
    prose=(W*300).encode()
    if q: prose=prose.replace(q,b'')
    tx={}
    if us:
        best=max(((fa(c,((u+s)*40))/len((u+s)*40),(u+s)) for u in us[:12] for s in (b'',b' ',b'x',b'a',b'\n')),key=lambda x:x[0])[1]
        tx['dense']=(best*(16000//len(best)))
        w=b'the quick '+best+b' of a row '; tx['words']=w*(16000//len(w))
        tx['mixed']=b''.join(rng.choice(us)+rng.choice([b' ',b'x ',b' foo ']) for _ in range(3000))[:16000]
        tx['sparse']=b''.join(prose[j*400:j*400+400]+b' '+best+b' ' for j in range(40))
        tx['far']=prose[:16000]+b' '+best
    tx['absent']=prose[:16000]
    res={}
    for n,s in tx.items():
        fn=f'{D}/{i}.t'; open(fn,'wb').write(s)
        v=[subprocess.run([x,fn,'0','all'],capture_output=True).stdout.split() for x in exe]
        res[n]=(int(v[0][0]),int(v[1][0]),int(v[0][1]),v[0][1]==v[1][1])
    res['unit']=best.decode('latin1') if us else ''; res['first']={n:s[:60].decode('latin1') for n,s in tx.items()}
    return (k,a[k]['DFA_SCAN'],a[k]['DFA_PREFILTER'],a[k]['REQ_BYTE'],a[k]['REQ_RUN'],res)
with ThreadPoolExecutor(3) as ex: R=list(ex.map(one,enumerate(mv)))
json.dump(R,open(out,'w'))
import collections
for r in R:
    if len(r)==2: print('BUILD',r); continue
for scan in sorted({r[1] for r in R if len(r)>2}):
    print('==',scan)
    for t in('dense','words','mixed','sparse','far','absent'):
        x=sorted((r[5][t][1]/r[5][t][0],r[0],r[5][t][2],r[5][t][3]) for r in R if len(r)>2 and r[1]==scan and t in r[5])
        if x: print('  %-7s n=%d min %.2f med %.2f max %.2f >1.05: %d  bad:%d'%(t,len(x),x[0][0],x[len(x)//2][0],x[-1][0],sum(y[0]>1.05 for y in x),sum(not y[3] for y in x)), '%.2f %s %d matches'%(x[-1][0],x[-1][1],x[-1][2]))
