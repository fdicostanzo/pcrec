"""held_patch.py TREE -- after rev3_patch.py, scratch copy only. A one-pass run that lost only its match-here machine is not thrown away unseen: it finishes and is HELD, today's compile
runs, and the held artifact ships where today's own match-here is a search too (nothing is lost there). CARET_HELD=0: such a run always ends. A compound's part always ends."""
import sys
F = sys.argv[1] + "/src/core/compile.c"; s = open(F).read()
def sub(a, b):
    global s; assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
sub("    bool   one_pass_denied;   /* in:", "    bool   may_hold, lost_mh;   /* in: the caller can hold an artifact; out: this one has no match-here machine for a limit's sake */\n    bool   one_pass_denied;   /* in:")
sub("        cx->caret_over = true;\n        pcrec_ctx_fail(cx, 0, \"one-pass search: no match-here machine\");", "        cx->caret_over = true;\n        if (!cx->caret_hold) pcrec_ctx_fail(cx, 0, \"one-pass search: no match-here machine\");")
sub("        cx.caret_deny = caret_deny;\n", "        cx.caret_deny = caret_deny;\n        cx.caret_hold = this_run->may_hold && !caret_deny;\n")
sub("                (cx.caret_over || (rung->act", "                ((cx.caret_over && !cx.caret_hold) || (rung->act")
sub("!(rung->act == FIT_DROP_ANCHORED && caret_env(\"CARET_MH\", '0'))", "!(rung->act == FIT_DROP_ANCHORED && (cx.caret_hold || caret_env(\"CARET_MH\", '0')))")
i = s.rindex("        job_cleanup(&cx);\n"); s = s[:i] + "        this_run->lost_mh = cx.caret_moved && !caret_deny && (cx.caret_over || cx.anchored_dropped);\n" + s[i:]
sub("    if (rc != 0 && run.end == RUN_ONE_PASS_OVER) {", """    if (rc == 0 && run.lost_mh && !caret_env("CARET_MH", '0')) {
        pcrec_output held = *out;
        memset(out, 0, sizeof *out);
        CompileRun today = { .again = false, .end = RUN_REFUSED, .one_pass_denied = true };
        rc = compile_driver(pattern, opt, out, err, ir_out, defs, compose, facts_hook, facts_ud, emit_in, describe_ncap, &today);
        const bool search = rc == 0 && out->c_src && strstr(out->c_src, "_DFA_MATCH \\"search-filter\\"");
        if (caret_env("CARET_TRACE", '1')) fprintf(stderr, "CARETRUNG %s\\n", search ? "held, ships" : "held, dropped");
        if (search) { pcrec_output_free(out); *out = held; } else pcrec_output_free(&held);
        if (rc == 0) return rc;
        run = today;
    }
    if (rc != 0 && run.end == RUN_ONE_PASS_OVER) {""")
sub("!caret_env(\"CARET_PART\", '0') };", "!caret_env(\"CARET_PART\", '0') };\n    run.may_hold = out && !(emit_in && emit_in->part_role) && !ir_out && !caret_env(\"CARET_HELD\", '0');")
open(F, "w").write(s)
F = sys.argv[1] + "/src/core/internal.h"; s = open(F).read(); sub("caret_maybe, caret_over;", "caret_maybe, caret_over, caret_hold;"); open(F, "w").write(s)
