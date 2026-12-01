import subprocess,re,sys,os
S="/var/tmp/pcrec-pcrec/scratch/mincensus"
P="/home/pcrec/projects/pcrec/worktrees/mincensus/build/pcrec"
rows=[l.rstrip("\n").split("\t") for l in open(S+"/census_b.tsv")][1:]
rows=sorted(rows,key=lambda r:-float(r[7]))
def phase(sym,dso):
    if "[k]" in dso or sym.startswith("0xffff"): return "kernel(page-fault/alloc)"
    s=sym
    if s in("pcrec_minimize_dfa","refine_by","state_sig") : return "minimization"
    if s in("make_state","dhash","cont_push","pcrec_build_dfa","wdrain","wclose","intern","clo_open","lctx_find"): return "subset-construction"
    if s.startswith("nfa_") or s in("pcrec_cls_bits","nst") or s.startswith("frag_"): return "nfa-build"
    if s.startswith("pcrec_find_") or s.startswith("pcrec_req_") or s.startswith("rn_") or s.startswith("rr_") or "popcount" in s or s.startswith("cc_") or s.startswith("kn_") or s.startswith("pcrec_ast_visit") or s=="pcrec_mf_gate_check" or s.startswith("pcrec_mf_kit"): return "facts/kit-planning"
    if s in("anf_list","vars_assign","altcls_walk","pcrec_spine_flatten","pcrec_clskit_partition") : return "parse/opt-passes"
    if s.startswith("pcrec_sb_") or "printf" in s or "strstr" in s or "strlen" in s or s.startswith("emit_") or s.startswith("vm_"): return "emission"
    if "mem" in s or "str" in s: return "libc(mem*)"
    return "other:"+s
out=open(S+"/phase_top30.tsv","w")
seen=set();n=0
for r in rows:
    pop,enc,feat,flags,eng,lad,rc,cpu,pat=r
    key=(pat,feat,flags,eng,enc)
    if key in seen: continue
    seen.add(key)
    if "\\x" in pat and "\\\\x" not in pat: continue
    n+=1
    if n>30: break
    p=pat.replace("\\\\","\\")
    a=[P,"-p","rx","-e",enc]
    if feat!="-": a+=["--features",feat]
    if "i" in flags: a.append("-i")
    if "u" in flags: a.append("--ucp")
    if eng!="-": a.append("--engine="+eng)
    a+=["-o","-","--pattern",p]
    d=S+"/pp.data"
    subprocess.run(["perf","record","-q","-F","1000","-o",d,"--"]+a,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    rep=subprocess.run(["perf","report","-i",d,"--no-children","--stdio","-g","none","--sort","dso,sym"],capture_output=True,text=True).stdout
    ph={}
    for l in rep.splitlines():
        m=re.match(r"\s*([\d.]+)%\s+(\S+)\s+\[(.)\]\s+(\S+)",l)
        if not m: continue
        pc=float(m.group(1)); dso=m.group(2); k=m.group(3); sym=m.group(4)
        f=phase(sym,"[k]" if k=="k" else dso)
        ph[f]=ph.get(f,0)+pc
    top=sorted(ph.items(),key=lambda x:-x[1])[:3]
    out.write("%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n"%(cpu,enc,feat,eng,lad,rc,"; ".join("%s %.0f%%"%t for t in top),pat[:90]))
    out.flush()
