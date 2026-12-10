import subprocess,sys,collections,re
H="/home/pcrec/projects/pcrec/worktrees/u3bdplan/build/pcrec-harness"
c=collections.Counter(); ex={}
tout=0
for h in open(sys.argv[1]).read().split():
    pat=bytes.fromhex(h).decode("latin1")
    try:
        r=subprocess.run([H,"--harness=product","-p","rx","--features","all","-o","-","--pattern",pat],capture_output=True,timeout=60)
    except subprocess.TimeoutExpired:
        k="TIMEOUT"; c[k]+=1; ex.setdefault(k,pat); continue
    if r.returncode==0: k="COMPILES-NOW"
    else:
        e=r.stderr.decode("latin1").strip().splitlines()
        k=re.sub(r"\d+","N",e[0] if e else "(no stderr)")[:110]
    c[k]+=1; ex.setdefault(k,pat)
for k,n in c.most_common(): print(n,"|",k,"| e.g.",repr(ex[k]))
