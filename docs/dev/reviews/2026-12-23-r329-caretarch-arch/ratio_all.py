import sys,os,re,random,subprocess,tempfile
R="/var/tmp/pcrec-pcrec/scratch/crit-caretarch"; sys.path.insert(0,R+"/T/docs/dev/lanes/reread_evidence"); import census
E=R+"/subject/evidence"; T,N=R+"/T/build/pcrec",R+"/"+sys.argv[2]+"/build/pcrec"
rows=[l.rstrip("\n").split("\t") for l in open(E+"/results/two_byte.txt")]
pats=[r[-1] for r in rows if r[0]=="same" and r[1]==sys.argv[1]]
def run(a,t=60):
    try: return subprocess.run(a,capture_output=True,text=True,timeout=t,errors="replace").stdout
    except subprocess.TimeoutExpired: return ""
def num(o):
    m=re.search(r"before (\d+) after (\d+)",o); return (int(m[1]),int(m[2])) if m else None
for p in pats:
    d=tempfile.mkdtemp(prefix="g."); os.mkdir(d+"/o"); cs=[]
    for cc,o in ((T,d+"/o/rx.c"),(N,d+"/rx.c")):
        subprocess.run([cc,"-p","rx","--features","all","-fno-comments","-o",o,"--pattern",p.encode("latin1")],capture_output=True,timeout=60)
        cs.append(open(o,encoding="latin1").read())
    b=subprocess.run(["sh","-c",'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" rx.c o.o -o cmp',"sh",d,E+"/two_drv.c"],capture_output=True)
    if b.returncode: print("NOBUILD",p,flush=True); continue
    ts={t[1:] for c in cs for t in census.texts(p,c,random.Random(p))[0]}
    ts={(a if isinstance(a,bytes) else bytes(a), u if isinstance(u,bytes) else bytes(u)) for a,u in ts if u}
    ts|={(u,b"") for a,u in list(ts)}|{(a[:3]+b"\n",b"") for a,u in list(ts)}|{(a[:2]+b" ",u) for a,u in list(ts)}
    top=(0,None); cost=(0,0)
    for u,x in sorted(ts):
        if not u: continue
        h=lambda q:q.hex() or "-"
        a=num(run([d+"/cmp","find","-",h(u),h(x),"8192"],20))
        if not a: continue
        r=a[1]/max(1,a[0])
        if a[0]>20000: top=max(top,(r,(h(u),h(x)),a),key=lambda z:z[0])
        cost=max(cost,(max(a),r))
    e=""
    if top[1]: e=str([round(b/a,2) for a,b in (num(run([d+"/cmp","find","-",*top[1],str(n)],60)) for n in (16384,65536,262144))])
    print("%.2f\tcostliest-text %.2f\t%s %s\t%s"%(top[0],cost[1],top[1:],e,p),flush=True)
print("# END",len(pats))
