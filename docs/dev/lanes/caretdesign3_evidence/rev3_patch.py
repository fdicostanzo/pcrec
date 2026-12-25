"""rev3.py TREE -- caretdesign3's trial rules, for a SCRATCH copy that has feature_patch.py, r332_fixes.patch, floor3.py (floor2_patch.py without the floor, which the base
holds), rerun_patch.py and rungs_patch.py. Never proposed code. Environment, each `0` puts revision 2 back: CARET_RUN=0 the walk is taken though the needed run is longer than a
byte (r368 F4); CARET_MH=0 the one-pass run goes on without its match-here machine (F6); CARET_PART=0 a split's part does not get the bit (F7); CARET_EARLY=0 a limit crossed
while the first NFA is built is not an end of the run (F8)."""
import sys
T = sys.argv[1]
def sub(f, a, b, n=1):
    p = T + "/src/" + f; s = open(p).read(); assert s.count(a) == n, (f, a, s.count(a)); open(p, "w").write(s.replace(a, b))
sub("core/internal.h", "    bool caret_deny, caret_moved;", "    bool caret_deny, caret_moved, caret_maybe, caret_over;")
# F4: one conjunct of the walk's table, in front of `machine`
sub("gen/lmwalk.c", "typedef struct {\n    const char *id;\n    const char *name;\n    CompPhase   phase;", """static bool lc_run(LmSt *st)
{
    return caret_env("CARET_RUN", '0') || !st->cx->caret_moved || pcrec_fact_req_whole_run_stated(st->cx)->whole_len < 2;
}
typedef struct {
    const char *id;
    const char *name;
    CompPhase   phase;""")
sub("gen/lmwalk.c", '    { "machine",       "the reverse', '    { "run-test",      "no needed run whose test the walk would drop", CC_PRE, lc_run, NULL, 0 },\n    { "machine",       "the reverse')
# F6
C = "core/compile.c"
sub(C, "    if (cx->job->adfa.overflowed) return;   /* stays `anchored_ok == false` */", """    if (cx->job->adfa.overflowed && cx->caret_moved && !cx->caret_deny && !caret_env("CARET_MH", '0')) {
        cx->caret_over = true;
        pcrec_ctx_fail(cx, 0, "one-pass search: no match-here machine");
    }
    if (cx->job->adfa.overflowed) return;   /* stays `anchored_ok == false` */""")
s = open(T + "/src/" + C).read()
a = "            if (cx.caret_moved && !caret_deny && !caret_env(\"CARET_FIT\", '0') &&\n                rung->act"; assert s.count(a) == 1
s = s.replace(a, "            if ((cx.caret_moved || cx.caret_maybe) && !caret_deny && !caret_env(\"CARET_FIT\", '0') &&\n                (cx.caret_over || (rung->act")
a = " && rung->act != FIT_DROP_ANCHORED && rung->act != FIT_DROP_PREMUL) {"; assert s.count(a) == 1
s = s.replace(a, " && !(rung->act == FIT_DROP_ANCHORED && caret_env(\"CARET_MH\", '0')) && rung->act != FIT_DROP_PREMUL))) {")
s = s.replace("CARETRUNG %s\\n\", rung->name)", "CARETRUNG %s\\n\", cx.caret_over ? \"no match-here machine\" : cx.caret_maybe ? \"before the fork\" : rung->name)")
# F8: between the bound and the fork
a = "            bool cgo = false, cg = false;\n"; assert s.count(a) == 1
s = s.replace(a, a + "            cx.caret_maybe = false;\n")
# F7
a = "    CompileRun run = { .again = false, .end = RUN_REFUSED };"; assert s.count(a) == 1
s = s.replace(a, "    CompileRun run = { .again = false, .end = RUN_REFUSED, .one_pass_denied = emit_in && emit_in->one_pass_denied && !caret_env(\"CARET_PART\", '0') };")
open(T + "/src/" + C, "w").write(s)
sub("core/internal.h", "    PcrecXSet               xdeny;\n    /* written with why", "    PcrecXSet               xdeny;\n    bool                    one_pass_denied;\n    /* written with why")
P = "core/compound.c"
s = open(T + "/src/" + P).read()
s = s.replace("                        PcrecXSet xdeny,\n                        const RxtDefs *defs", "                        PcrecXSet xdeny, bool one_pass_denied,\n                        const RxtDefs *defs", 1)
s = s.replace(".xdeny = xdeny, .cause = cause };", ".xdeny = xdeny, .one_pass_denied = one_pass_denied, .cause = cause };", 1)
s = s.replace("                                w->cx->xdeny,\n", "                                w->cx->xdeny, w->cx->caret_deny,\n", 1)
open(T + "/src/" + P, "w").write(s)
s = open(T + "/src/" + P).read()
a = "NULL, NULL, none, NULL, NULL, NULL, out, err);"; assert s.count(a) == 1
s = s.replace(a, "NULL, NULL, none, false, NULL, NULL, NULL, out, err);")
open(T + "/src/" + P, "w").write(s)
# F8: said ahead of the first NFA, by the bound
s = open(T + "/src/" + C).read()
a = "            if (!exact_unbuilt)\n                pcrec_build_nfa(&cx, root, &cx.job->nfa, false, false,"; assert s.count(a) == 1
s = s.replace(a, "            { extern bool caret_might(Ctx *, const Ast *); cx.caret_maybe = !caret_env(\"CARET_EARLY\", '0') && caret_might(&cx, root); }\n" + a)
open(T + "/src/" + C, "w").write(s)
F = "opt/select_engine.c"; s = open(T + "/src/" + F).read()
a = "bool caret_line(const Ast *a);\nint pcrec_start_anchor(const Ast *root);"; assert s.count(a) == 1
i = s.index("    return pcrec_start_anchor(a) == PCREC_SANCH_BOT || caret_line(a);\n}\n"); i = s.index("}\n", i) + 2
s = s[:i] + "bool caret_might(Ctx *cx, const Ast *a);\nbool caret_might(Ctx *cx, const Ast *a) { return bot_outside_looks(a) && !caret_attempt(cx, a); }\n" + s[i:]
open(T + "/src/" + F, "w").write(s)
