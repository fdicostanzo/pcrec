"""movers.py ENC OUT BASE V1 [V2..] -- every corpus and realistic pattern compiled with each compiler; one line per pattern whose C differs from BASE's."""
import sys, subprocess, os, collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/home/pcrec/projects/pcrec/worktrees/caretdesign/docs/dev/lanes/reread_evidence"); import census, re
enc, out, *cc = sys.argv[1:]
def e(c, p):
    import tempfile
    d=tempfile.mkdtemp(dir="/var/tmp/pcrec-pcrec/scratch/caretdesign/mv"); o=d+"/rx.c"
    r = subprocess.run(["timeout","30",c,"-p","rx","--features","all","-fno-comments","-e",enc,"-o",o,"--pattern",p.encode("latin1")],capture_output=True)
    return (r.returncode, open(o,'rb').read() if r.returncode==0 else b'')
def one(a):
    p,tag=a; b=e(cc[0],p)
    if b[0]: return None
    s=dict(re.findall(rb'#define RX_(\w+) "([^"\n]*)"',b[1])); r=[e(c,p) for c in cc[1:]]
    return p,tag,[ "same" if x==b else "moved" for x in r],b"/".join(s.get(k,b"-") for k in (b"ENGINE",b"DFA_SCAN",b"DFA_PREFILTER",b"REQ_HANDOFF",b"DFA_START",b"COMPOUND")).decode()
pop=census.population(None); t=collections.Counter(); n=0
with open(out,"w",encoding="latin1") as f, ThreadPoolExecutor(3) as ex:
    for r in ex.map(one,pop):
        if not r: continue
        n+=1; p,tag,mv,st=r; t[tuple(mv),st.split("/")[0]+"/"+st.split("/")[2]]+=1
        if "moved" in mv: f.write("\t".join(["ordinary",*mv,tag,st,p])+"\n")
print(enc,len(pop),"patterns",n,"compiled",dict(t))
