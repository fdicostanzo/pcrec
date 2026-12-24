import sys,re,subprocess,os,random,ctypes,hashlib,collections
R="/var/tmp/pcrec-pcrec/scratch/crit-caretarch"; V=R+"/.coord/v/pop2"; os.mkdir(V); sys.path.insert(0,R+"/T/docs/dev/lanes/reread_evidence"); import census
L=ctypes.CDLL("libpcre2-8.so.0");P=ctypes.c_void_p;S=ctypes.c_size_t;U=ctypes.c_uint32
L.pcre2_compile_8.restype=P;L.pcre2_compile_8.argtypes=[ctypes.c_char_p,S,U,P,P,P];L.pcre2_match_data_create_from_pattern_8.restype=P;L.pcre2_match_data_create_from_pattern_8.argtypes=[P,P]
L.pcre2_match_8.argtypes=[P,ctypes.c_char_p,S,S,U,P,P];L.pcre2_get_ovector_pointer_8.restype=ctypes.POINTER(S);L.pcre2_get_ovector_pointer_8.argtypes=[P]
def comp(cc,p,d,ex=()):
    os.makedirs(d,exist_ok=True)
    r=subprocess.run([cc,"-p","rx","--features","all","-fno-comments",*ex,"-o",d+"/rx.c","--pattern",p.encode("latin1")],capture_output=True)
    return None if r.returncode else open(d+"/rx.c",encoding="latin1").read()
import itertools
fam=['(?:^|b)a$','(?:^|b)a\\z','^aa$|b$','(?m:^a)$|b$','(?:^|b)[ac]$','(?:^|bc)a$','(?:\\A|b)a\\Z','(?:^a|b)$','(?:^|x)ab{1,3}$','(?:^|b)a+$','^a$|ba$','(?:\\G|b)a$','(?:^)?a$','^?a$','(?:^|a)$','^\\d$|\\s$']
pop=[(p,'fam') for p in fam]; T=R+"/T/build/pcrec"; feat=R+"/firstunit/feat/build/pcrec"
splits=[];pin=collections.Counter()
for p,tag in pop:
    c=comp(T,p,V+"/a")
    if c is None: continue
    if '#define RX_COMPOUND "split"' in c: splits.append((p,c))
    m=re.search(r"const size_t start_max = (\w+)",c)
    if '"attempt"' in c and '"split"' not in c and m and m[1]=="0":
        f=comp(feat,p,V+"/b"); pin["identical" if f==c else "moved"]+=1
print("start-pinned (start_max=0), feat vs T:",dict(pin)); print("split of family:",[p for p,_ in splits]); print("splits byte",len(splits),"without ^ or \\A:",[p for p,_ in splits if "^" not in p and "\\A" not in p])
bad=0
for i,(p,c) in enumerate(splits):
    d=V+"/s%d"%i; os.mkdir(d); open(d+"/rx.c","w",encoding="latin1").write(c); comp(T,p,d)
    r=subprocess.run(["gcc","-O2","-w","-I"+d,R+"/.coord/v/at.c",d+"/rx.c","-o",d+"/a"],capture_output=True)
    if r.returncode: print("nobuild",p); continue
    e=ctypes.c_int();o=S();pc=L.pcre2_compile_8(p.encode("latin1"),len(p),0,ctypes.byref(e),ctypes.byref(o),None); md=L.pcre2_match_data_create_from_pattern_8(pc,None);ov=L.pcre2_get_ovector_pointer_8(md)
    rng=random.Random(p); al=(re.sub(r"\\.|[\[\](){}?*+|^$.:<>=!]","",p)[:6] or "ab").encode("latin1")+b"a \nx1"
    n=0;ex=None
    for _ in range(150):
        s=bytes(rng.choice(al) for _ in range(rng.randrange(1,12)))
        out=subprocess.run([d+"/a",s.hex()],capture_output=True,text=True).stdout.split("\n")
        got=[int(x) for x in out[0].split()[1:]]; want=[]
        for a in range(len(s)+1):
            q=L.pcre2_match_8(pc,s,len(s),a,0x80000000,md,None); want.append(ov[1]-a if q>=0 else -1)
        if got!=want: n+=1; ex=ex or (s,got,want)
    if n: bad+=1; print("MATCH-HERE WRONG",repr(p),n,"of 150",ex)
print("splits with a wrong match-here:",bad,"of",len(splits))
