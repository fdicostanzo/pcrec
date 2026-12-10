import subprocess,resource,sys,os,time
P="/home/pcrec/projects/pcrec/worktrees/mincensus/build/pcrec"
S="/var/tmp/pcrec-pcrec/scratch/mincensus"
def run(pat,enc=None,extra=()):
    cmd=["timeout","60",P,"-p","rx","--emit-main","-o","-",*extra,"--pattern",pat]
    if enc: cmd+=["-e",enc]
    r0=resource.getrusage(resource.RUSAGE_CHILDREN)
    p=subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    r1=resource.getrusage(resource.RUSAGE_CHILDREN)
    return (r1.ru_utime-r0.ru_utime)+(r1.ru_stime-r0.ru_stime),p.returncode
fams={
 "altrep_ab":lambda n:"(?:a|b){1,%d}"%n,
 "class_rep":lambda n:"[ab]{%d}"%n,
 "a_n_b":lambda n:"a{%d}b"%n,
 "a_n_m_b":lambda n:"a{%d,%d}b"%(n,2*n),
 "nested_count":lambda n:"(?:(?:a{%d}){2}){2}"%n,
 "nested_alt_count":lambda n:"(?:(?:a|b){%d}c){2}"%n,
 "cap_alt_count":lambda n:"((a)|ab){%d}c"%n,
 "lit_alt":lambda n:"|".join("w%dx"%i for i in range(n)),
 "lit_alt_grp":lambda n:"(?:"+"|".join("word%d"%i for i in range(n))+")z",
 "wide_class_utf8":lambda n:"[^\\p{L}]{2,%d}"%n,
 "uni_class_rep":lambda n:"\\p{L}{%d}"%n,
 "deep_nest":lambda n:"("*n+"a"+")"*n,
 "deep_nest_nc":lambda n:"(?:"*n+"a"+")"*n,
 "deep_alt_nest":lambda n:"(?:a|"*n+"b"+")"*n,
 "lookbehind_long":lambda n:"(?<=%s)x"%("a"*n),
 "lookbehind_alt":lambda n:"(?<=%s)x"%("|".join("ab%d"%i for i in range(n))),
 "long_literal":lambda n:"a"*n,
 "dotstar_chain":lambda n:".*a"*n,
 "star_chain":lambda n:"a*b"*n,
}
EXTRA={'lookbehind_long':('--features','lookaround'),'lookbehind_alt':('--features','lookaround'),'wide_class_utf8':('--max-emit-bytes=100000000',),'uni_class_rep':('--max-emit-bytes=100000000',)}
sizes=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else [64,128,256,512,1024,2048,4096,8192,16384]
sel=sys.argv[1].split(",") if len(sys.argv)>1 and sys.argv[1]!="all" else list(fams)
for f in sel:
    enc="utf8" if ("utf8" in f or "uni" in f) else None
    prev=None
    for n in sizes:
        pt=fams[f](n)
        if len(pt)>120000: break
        t,rc=run(pt,enc,EXTRA.get(f,()))
        e=(t/prev) if prev and prev>0.005 else 0
        print("%s\t%s\t%d\t%.3f\t%d\tx%.2f"%(f,enc or "byte",n,t,rc,e),flush=True)
        prev=t
        if t>20: break
