"""loss.py S EVIDENCE_OF_caretarch DIR -- the patterns price.py put over 1.05: for each, on its worst text at 8 KiB, instructions against today's artifact of
(1) the built one, (2) the same with the floor kept in memory over the forward loop (a volatile local: the same value, one variable changed),
and the assembly of the three, kept in DIR."""
import os,re,subprocess,sys
S,A,DIR=sys.argv[1:4]
def run(a): return subprocess.run(a,capture_output=True,text=True,errors="replace")
rows=[]
for e in("byte","utf8"):
    for l in open(S+"/price_%s.tsv"%e,encoding="latin1"):
        x=l.rstrip("\n").split("\t")
        if l[0]!="#" and max(float(x[1]),float(x[3]))>1.05: rows.append((e,x[-1],x[-2]))
def cnt(o,k="before"):
    m=re.search(k+r".*?(\d+) after (\d+)",o); return int(m[1]),int(m[2])
for i,(e,p,t) in enumerate(rows):
    d="%s/%02d"%(DIR,i); os.makedirs(d+"/o",exist_ok=True); os.makedirs(d+"/v",exist_ok=True)
    for b,o in(("none",d+"/o/rx.c"),("new",d+"/rx.c")):
        subprocess.run([S+"/bin/"+b,"-p","rx","--features","all","-fno-comments","-e",e,"-o",o,"--pattern",p.encode("latin1")],capture_output=True)
    c=open(d+"/rx.c",encoding="latin1").read(); L="    search_from = handoff_position;\n"
    assert c.count(L)==1; q="    size_t scan_position = handoff_position;\n"
    v=c.replace(L,"    search_from = floor_in_memory;\n"); assert v.count(q)==1; v=v.replace(q,"    volatile size_t floor_in_memory = handoff_position;\n"+q)
    os.system("cp %s/rx.h %s/v/rx.h"%(d,d)); open(d+"/v/rx.c","w",encoding="latin1").write(v)
    out=[]
    for sub in(".","v"):
        r=run(["sh","-c",'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && gcc -O2 -w -I. -c "$3"/rx.c -o m.o && gcc -O2 -w -I. -S "$3"/rx.c -o "$3"/m.s && gcc -O2 -w -Io -S o/rx.c -o o/m.s && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" o.o m.o -o cmp',"sh",d,A+"/two_drv.c",sub])
        if r.returncode: print(p,r.stderr[-200:]); continue
        u,s=t.split(" "); g=run([d+"/cmp","find","-",u,s,"8192"]).stdout; a,b=cnt(g); out.append(b/a)
    print("%02d %s built x%.3f, floor in memory over the loop x%.3f  %s"%(i,e,*out,p[:80]),flush=True)
