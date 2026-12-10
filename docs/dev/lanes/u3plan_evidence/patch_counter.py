#!/usr/bin/env python3
"""u3rev10 SCRATCH counter build (never committed to src/): site B's own
instrument, as checkers.md rev 10 designs it. Per compile attempt, a running
total `acells` of cells INTERNED by MANDATORY machines: every state interned at
`intern` (dfa.c) adds its row's cell count (ncls, + nchr on an island), every
priming row interned in `prime_walk_body` adds the priming table's ncls; an
OPTIONAL machine (site row `optional`, priming by its host's kind) adds nothing.
Printed on every DFABUILD trace line (and on `refused`); an attempt marker line
`DFABUILD\tattempt=N` opens each attempt; checker_build prints
`DFACHK\tbmin=..\tbmax=..` (the body's byte width from its own NFA)."""
import sys, re
T = sys.argv[1]
def sub(path, old, new, count=1):
    p = T + "/" + path; s = open(p).read()
    assert s.count(old) == count, (path, old, s.count(old))
    s = s.replace(old, new); open(p, "w").write(s)

# dfa.c: the counter and its two interning sites
sub("src/ir/dfa.c", "static int intern(Ctx *cx, Dfa *d, const DView *up, int eolvar, int endvar,\n                  int gchk, int phase)\n{",
    "long long u3c_cells; int u3c_opt; /* u3rev10 scratch counter */\nstatic int intern(Ctx *cx, Dfa *d, const DView *up, int eolvar, int endvar,\n                  int gchk, int phase)\n{")
sub("src/ir/dfa.c", "    if (d->n >= d->maxstates)\n        dfa_decline(cx, d, DK_STATES, (DeclineArg){ d->maxstates, 0, \"states\" });\n",
    "    if (d->n >= d->maxstates)\n        dfa_decline(cx, d, DK_STATES, (DeclineArg){ d->maxstates, 0, \"states\" });\n    if (!u3c_opt) u3c_cells += d->ncls + (d->island ? d->nchr : 0);\n")
sub("src/ir/dfa.c", "    idtab_open(&t, cx, pm, true, 0, cur, ncons);\n",
    "    idtab_open(&t, cx, pm, true, 0, cur, ncons);\n    extern long long u3c_cells; extern int u3c_opt;\n    int u3prev = t.n; if (!u3c_opt) u3c_cells += (long long)t.n * ncls;\n")
sub("src/ir/dfa.c", "            int id = idtab_intern(&t, nxt, ncons);\n",
    "            int id = idtab_intern(&t, nxt, ncons);\n            if (t.n > u3prev) { if (!u3c_opt) u3c_cells += (long long)(t.n - u3prev) * ncls; u3prev = t.n; }\n")
# dfamemo.c: mandatory-ness by the site row, the trace fields
sub("src/opt/dfamemo.c", "static bool trace_on(void)\n{",
    "extern long long u3c_cells; extern int u3c_opt;\nstatic bool trace_on(void)\n{")
sub("src/opt/dfamemo.c", "    fprintf(stderr, \"DFABUILD\\tsite=%s\\trefused\\n\", cx->build_site);",
    "    fprintf(stderr, \"DFABUILD\\tsite=%s\\trefused\\tacells=%lld\\n\", cx->build_site, u3c_cells);")
sub("src/opt/dfamemo.c", "            \"minimized=%d%s\\t%s\\n\", site->name, built_n, charged,\n            d->overflowed ? -1 : d->n, rs,\n            hit ? \"memo=hit\" : d->overflowed ? \"overflowed\" : \"built\");",
    "            \"minimized=%d%s\\t%s\\tncell=%d\\topt=%d\\tacells=%lld\\n\", site->name, built_n, charged,\n            d->overflowed ? -1 : d->n, rs,\n            hit ? \"memo=hit\" : d->overflowed ? \"overflowed\" : \"built\",\n            d->ncls + (d->island ? d->nchr : 0), (int)site->optional, u3c_cells);")
sub("src/opt/dfamemo.c", "    const bool built = pcrec_prime_walk(cx, nfa, build_limit(cx, site->cap),",
    "    const int u3o = u3c_opt; u3c_opt = optional;\n    const bool built = pcrec_prime_walk(cx, nfa, build_limit(cx, site->cap),")
sub("src/opt/dfamemo.c", "            \"minimized=%d\\t%s\\n\", site->name, built ? nfa->prime->nrows : 0,\n            cx->subset_elems - before, built ? nfa->prime->nrows : -1,\n            built ? \"built\" : \"overflowed\");",
    "            \"minimized=%d\\t%s\\tncell=%d\\topt=%d\\tacells=%lld\\n\", site->name, built ? nfa->prime->nrows : 0,\n            cx->subset_elems - before, built ? nfa->prime->nrows : -1,\n            built ? \"built\" : \"overflowed\", built ? nfa->prime->ncls : -1, (int)optional, u3c_cells);")
sub("src/opt/dfamemo.c", "    cx->build_site = outer;\n    if (!trace_on() || (built && !nfa->prime)) return built;",
    "    cx->build_site = outer; u3c_opt = u3o;\n    if (!trace_on() || (built && !nfa->prime)) return built;")
sub("src/opt/dfamemo.c", "    pcrec_build_dfa(cx, nfa, d, prune, reverse, maxstates, maxcells, root,\n                    optional);\n    cx->build_site = outer;",
    "    const int u3o = u3c_opt; u3c_opt = optional;\n    pcrec_build_dfa(cx, nfa, d, prune, reverse, maxstates, maxcells, root,\n                    optional);\n    u3c_opt = u3o;\n    cx->build_site = outer;")
sub("src/opt/dfamemo.c", "    pcrec_width_walk(cx, bn, &bmin, &bmax);\n",
    "    pcrec_width_walk(cx, bn, &bmin, &bmax);\n    if (trace_on()) fprintf(stderr, \"DFACHK\\tbmin=%lld\\tbmax=%lld\\treverse=%d\\n\", bmin, bmax, (int)reverse);\n")
# compile.c: the attempt marker, the counter reset
sub("src/core/compile.c", "        cx.patlen = pattern ? strlen(pattern) : 0;\n",
    "        cx.patlen = pattern ? strlen(pattern) : 0;\n        { extern long long u3c_cells; extern int u3c_opt; u3c_cells = 0; u3c_opt = 0;\n          const char *u3e = getenv(\"PCREC_DFA_BUILD_TRACE\");\n          if (u3e && strcmp(u3e, \"0\")) fprintf(stderr, \"DFABUILD\\tattempt=%d\\n\", (int)attempt); }\n")
print("patched")
# second stage (run with argv[2] == "stop"): the site-A cost probe, env
# PCREC_U3_STOP=1 exits(7) in the FIRST checker_build right after the body's
# width walk: instructions to that point = lowering + host NFA + one body NFA
if len(sys.argv) > 2 and sys.argv[2] == "stop":
    sub("src/opt/dfamemo.c", "    if (trace_on()) fprintf(stderr, \"DFACHK\\tbmin=%lld\\tbmax=%lld\\treverse=%d\\n\", bmin, bmax, (int)reverse);\n",
        "    if (trace_on()) fprintf(stderr, \"DFACHK\\tbmin=%lld\\tbmax=%lld\\treverse=%d\\n\", bmin, bmax, (int)reverse);\n    if (getenv(\"PCREC_U3_STOP\")) { fflush(stderr); exit(7); }\n")
    print("stop probe added")
# third stage (argv[2] == "stop" also applies it): the site-B decline probe,
# env PCREC_U3_BUDGET=B exits(8) the moment a PRODUCT-BEARING attempt (one
# that has built a checker) interns its (B+1)-th mandatory cell: instructions
# to that point = the declined attempt's cost at site B
if len(sys.argv) > 2 and sys.argv[2] == "stop":
    sub("src/ir/dfa.c", "    if (!u3c_opt) u3c_cells += d->ncls + (d->island ? d->nchr : 0);\n",
        "    if (!u3c_opt) u3c_cells += d->ncls + (d->island ? d->nchr : 0);\n    u3c_check();\n")
    sub("src/ir/dfa.c", "long long u3c_cells; int u3c_opt; /* u3rev10 scratch counter */\n",
        "long long u3c_cells; int u3c_opt; /* u3rev10 scratch counter */\nlong long u3c_budget; int u3c_pb;\nvoid u3c_check(void)\n{\n    if (u3c_budget && u3c_pb && u3c_cells > u3c_budget) {\n        fprintf(stderr, \"DFABUILD\\tdecline=product\\tsite=cells\\tacells=%lld\\n\", u3c_cells);\n        fflush(stderr); exit(8);\n    }\n}\n")
    sub("src/ir/dfa.c", "            if (t.n > u3prev) { if (!u3c_opt) u3c_cells += (long long)(t.n - u3prev) * ncls; u3prev = t.n; }\n",
        "            if (t.n > u3prev) { if (!u3c_opt) u3c_cells += (long long)(t.n - u3prev) * ncls; u3prev = t.n; extern void u3c_check(void); u3c_check(); }\n")
    sub("src/opt/dfamemo.c", "    NfaLower lo = host->lower;\n    lo.look = NFA_LOOK_ERASE;\n",
        "    NfaLower lo = host->lower;\n    lo.look = NFA_LOOK_ERASE;\n    { extern int u3c_pb; u3c_pb = 1; }\n")
    sub("src/core/compile.c", "u3c_cells = 0; u3c_opt = 0;\n",
        "u3c_cells = 0; u3c_opt = 0;\n          { extern long long u3c_budget; extern int u3c_pb; const char *u3b = getenv(\"PCREC_U3_BUDGET\"); u3c_budget = u3b ? atoll(u3b) : 0; u3c_pb = 0; }\n")
    print("budget probe added")
