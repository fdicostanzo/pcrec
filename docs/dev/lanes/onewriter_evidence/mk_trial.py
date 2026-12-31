"""makes trial.diff from src/gen/emit_dfa.c and ow.inc.   mk_trial.py SCRATCH   (SCRATCH/ed/ exists)"""
import os,sys
H=os.path.dirname(os.path.abspath(__file__)); S=sys.argv[1]
t=open(H+'/../../../../src/gen/emit_dfa.c').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(a,t.count(a)); t=t.replace(a,b)
sub("/* Emits the ENG_ATTEMPT engine's whole search function `fn`", open(H+'/ow.inc').read()+"\n/* Emits the ENG_ATTEMPT engine's whole search function `fn`")
sub("    const char *first = attempt_entry(cx, fn, ent);\n\n    pcrec_sb_cmt_open", """    StrBuf ow_b = pcrec_sb_scratch(&cx->arena), ow_s = pcrec_sb_scratch(&cx->arena), ow_defs = pcrec_sb_scratch(&cx->arena);
    const char *ow_f = getenv("OW_FORM");
    Ow ow = { .cx = cx, .d = d, .p = p, .defs = &ow_defs, .b = &ow_b, .form = ow_f ? *ow_f : 0 };
    if (ow.form) {
        const bool g = pcrec_dfa_needs_gseed(d);
        for (int i = 0; i < d->n; i++) ow_state(&ow, i, upc_of_newline(d));
        ow.b = &ow_s;
        if (ow.form != 'L') ow_start(&ow, pcrec_dfa_needs_seed(d), g, g && pcrec_dfa_gseed_varies(d));
        if (ow_defs.len) pcrec_sb_puts(c, ow_defs.p);
    }
    const bool ow_nt = ow.form && ow.form != 'L';
    const char *first = attempt_entry(cx, fn, ent);

    pcrec_sb_cmt_open""")
sub("    for (int i = 0; i < d->n; i++) {\n        pcrec_sb_printf(c, \"    static const void *const %s_targets_%d[%d] = { \",","    for (int i = 0; i < (ow_nt ? 0 : d->n); i++) {\n        pcrec_sb_printf(c, \"    static const void *const %s_targets_%d[%d] = { \",")
sub("    if (seed) {\n        pcrec_sb_printf(c, \"    static const void","    if (seed && !ow_nt) {\n        pcrec_sb_printf(c, \"    static const void")
sub("    if (gtbl) {\n        pcrec_sb_printf(c, \"    static const void","    if (gtbl && !ow_nt) {\n        pcrec_sb_printf(c, \"    static const void")
sub("    if (gseed) {\n        pcrec_sb_puts(c, \"        goto *((start == 0) ? \");","    if (ow_nt) { if (ow_s.len) pcrec_sb_puts(c, ow_s.p); }\n    else if (gseed) {\n        pcrec_sb_puts(c, \"        goto *((start == 0) ? \");")
sub("    for (int i = 0; i < d->n; i++) {\n        const DState *st = &d->st[i];\n        /* labels marked unused: EOL","    if (ow.form) pcrec_sb_puts(c, ow_b.p);\n    for (int i = 0; i < (ow.form ? 0 : d->n); i++) {\n        const DState *st = &d->st[i];\n        /* labels marked unused: EOL")
# where only one start can match there is no loop over starts: gcc unrolls a loop of one round and spends 74 s on 1,001 states
sub("""    pcrec_sb_printf(c, "    for (start = %s; start <= start_max; start++) {\\n", first);
""","""    const bool ow_one = ow_nt && a_bot;
    if (ow_one) pcrec_sb_printf(c, "    start = %s;\\n    if (start <= start_max) do {\\n", first);
    else pcrec_sb_printf(c, "    for (start = %s; start <= start_max; start++) {\\n", first);
""")
sub("""    emit_search_success(cx, c, "start", "last_accept_position", "            ");
    pcrec_sb_puts(c, "        }\\n"
               "    }\\n"
               "    return 0;\\n"
               "}\\n");""","""    emit_search_success(cx, c, "start", "last_accept_position", "            ");
    pcrec_sb_puts(c, ow_one ? "        }\\n    } while (0);\\n    return 0;\\n}\\n" : "        }\\n"
               "    }\\n"
               "    return 0;\\n"
               "}\\n");""")
open(S+'/ed/new_emit_dfa.c','w').write(t)
import difflib
a=open(H+'/../../../../src/gen/emit_dfa.c').read().splitlines(1); b=t.splitlines(1)
open(H+'/trial.diff','w').writelines(difflib.unified_diff(a,b,'a/src/gen/emit_dfa.c','b/src/gen/emit_dfa.c'))
