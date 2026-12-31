import re,sys
b=sys.argv[1]
def sub(f,pairs):
    t=open(f).read()
    for o,n,c in pairs:
        assert t.count(o)>=1,(f,o); t=t.replace(o,n) if c==0 else t.replace(o,n,c)
    open(f,'w').write(t)
sub(b+'/src/core/limits.h',[('#ifndef PCREC_SIZE_TERM_THRESHOLD\n','long long crit_env(const char *n, long long d);\n#ifndef PCREC_SIZE_TERM_THRESHOLD\n',1)])
sub(b+'/src/core/limits.c',[
 ('/* `pcrec_limit_value` (internal.h): row `id`\'s value for this compile. */',
  '#include <stdlib.h>\nlong long crit_env(const char *n, long long d) { const char *e = getenv(n); return e ? atoll(e) : d; }\n',1),
 ('    return r->builtin;\n','    { char k[96]; snprintf(k, sizeof k, "L_%s", limit_name[id]); return (uint64_t)crit_env(k, (long long)r->builtin); }\n',1)])
t=open(b+'/src/gen/emit_vm.c').read()
out=[]
for l in t.split('\n'):
    if 'PCREC_MAX_VM_NODES' in l and not l.lstrip().startswith(('*','/*')): 
        l=re.sub(r'\bPCREC_MAX_VM_NODES\b(?! \*/|`)','crit_env("L_NODES",PCREC_MAX_VM_NODES)',l) if '/*' not in l else l
    if 'PCREC_MAX_VM_REPLICATION_PRODUCT' in l and 'total' in l: l=l.replace('PCREC_MAX_VM_REPLICATION_PRODUCT','crit_env("L_NODES",PCREC_MAX_VM_NODES)')
    out.append(l)
open(b+'/src/gen/emit_vm.c','w').write('\n'.join(out))
sub(b+'/src/core/compile.c',[
 ('(unsigned long long)nodes, PCREC_MAX_VM_NODES)','(unsigned long long)nodes, (unsigned long long)crit_env("L_NODES",PCREC_MAX_VM_NODES))',1),
 ('(long long)PCREC_SIZE_TERM_THRESHOLD;','crit_env("L_THR",(long long)PCREC_SIZE_TERM_THRESHOLD);',1),
 ('            const FitRung *rung = fit_walk(&fs, labels);\n','            const FitRung *rung = fit_walk(&fs, labels);\n            if (getenv("CT")) fprintf(stderr, "CT row=%s labels=%u waits=%d phase=%d k=%d stopped=%d nodes=%d pf=%d chosen=%d bytes=%llu/%llu dd=%d\\n", rung->name, labels, (int)(rung->act == FIT_REFUSE ? 0 : fit_walk(&(FitSel){ .cx=&cx,.flags=defo.flags,.xdeny=xdeny,.collapse_reason=collapse_reason,.size_drop_rung=size_drop_rung,.dfa_disabled=dfa_disabled,.dial_spent=true,.st_phase=st_phase,.comp_assembled=cx.comp_assembled }, labels) != rung), (int)st_phase, (int)defo.unroll_k, (int)cx.size_stopped, (int)cx.size_stopped_nodes, cx.job ? (int)cx.job->fit.prefilter : -1, cx.job ? (int)cx.job->fit.chosen : -1, cx.size_cap_bytes, cx.size_cap_limit, (int)dfa_disabled);\n',1),
 ('    pcrec_options other;\n    pcrec_default_options(&other);\n','    if (getenv("CT")) fprintf(stderr, "CT run first rc=%d end=%d waits=%d part=%d\\n", rc, (int)run.end, (int)run.row_waits, emit_in && emit_in->part_role);\n    pcrec_options other;\n    pcrec_default_options(&other);\n',1),
 ('        if (!at) dial = run.end == RUN_OVER_BYTES;\n','        if (getenv("CT")) fprintf(stderr, "CT run i=%d tune=%d spent=%d rc=%d end=%d waits=%d dial=%d\\n", (int)i, other.tune, (int)run.dial_spent, rc, (int)run.end, (int)run.row_waits, (int)dial);\n        if (!at) dial = run.end == RUN_OVER_BYTES;\n',1)])
