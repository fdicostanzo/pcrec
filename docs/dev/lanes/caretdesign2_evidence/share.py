"""share.py OLD NEW -- find-all instructions, today against the trial, as the share of the text that lies inside matches grows: short matches and long ones."""
import subprocess,re,os,sys,tempfile
S=os.environ["TMPDIR"]; A="/home/pcrec/projects/pcrec/worktrees/caretdesign2/docs/dev/lanes/caretarch_evidence"; old,new=sys.argv[1:3]
def build(p):
    d=tempfile.mkdtemp(dir=S); os.mkdir(d+"/o")
    for c,o in((old,d+"/o/rx.c"),(new,d+"/rx.c")): subprocess.run([c,"-p","rx","--features","all","-fno-comments","-o",o,"--pattern",p],check=True)
    subprocess.run(["sh","-c",'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" rx.c o.o -o cmp',"sh",d,A+"/two_drv.c"],check=True); return d
fill=b"The quick brown dog. "
for p,m in ((r"(?:^|,)[^,\n.]*;",(b",ab;",b","+b"field "*13+b";")),(r"(?:^|\s)#\w+",(b" #tag",b" #"+b"longtagname"*7)),(r"(?:^|\|)\d+",(b"|42",b"|"+b"1234567890"*8)),(r"(?:^|\s)foo(?:\s|$)",(b" foo ",))):
    d=build(p)
    for u in m:
        out=[]
        for pct in (0,1,5,10,25,50,75,100):
            t=b""; hit=0; f=0
            while len(t)<131072:
                if hit*100<pct*(len(t)+1): t+=u; hit+=len(u)
                else: t+=fill
            open(d+"/t","wb").write(t); r=subprocess.run([d+"/cmp","file",d+"/t"],capture_output=True,text=True).stdout; x=re.search(r"before (\d+) after (\d+)",r); out.append("%d%%:%.2f"%(pct,int(x[2])/int(x[1])))
        print("%-28s match of %3d bytes "%(p,len(u))," ".join(out))
