/* tests/core/run_asked_check.c -- [CHOICE-TIES] / [LOOK-LOCATE] RM: A FACT THAT READS THE MACHINES IS ASKED
 * ONLY ONCE THEY ARE BUILT.
 *
 * Two seals of the facts record say what is built: E4 (the forward machine is, or the attempt builds none) and
 * E5 (every machine is final). The driver passes both on every route, so an ask before one of them is always
 * the internal error; it is never answered `absent`, as an E3 fact is on a route that does not pass E3. No
 * pattern can reach an early ask from a caller, since no pass asks early today; this check makes the ask
 * itself, from a compose hook, with chosen seals passed by hand over the parsed tree.
 *
 * Every case ends in a refusal whose text is the answer: the guard's own words, or this hook's, which it
 * raises once the fact has answered. The controls differ from the refused case in ONE seal each, so a guard
 * that always refuses, or refuses for another reason, is red too. The driver's own order (nothing asks
 * before the build, on each of its routes) is sabotages S5563 and S5564. Sabotage S4797. */
#include <stdio.h>
#include <string.h>

#include "core/internal.h"

static const char ANSWERED[] = "run_asked_check: answered";

typedef enum { ASK_RUN, ASK_NEVER, ASK_NEEDS, ASK_WALK } Ask;
typedef struct {
    const char *name;
    Ask         ask;
    unsigned    seals;       /* past E2: bit 0 E3, bit 1 E4, bit 2 E5 */
    const char *want;        /* the refusal's words */
} Case;
#define E3 1u
#define E4 2u
#define E5 4u
#define EARLY(FACT, E) "'" FACT "' asked before its epoch (" E ") was sealed"

static const Case cases[] = {
    { "the run, no machine yet",                 ASK_RUN,   0,       EARLY("req_whole_run", "E4") },
    { "the run, the NFA wrapped, no machine",    ASK_RUN,   E3,      EARLY("req_whole_run", "E4") },
    { "control: the run, forward machine built", ASK_RUN,   E4,      "run_asked_check: answered, 3" },
    { "never_matches, one machine built",        ASK_NEVER, E4,      EARLY("never_matches", "E5") },
    { "control: never_matches, all final",       ASK_NEVER, E4 | E5, "run_asked_check: answered, 0" },
    { "search_needs, one machine built",         ASK_NEEDS, E3 | E4, EARLY("search_needs", "E5") },
    { "control: search_needs, all final",        ASK_NEEDS, E4 | E5, "run_asked_check: answered, 0" },
    { "control: an E3 fact, E3 never passed",    ASK_WALK,  E4 | E5, "run_asked_check: answered, 0" },
    { "E5 without E4",                           ASK_RUN,   E5,      "E5 sealed on an attempt that never sealed E4" },
};

static const Case *cur;
static int         hook_ran;

static Ast *early_ask(Ctx *cx, Ast *root)
{
    int v = -1;
    hook_ran++;
    pcrec_facts_seal_e1(cx, root);
    root = pcrec_lower_enc(cx, root);
    pcrec_facts_seal_e2(cx, root);
    if (cur->seals & E3) pcrec_facts_seal_e3(cx);
    if (cur->seals & E4) pcrec_facts_seal_e4(cx);
    if (cur->seals & E5) pcrec_facts_seal_e5(cx);
    switch (cur->ask) {
    case ASK_RUN:   v = pcrec_fact_req_whole_run(cx)->whole_len; break;
    case ASK_NEVER: v = (int)pcrec_fact_never_matches(cx); break;
    case ASK_NEEDS: v = (int)pcrec_fact_search_needs_stated(cx); break;
    case ASK_WALK:  v = pcrec_fact_kset_walk(cx)->nwalk; break;
    }
    pcrec_ctx_fail(cx, 0, "%s, %d", ANSWERED, v);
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
        int ok = rc != 0 && hook_ran == 1 && strstr(err.msg, cur->want) != NULL;
        if (!ok) bad++;
        printf("%s: run_asked: %s: %s (want \"%s\", hook ran %d)\n", ok ? "PASS" : "FAIL", cur->name,
               rc ? err.msg : "compiled", cur->want, hook_ran);
    }
    return bad != 0;
}
