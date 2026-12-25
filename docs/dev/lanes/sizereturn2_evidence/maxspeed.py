import subprocess,sys,re
P=sys.argv[1]
def run(p,t,x=()):
    r=subprocess.run([P,"-p","rx","-e","utf8","--features=all","--tune=%d"%t,"--size-cap=refuse",*x,"-o","-","--pattern",p],capture_output=True); return len(r.stdout) if r.returncode==0 else 0
def cls(k): return "["+"".join(chr(0x100+k+i*3) for i in range(1000))+"]"
one="(%s)\\1"%cls(0)
print([run(one,t) for t in range(-2,3)])
for L in range(30000,60000,50):
    f=[run(one,t,["--max-emit-bytes=%d"%L])>0 for t in range(-2,3)]
    if len(set(f))>1: print(L,f,flush=True)
for N in (47,48,49):
    p="x"*0+"("+"".join(cls(k) for k in range(N))+")\\1"
    print(N,len(p.encode()),[run(p,t,["--max-emit-bytes=9000000","--max-emit-code-bytes=9000000"]) for t in range(-2,3)],[run(p,t)>0 for t in range(-2,3)],flush=True)
