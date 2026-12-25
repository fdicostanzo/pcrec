"""census.py A_BIN B_BIN OUT ARM...  -- corpus patterns whose C differs between two compilers. ARM: byte, vm, utf8, utf8vm, u8flat, u8flatvm; +X adds an option on both sides, A:X / B:X on one"""
import sys, subprocess, re, os, pickle, pathlib
from multiprocessing.pool import ThreadPool
W="/home/pcrec/projects/pcrec/worktrees/pairfix"; S="/var/tmp/pcrec-pcrec/scratch/pairland"
sys.dont_write_bytecode=True; sys.path.insert(0, W+"/scripts")
import emit_sweep as E
A,B,out=sys.argv[1:4]
pk=S+"/patterns.pickle"
if not os.path.exists(pk):
    P=E.enumerate_corpus(B, W, 30); P=P[0] if isinstance(P,tuple) else P
    P=E.distinct_patterns(P); pickle.dump(P,open(pk,"wb"))
P=pickle.load(open(pk,"rb"))
U=["-e","utf8","-I",S,"--analysis","u8flat"]
M={"byte":["-e","byte"],"vm":["-e","byte","--engine=vm"],"utf8":["-e","utf8"],"utf8vm":["-e","utf8","--engine=vm"],"u8flat":U,"u8flatvm":U+["--engine=vm"]}
strip=lambda c: re.sub(rb'(?m)^.*(?:FINDINGS|findings|_ABI).*$|^.*abi.*$',b'',c)
def cc(b,p,a):
    r=subprocess.run([b,"-p","rx","--features","all"]+a+["-o","-",b"--pattern",p],capture_output=True); return r.returncode, r.stdout if r.returncode==0 else re.sub(rb"0x\w+",b"",r.stderr)
if __name__=="__main__":
  o=open(out,"w")
  for arm in sys.argv[4:]:
    t=arm.split("+"); base=M[t[0]]; aa=[];bb=[]
    for x in t[1:]:
        if x.startswith("A:"): aa.append(x[2:])
        elif x.startswith("B:"): bb.append(x[2:])
        else: aa.append(x); bb.append(x)
    def one(p):
        a=cc(A,p,base+aa); b=cc(B,p,base+bb); return p,a,b,(a[0]!=b[0] or strip(a[1])!=strip(b[1]))
    ok=0;mv=[]
    with ThreadPool(3) as T:
        for p,a,b,d in T.imap(one,P,16):
            ok+= a[0]==0
            if d: mv.append((p,a[0],b[0]))
    print("%s: %d patterns, %d compile, %d move, %d change refusal"%(arm,len(P),ok,len(mv),sum(a!=b for _,a,b in mv)),flush=True)
    for p,a,b in mv: o.write("%s\t%s\t%d\t%d\n"%(arm,p.decode("latin-1").encode("unicode_escape").decode(),a,b))
