"""rerun_patch.py TREE -- for a SCRATCH copy that has feature_patch.py, r332_fixes.patch and floor2_patch.py: a moved pattern that passes a limit ENDS THE RUN, and
`compile_fitted` runs the whole compile again with the scan choice denied (the shape K244 gave the --tune positions). Replaces the in-ladder restart."""
import sys, re
F = sys.argv[1] + "/src/core/compile.c"; s = open(F).read()
def sub(a, b):
    global s; assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
sub("typedef enum { RUN_REFUSED, RUN_OVER_BYTES, RUN_BROKEN } RunEnd;", "typedef enum { RUN_REFUSED, RUN_OVER_BYTES, RUN_BROKEN, RUN_ONE_PASS_OVER } RunEnd;")
sub("    RunEnd end;     /* out: read only where the run returned nonzero */", "    bool   one_pass_denied;   /* in: an earlier run's one-pass machines passed a limit */\n    RunEnd end;     /* out: read only where the run returned nonzero */")
sub("    volatile bool caret_deny = false;\n    const uint64_t caret_flags = defo.flags; const PcrecXSet caret_xdeny = xdeny;", "    const bool caret_deny = this_run->one_pass_denied;")
i = s.index("                caret_deny = true;\n"); j = s.index("                continue;\n", i)
s = s[:i] + ("                if (caret_env(\"CARET_TRACE\", '1')) fprintf(stderr, \"CARETRUNG %s\\n\", rung->name);\n                this_run->end = RUN_ONE_PASS_OVER;\n"
             "                job_cleanup(&cx);\n                pcrec_dfa_memo_free(&dmemo);\n                return -1;\n") + s[j + len("                continue;\n"):]
# the first two rows' place: a hybrid's size limit is answered before the size term may choose a smaller factor
sub("            bool to_ladder = false;\n            if (cx.size_stopped &&", "            bool to_ladder = false;\n            if (!cx.caret_moved && cx.size_stopped &&")
sub("    pcrec_options other;\n    pcrec_default_options(&other);", "    if (rc != 0 && run.end == RUN_ONE_PASS_OVER) {\n        if (err) { err->msg[0] = 0; err->pos = 0; err->input = PCREC_ERR_INPUT_PATTERN; }\n        run.one_pass_denied = true;\n        rc = compile_driver(pattern, opt, out, err, ir_out, defs, compose,\n                            facts_hook, facts_ud, emit_in, describe_ncap, &run);\n    }\n    pcrec_options other;\n    pcrec_default_options(&other);")
open(F, "w").write(s)
