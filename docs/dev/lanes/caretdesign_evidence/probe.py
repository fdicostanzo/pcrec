"""probe.py OLD NEW -- (1) look-behind and other patterns WITHOUT `^`: today's ordinary scan against the entry floor on a text whose only hit is at the end; (2) of the moved patterns, how many forward machines have a seed table constant over real characters."""
import subprocess,re,os,sys,tempfile
S="/var/tmp/pcrec-pcrec/scratch/caretdesign"; A="/home/pcrec/projects/pcrec/worktrees/caretdesign/docs/dev/lanes/caretarch_evidence"
old,new=sys.argv[1:3]
def cost(p,t,enc="byte"):
    d=tempfile.mkdtemp(dir=S); os.mkdir(d+"/o")
    for c,o in((old,d+"/o/rx.c"),(new,d+"/rx.c")): subprocess.run([c,"-p","rx","--features","all","-fno-comments","-e",enc,"-o",o,"--pattern",p],check=True)
    subprocess.run(["sh","-c",'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" rx.c o.o -o cmp',"sh",d,A+"/two_drv.c"],check=True)
    open(d+"/t","wb").write(t); r=subprocess.run(["timeout","60",d+"/cmp","file",d+"/t"],capture_output=True,text=True).stdout.split("\n")[0]; m=re.search(r"matches (\d+) before (\d+) after (\d+)",r)
    c=open(d+"/o/rx.c").read(); return m.groups(), re.search(r'RX_DFA_START "(\S+)"',c)[1], re.search(r'RX_REQ_HANDOFF "(\S+)"',c)[1]
F=b"d ab c; "*32768
for p,g in ((r"(?<=key=)[a-z]+[^#]*d(?:$|\b)",b"key=ad"),(r"\bkey=[a-z]+[^#]*d\b",b"key=ad"),(r"\s?foo[^#]*;",b" foo;"),(r"[a-z]?error: [^#]*;",b"error: x;"),(r"\d{4}-\d\d[^#]*z",b"2026-12z")):
    print(p,cost(p,F+g), "utf8", cost(p,F+g,"utf8")[0])
