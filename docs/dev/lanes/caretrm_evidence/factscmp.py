"""factscmp.py BASE NEW POP -- how --emit-facts=byte moved over POP (hex patterns, bytecmp.py): not at all, only never_matches used no->yes, or OTHER."""
import subprocess,sys,collections
b,n,pop=sys.argv[1:4]; c=collections.Counter()
for l in open(pop):
    p=bytes.fromhex(l.strip())
    if not p or b"\0" in p: continue
    r=[subprocess.run([x,"--features","all","--emit-facts=byte","--pattern",p],capture_output=True) for x in (b,n)]
    if r[0].stdout==r[1].stdout and r[0].returncode==r[1].returncode: c["same"]+=1; continue
    d=[(x,y) for x,y in zip(r[0].stdout.split(b"\n"),r[1].stdout.split(b"\n")) if x!=y]
    ok=all(x.split(b"\t")[1]==b"never_matches" and x.split(b"\t")[4:6]==[b"derived",b"no"] and y==x.replace(b"\tderived\tno\t",b"\tderived\tyes\t") for x,y in d)
    c["only never_matches used no->yes" if ok else "OTHER"]+=1
print(dict(c))
