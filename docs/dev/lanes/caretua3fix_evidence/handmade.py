"""handmade.py BINDIR ENC SEED N OUT -- review r385's hand-made shapes (its price.py): N moved patterns, find-all instructions of BINDIR/new over
BINDIR/old at 4 and 64 KiB, on ordinary text (`ord-`) and on texts built from the pattern. OVER: past the owner page's figure of its kind plus a
quarter. The review ran `byte 385 200` and `utf8 386 70`.
A cell where a search ends on an error code (-3: it gave up) is of kind `gave-up:TODAY,NEW` and held to no figure (review r386 F2).
PART=I/K: every K-th of them; the lane ran four parts and joined them (results/handmade_ENC.tsv; the table is handmade_table.py's)."""
import sys,subprocess,re,os,random,tempfile,collections,statistics
PART=tuple(map(int,os.environ.get("PART","0/1").split("/"))); B,ENC,SEED,N,OUT=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; R=random.Random(SEED); c=R.choice
W=os.path.dirname(os.path.abspath(__file__))+"/../../../../"; A=W+"docs/dev/lanes/caretarch_evidence/two_drv.c"
SH='cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" rx.c o.o -o cmp'
H=[("(?:^|,)",","),("(^|\\s)"," "),("(?:^|[;:])",";"),("(?:^|\\W)","="),("(?:\\A|\\n)","\n"),("(?:^|(?<=[,;]))",","),("(?:^|--)","--"),("(?>^|/)","/"),("(?:^|\\b)"," "),("(?:^\\s*|\\|)","|"),("(?:^|[^a-z])","."),("(?:^|x|yy)","yy")]
M=[("\\w+","ab"),("[a-z]*","ab"),("[^;\\n]*","a "),(".*","a="),(".*?","a "),("\\s*","  "),("(\\d+)","12"),("([^,]*+)","a;"),("(?:ab|cd)+","ab"),("(?:\\w+\\s)*","ab "),("[a-f0-9]{2,8}","a1"),("(?:[^\"\\\\]|\\\\.)*","a\\n"),("","")]
X=[("",""),("=","="),("#","#"),("@","@"),("ERR","ERR"),("://","://"),("\\d","7"),("[!?]","!"),("\"","\""),("\\.\\.","..")]
T=[("",""),("$",""),("\\z",""),("\\b"," "),("(?=\\s|$)"," "),("(?:$|,)",","),("(?!\\w)"," "),("\\K\\w","a"),("(?m:$)","\n"),("$","")]
if ENC=="utf8": M+=[("\\p{L}+","\u00e9a"),("[^\\x{e9}]*","a\u20ac")]; X+=[("\\x{e9}","\u00e9")]
def pat():
    h,hs=c(H);a,as_=c(X);m,ms=c(M);b,bs=c(X);t,ts=c(T);k=R.random()
    body=a+m+b
    if k<.12: body="("+body+")"
    if k>.9: return "%s|%s%s%s"%("^"+c(X)[0]+m,h.replace("^","(?!)").replace("\\A","(?!)") if 0 else c(["x","\\s","-"])+a,m,b+t),"x",as_,ms,bs,ts
    return h+body+t,hs,as_,ms,bs,ts
doc=open(W+"docs/spec/tuning.md",encoding="utf8").read(); src=open(W+"src/ir/dfa.c",encoding="utf8").read(); csv="".join("%d,ab%d,\"x y\",foo-%d\n"%(i,i*7,i%9) for i in range(9000))
def texts(hs,a,m,b,t,n):
    r=lambda u:((u or "q")*(n//len(u or "q")+1))[:n]
    yield "ord-doc",(doc*2)[:n]; yield "ord-src",src[:n]; yield "ord-csv",csv[:n]
    yield "dense",r(hs+a+m+b+t); yield "dense3",r(hs+a+m*3+b+t+" "); yield "one-long",hs+a+r(m)+b+t; yield "lines",r(hs+a+m*20+b+t+"\n")
    yield "no-mid",r(m); yield "no-head",r(hs); yield "no-headmid",r(hs+a+m); yield "no-tailless",hs+a+r(m); yield "no-a",r(m+b+t); yield "no-b",r(hs+a+m+b[:1]) ; yield "no-tail",r(m+t); yield "no-last",r(hs+a+b[-1:]+m+";")
    yield "far",r(m)+hs+a+m+b+t; yield "end-b",r(b); yield "end-mb",r(b+m); yield "letters",r("ab")
lim={"none":3.35,"one":8.87,"long":7.59,"short":3.16,"ord":1.21} if ENC=="byte" else {"none":3.19,"one":5.62,"long":5.10,"short":2.96,"ord":1.17}
seen=set(); got=0; top=collections.defaultdict(list); f=open(OUT,"w"); i=0; bad=0
while got<N:
    p,*tx=pat(); 
    if p in seen: continue
    seen.add(p); i+=1; d=tempfile.mkdtemp(prefix="pr.",dir=os.environ["TMPDIR"]); os.mkdir(d+"/o"); src2=[]
    for b,o in(("old",d+"/o/rx.c"),("new",d+"/rx.c")):
        q=subprocess.run([B+"/"+b,"-p","rx","--features","all","-fno-comments","-e",ENC,"-o",o,"--pattern",p],capture_output=True); src2.append(open(o,encoding="latin1").read() if q.returncode==0 else "")
    if not src2[1] or src2[0]==src2[1]: continue
    s=dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"',src2[1])); st="/".join(s.get(k,"-") for k in("ENGINE","DFA_SCAN","REQ_WHY","REQ_RUN","DFA_MATCH"))
    s0=dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"',src2[0])); 
    if s0.get("DFA_SCAN")==s.get("DFA_SCAN"): continue
    got+=1
    if got%PART[1]!=PART[0]: continue
    arms=[("new",d)]
    for arm,w in arms:
        subprocess.run(["sh","-c",SH,"sh",w,A],check=True); res={}
        for n in(4096,65536):
            for nm,t in texts(*tx,n):
                open(d+"/t","w",newline="",encoding="utf8" if ENC=="utf8" else "latin1",errors="replace").write(t)
                x=re.search(r"n (\d+) matches (\d+) before (\d+) after (\d+)( DIFF\w+)?\nended before (-?\d+) after (-?\d+)",subprocess.run(["timeout","30",w+"/cmp","file",d+"/t"],capture_output=True,text=True).stdout)
                if not x: res[nm,n]=None; continue
                z,k,a,b=int(x[1]),int(x[2]),int(x[3]),int(x[4]); bad+=bool(x[5])
                kd="gave-up:%s,%s"%(x[6],x[7]) if x[6]!="0" or x[7]!="0" else "ord" if nm[:3]=="ord" else "none" if not k else "one" if z>200*k else "long" if z>=40*k else "short"
                res[nm,n]=(b/max(1,a),a,b,k,kd)
        for (nm,n),r in res.items():
            if not r: f.write("VOID\t%s\t%s\t%s\n"%(arm,p,nm)); continue
            q=res.get((nm,4096)); g=r[0]/q[0] if n==65536 and q else 0
            top[arm,r[4]].append(r[0]); fl=("OVER " if r[4] in lim and r[0]>lim[r[4]]*1.25 and r[2]>400 else "")+("GROWS" if n==65536 and g>1.25 and r[0]>1.25 else "")
            f.write("%s\t%s\t%s\t%s\t%d\t%.2f\t%d->%d\t%d\t%s\t%s\n"%(fl or "-",arm,p.replace("\n","\\n"),nm,n,r[0],r[1],r[2],r[3],r[4],st))
    f.flush()
print("PRICE COMPLETE",ENC,i,"tried",got,"moved, different answers",bad)
for k,v in sorted(top.items()): print(k,len(v),"median %.2f max %.2f"%(statistics.median(v),max(v)))
