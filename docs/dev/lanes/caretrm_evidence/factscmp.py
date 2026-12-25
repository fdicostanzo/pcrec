"""factscmp.py BASE NEW POP -- are --emit-facts=byte,utf8 and --emit-ir unchanged over POP (hex patterns, bytecmp.py)?"""
import subprocess,sys
b,n,pop=sys.argv[1:4]; P=[bytes.fromhex(l.strip()) for l in open(pop) if l.strip()]
bad=0; ok=0
for p in P:
    if b"\0" in p: continue
    for a in (["--emit-facts=byte,utf8"],["--emit-ir"]):
        r=[subprocess.run([x,"--features","all"]+a+["--pattern",p],capture_output=True,timeout=60) for x in (b,n)]
        k=[(x.returncode,x.stdout,x.stderr.replace(b.encode(),b"P").replace(n.encode(),b"P")) for x in r]
        ok+=k[0][0]==0
        if k[0]!=k[1]: bad+=1; print("MOVED",a,p) if bad<12 else None
print(len(P),"patterns",ok,"rc0 listings",bad,"moved")
