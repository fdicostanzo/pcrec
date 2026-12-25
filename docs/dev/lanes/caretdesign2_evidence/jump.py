"""jump.py OUT OLD V1 [V2..] -- patterns with `^` on some branches that hold a fixed text, on 64 KiB texts built against the backward pass: the text once at the END; a
FAILED text at the front and a good one at the end; failed texts every 1 KiB; dense. Find-all instructions, OLD and each V, and the ratio. Answers compared."""
import subprocess, sys, re, os, itertools, tempfile
from concurrent.futures import ThreadPoolExecutor
H="/home/pcrec/projects/pcrec/worktrees/caretdesign2/docs/dev/lanes"; A=H+"/caretarch_evidence"; T=tempfile.mkdtemp(dir=os.environ["TMPDIR"])
out,old,*vs=sys.argv[1:]
P=[]
heads=[("(?<=key=)",b"key="),("(?:^|\\s)foo",b" foo"),("(?:^|,)id:",b",id:"),("(?<=[ab]key=)",b"akey="),("[a-z]{0,3}key=",b"key="),("(?:^|/)\\.\\.",b"/..")]
mids=[("[a-z]+[^#]*d",b"ad",b"a#"),("[a-z]+\\d[^#]*d",b"a1d",b"ab "),("\\w+\\s[^#]*;",b"ab c;",b"ab-"),("[a-z]*[0-9][^#]*",b"a1 b",b"a "),("\\d+",b"12",b"x")]
tails=["(?:$|^)","(?:\\z|^x)",""]
for (h,ht),(m,mt,mf),t in itertools.product(heads,mids,tails):
    p=h+m+t
    if "^" not in re.sub(r"\[\^","[",p): continue
    P.append((p,ht+mt,ht+mf))
def one(a):
    i,(p,good,fail)=a; d=T+"/%d"%i; os.mkdir(d); objs=[]; st=[]
    for k,c in enumerate([old]+vs):
        os.mkdir(d+"/%d"%k); r=subprocess.run([c,"-p","rx","--features","all","-fno-comments","-o",d+"/%d/rx.c"%k,"--pattern",p],capture_output=True)
        if r.returncode: return p,None,r.stderr.decode()[:80]
        s=dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"',open(d+"/%d/rx.c"%k).read())); st.append("/".join(s.get(x,"-") for x in("ENGINE","REQ_HANDOFF","DFA_PREFILTER","DFA_START")))
    F=65536; fill={"z":b"zz ab c. ","n":b"\n","d":b"d d9"}; res=[]
    tx={}
    for n,f in fill.items():
        body=(f*F)[:F]; tx["end-"+n]=body+good; tx["front-end-"+n]=fail+body+good; b1=(f*F)[:1024]; tx["every-"+n]=(fail+b1)*64+good
    tx["dense"]=(good+b"#\n")*6000
    for k in range(1,len(vs)+1):
        e=d+"/c%d"%k; os.mkdir(e)
        b=subprocess.run(["sh","-c",'cd "$1" && gcc -O2 -w -I../0 -c ../0/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I../$3 "$2" ../$3/rx.c o.o -o cmp',"sh",e,A+"/two_drv.c",str(k)],capture_output=True,text=True)
        if b.returncode: return p,None,b.stderr[-100:]
        row={}
        for n,t in tx.items():
            open(e+"/t","wb").write(t); r=subprocess.run(["timeout","60",e+"/cmp","file",e+"/t"],capture_output=True,text=True); m=re.search(r"before (\d+) after (\d+)",r.stdout); row[n]=(int(m[1]),int(m[2]),r.returncode==1 or "DIFF" in r.stdout.upper()) if m else (0,0,r.returncode)
        res.append(row)
    return p,res,st
with open(out,"w") as f, ThreadPoolExecutor(2) as ex:
    for p,res,st in ex.map(one,enumerate(P)):
        if not res: f.write("%s\tFAIL %s\n"%(p,st)); continue
        f.write(p+"\t"+" | ".join(st)+"\n")
        for k,row in enumerate(res):
            w=max(row,key=lambda n:row[n][1]/max(1,row[n][0])); f.write("\tV%d worst %s %.2f (%d -> %d)%s  all: %s\n"%(k+1,w,row[w][1]/max(1,row[w][0]),*row[w][:2]," BAD" if any(x[2] for x in row.values()) else ""," ".join("%s=%.2f"%(n,x[1]/max(1,x[0])) for n,x in row.items())))
print(len(P),"patterns")
