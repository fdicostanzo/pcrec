f='/var/tmp/pcrec-pcrec/scratch/caprep/borrow.5ac2fdba/src/gen/emit_dfa.c'
t=open(f).read()
def r(a,b):
    global t
    assert t.count(a)==1,(a[:50],t.count(a));t=t.replace(a,b)
r('    if (kc >= 0) {\n        pcrec_sb_printf(c, "%s%s_%s_state %s = %d;\\n"','    if (kc >= 0 && !getenv("PROTO_BOTH")) {\n        pcrec_sb_printf(c, "%s%s_%s_state %s = %d;\\n"')
r('getenv("PROTO_OFF") || proto_landing_cell(f, true) < 0) pcrec','getenv("PROTO_BOTH") || getenv("PROTO_OFF") || proto_landing_cell(f, true) < 0) pcrec')
i=t.index('static void seed_init_line(StrBuf *c, const DfaForm *f, const char *table');j=t.index('\n}\n',i)
t=t[:j]+'\n    if (kc >= 0) pcrec_sb_printf(c, "%sif (%s != %d) __builtin_trap();\\n", f->dir->ind, f->dir->statev, kc);'+t[j:]
r('    if (kc >= 0) {\n        pcrec_sb_printf(c, "%s        %s = %d;\\n", ind, f->dir->statev, kc);','    if (kc >= 0 && getenv("PROTO_BOTH")) {\n        pf_emit_ofs_reseed(c, f, dfa_fragf(cx, "%s        ", ind));\n        pcrec_sb_printf(c, "%s        if (%s != %d) __builtin_trap();\\n", ind, f->dir->statev, kc + (getenv("PROTO_PLANT") != NULL));\n    } else if (kc >= 0) {\n        pcrec_sb_printf(c, "%s        %s = %d;\\n", ind, f->dir->statev, kc);')
open(f,'w').write(t)
