/* tests/core/run_asked_check.c -- [LOOK-LOCATE] RM (docs/design/memfn/look_locate.md): THE NECESSARY RUN IS
 * ASKED ONLY WHERE THE MACHINE IS KNOWN.
 *
 * `req_whole_run` is a choice between two candidate runs that reads what the driver builds, so an ask made
 * too early would quietly choose for the wrong machine. `pf_choose_req_run` (src/facts/facts.c) refuses it:
 * an attempt with no engine chosen yet, or one with a forward scan (`pcrec_job_has_forward_scan`), no states in its forward machine and the
 * machines not marked final. No pattern can reach that from a caller, since no pass asks early today; this
 * check makes the early ask itself, from a compose hook, with the facts sealed over the parsed tree and
 * `Job.fit` set by hand.
 *
 * Every case ends in a refusal whose text is the answer: the guard's own words, or this hook's, which it
 * raises once the fact has answered. The controls differ from the refused case in ONE field each, so a guard
 * that always refuses, or refuses for another reason, is red too. Sabotage S4797. */
#include <stdio.h>
#include <string.h>

#include "core/internal.h"

static const char GUARD[] = "the necessary run was asked before the forward machine";
static const char ANSWERED[] = "run_asked_check: the run answered";

typedef struct {
    const char *name;
    int         dfa;         /* fit.chosen: 1 the DFA engine, 0 the VM, 2 left unset */
    int         prefilter;   /* fit.prefilter */
    int         final;       /* Job.machines_final */
    int         refused;     /* expected: the guard's words */
} Case;

static const Case cases[] = {
    { "DFA engine, no machine yet",       1, 0, 0, 1 },
    { "VM with a prefilter, no machine",  0, 1, 0, 1 },
    { "control: no forward scan",         0, 0, 0, 0 },
    { "no engine chosen yet",             2, 0, 0, 1 },
    { "control: an empty FINAL machine",  1, 0, 1, 0 },
};

static const Case *cur;
static int         hook_ran;

static Ast *early_ask(Ctx *cx, Ast *root)
{
    hook_ran++;
    pcrec_facts_seal_e1(cx, root);
    root = pcrec_lower_enc(cx, root);
    pcrec_facts_seal_e2(cx, root);
    if (cur->dfa != 2) cx->job->fit.chosen = cur->dfa ? ENGM_DFA : ENGM_VM;
    cx->job->fit.prefilter = cur->prefilter != 0;
    cx->job->machines_final = cur->final != 0;
    if (cx->job->dfa.n > 0)
        pcrec_ctx_fail(cx, 0, "run_asked_check: the forward machine is already built");
    const ReqRun *r = pcrec_fact_req_whole_run(cx);
    pcrec_ctx_fail(cx, 0, "%s, %d byte(s)", ANSWERED, r ? r->whole_len : 0);
    return root;
}

int main(void)
{
    int bad = 0;
    for (size_t i = 0; i < sizeof cases / sizeof *cases; i++) {
        pcrec_options o;
        pcrec_output out;
        pcrec_error err;
        pcrec_default_options(&o);
        memset(&out, 0, sizeof out);
        memset(&err, 0, sizeof err);
        cur = &cases[i];
        hook_ran = 0;
        int rc = pcrec_compile_driver("abc", &o, &out, &err, NULL, NULL, early_ask, NULL, NULL, NULL);
        if (rc == 0) pcrec_output_free(&out);
        const char *want = cur->refused ? GUARD : "run_asked_check: the run answered, 3 byte(s)";
        int ok = rc != 0 && hook_ran == 1 && strstr(err.msg, want) != NULL;
        if (!ok) bad++;
        printf("%s: run_asked: %s: %s (want \"%s\", hook ran %d)\n", ok ? "PASS" : "FAIL", cur->name,
               rc ? err.msg : "compiled", want, hook_ran);
    }
    return bad != 0;
}
