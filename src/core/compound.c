/* [COMPOUND] THE COMPOUND TOOL'S PARTS (docs/design/compound.md §A.1, §A.5;
 * build step B1). Driver tier: it calls the pipeline driver, as compile.c's
 * own entries do.
 *
 * A PART is the unchanged pipeline run on a derived input and rendered as
 * `<prefix>__<role>` inside a compound's one artifact. What makes it a part
 * is two things the driver is handed and no `pcrec_options` field carries
 * (`PcrecEmitIn`): an entry request that exports nothing and keeps what the
 * controller reads (`need`, through [EMIT-ENTRIES]' closure), and PART MODE
 * (the role, which renders the prefix and drops the shared blocks, and the
 * bound, which the start table's BOUND slot reads).
 *
 * NO SILENT DEFAULT (memory `pcrec-no-silent-defaults`, compound.md §A.1).
 * Every `CompPart` field is stated: the two enums' zero values are UNSTATED
 * and refused, a NULL derivation is unstated (`pcrec_derive_none` is the
 * explicit none), and a part that forces a flag both on and off is
 * refused. A part's options are the parent's with `flags_set` OR-ed in and
 * `flags_clear` masked out; `tune`, `analysis`, `features`, `encoding` and
 * every cap are the parent's by that one written rule. B4's compound_rows[]
 * runs `pcrec_comp_part_check` over every part of every row at table build;
 * until then its callers are the unit drive and `pcrec_compile_part`.
 * A part's derivation runs as the driver's tree-hook (B2); its report goes
 * to the caller's `report` (NULL: none wanted). */
#include "core/internal.h"
#include "facts/startanch.h"

#include <stdio.h>
#include <string.h>

const PcrecDerive pcrec_derive_none = { "none", NULL };

/* The pipeline's engine request for each stated part engine. */
static const int part_engine[] = {
    [PCREC_PE_AUTO] = PCREC_ENGINE_AUTO,
    [PCREC_PE_DFA] = PCREC_ENGINE_DFA,
    [PCREC_PE_VM] = PCREC_ENGINE_VM,
};

/* The [EMIT-ENTRIES] kept roots a part's `need` names. */
static unsigned part_kept(unsigned need)
{
    unsigned m = 0;
    if (need & PCREC_PART_NEED_SEARCH)     m |= PCREC_ENTRY_BIT(PCREC_ENTRY_SEARCH);
    if (need & PCREC_PART_NEED_MATCH_CAPS) m |= PCREC_ENTRY_BIT(PCREC_ENTRY_MATCH_CAPS);
    if (need & PCREC_PART_NEED_NEXT_POS)   m |= PCREC_ENTRY_BIT(PCREC_ENTRY_NEXT_POS);
    if (need & PCREC_PART_NEED_VALID_UPTO) m |= PCREC_ENTRY_BIT(PCREC_ENTRY_VALID_UPTO);
    return m;
}

/* Compiles `pattern` as `part` under `parent`'s options plus the part's: the
 * request (nothing exported, `need` kept) and part mode, its derivation's
 * report to `report` and its facts to `facts` (each NULL: not wanted).
 * `unrendered` keeps the placeholder prefix, for text the compound splices
 * into its own (which renders it). `meas` is the walking attempt's
 * measurement set and analysis chain/object, which the part reads instead of
 * resolving `parent`'s options again (NULL: no walk, as from `pcrec_compile_part`).
 * `harness` is the caller's whole lever record (NULL: none), as `--pattern`'s
 * compile carries it; `xdeny` the shell attempt's effective internal deny
 * keys ([FLAG-DEMOTE]: the ladder's writes reach a part only through it);
 * `one_pass_denied` is the enclosing run's (`Ctx.one_pass_denied`) and `says`
 * where what the part says of itself goes (NULL: printed); `whole_needs` is
 * the parent's needed byte or run (UNSTATED: no parent). `defs`/`compose` are the PARENT's definition set and
 * composer, the same two the parent compiled with (NULL, NULL: none, as from
 * `pcrec_compile_part`): the part's pattern is the target's own text, whose
 * `(?&d)` calls resolve only through them [K175]. The part is already
 * checked. */
static int part_compile(const char *pattern, const pcrec_options *parent,
                        const CompPart *part, PcrecDeriveReport *report,
                        PcrecPartFacts *facts, bool unrendered, PcrecEntry pe,
                        const PcrecMeasInherit *meas,
                        const PcrecHarnessOptions *harness,
                        PcrecXSet xdeny, bool one_pass_denied, char **says,
                        PcrecWholeNeeds whole_needs,
                        const RxtDefs *defs, PcrecComposeFn compose,
                        PcrecCause *cause, pcrec_output *out, pcrec_error *err)
{
    pcrec_options o;
    pcrec_default_options(&o);
    if (parent) o = *parent;
    o.flags = pcrec_flags_without(o.flags | part->flags_set, part->flags_clear);
    o.engine = part_engine[part->engine];
    o.header_name = NULL;
    const PcrecEntryReq req = { 0, part_kept(part->need) };
    const PcrecEmitIn in = { .req = &req, .part_role = part->role,
                             .part_entry = pe,
                             .bound = part->bound, .derive = part->derive->fn,
                             .derive_report = report, .unrendered = unrendered,
                             .facts = facts, .harness = harness, .meas = meas,
                             .one_pass_denied = one_pass_denied, .says = says,
                             .whole_needs = whole_needs,
                             .xdeny = xdeny, .cause = cause };
    return pcrec_compile_driver(pattern, &o, out, err, NULL, defs, compose, NULL,
                                NULL, &in);
}

const char *pcrec_comp_part_check(const CompPart *part)
{
    if (!part) return "no part";
    const char *r = part->role;
    size_t n = r ? strlen(r) : 0;
    if (n < 1 || n > PCREC_PART_ROLE_MAX) return "role: 1 to 3 characters";
    for (size_t i = 0; i < n; i++)
        if (!((r[i] >= 'a' && r[i] <= 'z') || (r[i] >= '0' && r[i] <= '9')))
            return "role: [a-z0-9] only";
    if (!part->derive) return "derive: unstated (pcrec_derive_none is the explicit none)";
    if (part->derive != &pcrec_derive_none && !part->derive->fn)
        return "derive: a derivation with no function";
    if (part->flags_set & part->flags_clear) return "flags: one flag both set and cleared";
    if (part->engine == PCREC_PE_UNSTATED) return "engine: unstated";
    if (part->bound == PCREC_PB_UNSTATED) return "bound: unstated";
    if (!(part->need & PCREC_PART_NEED_SEARCH)) return "need: no search entry";
    if (part->need & ~PCREC_PART_NEED_ALL) return "need: an unknown bit";
    if (part->groups.kind == CG_UNSTATED) return "groups: unstated";
    return NULL;
}

int pcrec_compile_part(const char *pattern, const pcrec_options *parent,
                       const CompPart *part, PcrecDeriveReport *report,
                       pcrec_output *out, pcrec_error *err)
{
    const char *why = pcrec_comp_part_check(part);
    if (why) {
        if (out) memset(out, 0, sizeof *out);
        if (err) {
            snprintf(err->msg, sizeof err->msg, "internal error: compound part: %s", why);
            err->pos = 0;
            err->input = PCREC_ERR_INPUT_PATTERN;
        }
        return -1;
    }
    const PcrecXSet none = { 0 };
    return part_compile(pattern, parent, part, report, NULL, false,
                        PCREC_ENTRY_COMP_A, NULL, NULL, none, false, NULL,
                        PCREC_WHOLE_NEEDS_UNSTATED, NULL, NULL, NULL, out, err);
}

/* ---- [COMPOUND] B4: THE ROW TABLE, THE PLACEMENT TABLE AND THE WALK -------
 *
 * docs/design/compound.md §A.1-§A.3, §A.14, §B.1-§B.4. `compound_rows[]` is
 * a first-match table; a client is a row. Its ONE client today is
 * [MATCH-SPLIT], pin-only: P = a floor arm (`^`/`\A`/`\G`) beside arms that
 * are pinned to the END, compiled as two DFA parts -- F, P bounded to one
 * attempt (the floor's own answer), and Q, P with its floor anchors killed
 * and pruned (every later start's) -- under `first-nonzero(F at the floor, Q
 * from the next character)`. The walk runs on P's plain compile, its
 * machines built and nothing emitted, so a conjunct reads the tree, the
 * plain compile's machines and the facts; a row that admits
 * becomes the attempt's SHELL, which the DFA emitter writes in place of the
 * plain artifact. No answer refuses the compile: a failing conjunct, a part
 * that DECLINES, ends the row. A part that failed in any other way gave no
 * answer, and its failure is the compile's own (`walk_part`). */

/* split's parts: both DFA, guards-off and check-clear (the controller owns
 * P's one prologue, §A.6), each the parent's groups by identity. The
 * controller calls the compound's own `<p>_next_pos`, so F needs only its
 * search. */
#define SPLIT_GUARDS_OFF_SET   PCREC_NO_STARTPOS_GUARD
#define SPLIT_GUARDS_OFF_CLEAR (PCREC_FORCE_UTF_CHECK | PCREC_FORCE_STARTPOS_ALIGN)
enum { SPLIT_F, SPLIT_Q };
static const CompPart split_parts[] = {
    [SPLIT_F] = { "f", &pcrec_derive_none, SPLIT_GUARDS_OFF_SET, SPLIT_GUARDS_OFF_CLEAR,
                  PCREC_PE_DFA, PCREC_PB_ONE_ATTEMPT, PCREC_PART_NEED_SEARCH,
                  { CG_IDENTITY } },
    [SPLIT_Q] = { "q", &pcrec_derive_split_q_row, SPLIT_GUARDS_OFF_SET,
                  SPLIT_GUARDS_OFF_CLEAR, PCREC_PE_DFA, PCREC_PB_NONE,
                  PCREC_PART_NEED_SEARCH, { CG_IDENTITY } },
};

/* The walk's state for one row: P's plain compile and tree, and each part's
 * compile, made on first ask (A2 asks Q's for its derivation report, the
 * POST phase every part's). */
struct CompWalk {
    Ctx *cx;
    const Ast *root;
    const CompRow *row;
    bool tried[PCREC_COMP_MAXPARTS];
    int rc[PCREC_COMP_MAXPARTS];
    pcrec_output out[PCREC_COMP_MAXPARTS];
    pcrec_error err[PCREC_COMP_MAXPARTS];
    PcrecDeriveReport rep[PCREC_COMP_MAXPARTS];
    PcrecPartFacts facts[PCREC_COMP_MAXPARTS];
};

/* Returns where part `i`'s failure is an answer to a conjunct (it declined),
 * and refuses the whole compile with every other one (K228, K235): the part's
 * hold and text, taken before, keep all it left. A part is the pattern this
 * attempt has already accepted, so a refusal of it is a fault of the
 * compiler's and is said as one: as a plain refusal the size ladder's trial
 * could take it for a verdict and hide it again. */
static void part_failed(CompWalk *w, int i, PcrecCause cause)
{
    const pcrec_error *e = &w->err[i];
    switch (cause) {
    case PCREC_CAUSE_DECLINED:
        return;
    case PCREC_CAUSE_NOMEM:
    case PCREC_CAUSE_INTERNAL:
    case PCREC_CAUSE_UNREAD:
        pcrec_ctx_raise(w->cx, cause, e->pos, "%s", e->msg);
    case PCREC_CAUSE_REFUSED:
    case PCREC_CAUSE_NONE:
        pcrec_ctx_fail(w->cx, e->pos, "internal error: compound part '%s' was "
                       "refused where its whole pattern was not: %s",
                       w->row->parts[i].role, e->msg);
    }
}

/* Part `i` of the walk's row, compiled on its first ask: 0, or -1 (the part
 * declined). Its parent options are P's own (the placeholder prefix: the text
 * is spliced unrendered, so K79 holds across the compound), and so is its
 * measurement set: this attempt's resolved one, never resolved again. Its
 * heap results, its text (the part compile's output) and its facts' forms
 * string and decision rows (copied by the part's own compile through ITS OWN
 * channel), are each stored into an arena HOLD this level takes before the part
 * compiles ([K155], [K163], pcrec_arena_hold) the moment it exists: no
 * refusal later in the walk, the next part's compile included, can strand
 * any, this arena frees them, and the shell reads them from there. The
 * part compiles with this Ctx LENT (D-4's order, design arena_scopes.md): a
 * use of this Ctx's channel from inside the part's recovery point (the K163
 * class: a failure there would land HERE and strand the part's teardown) is
 * counted, and a nonzero count is an internal-error refusal at this point,
 * after the stores, so it strands nothing. A part has no header (`part_compile`). */
static int walk_part(CompWalk *w, int i)
{
    if (!w->tried[i]) {
        const Job *job = w->cx->job;
        const PcrecMeasInherit meas = { job->meas, job->meas_stamp, job->mf_ms,
                                        &job->find.chain, job->analysis };
        /* asked here, of this Ctx: the part compiles with it lent */
        const PcrecWholeNeeds needs = pcrec_states_needed(w->cx)
                                    ? PCREC_WHOLE_NEEDS_SOME : PCREC_WHOLE_NEEDS_NOTHING;
        w->tried[i] = true;
        w->rep[i].killed = -1;   /* stays -1 unless the derivation ran */
        void **forms = pcrec_arena_hold(&w->cx->arena);
        void **decs = pcrec_arena_hold(&w->cx->arena);
        void **text = pcrec_arena_hold(&w->cx->arena);
        w->facts[i].dec_hold = decs;
        w->facts[i].hold = forms;
        PcrecCause cause;
        pcrec_ctx_lend(w->cx);
        w->rc[i] = part_compile(w->cx->pat, w->cx->opt, &w->row->parts[i],
                                &w->rep[i], &w->facts[i], true,
                                /* [ENTRY-TABLE] E1 the shell row the part's
                                 * part-layout mark names: its operand's */
                                i == w->row->arg[0] ? PCREC_ENTRY_COMP_A
                                                    : PCREC_ENTRY_COMP_B,
                                &meas,
                                /* [K172] the caller's WHOLE harness record,
                                 * not a field list: a lever reaches a part
                                 * as it reaches its parent (NULL: none) */
                                w->cx->emit_in ? w->cx->emit_in->harness : NULL,
                                /* [FLAG-DEMOTE] the shell attempt's effective
                                 * internal denials (the size-cap ladder's
                                 * among them), carried into the part (map
                                 * 1.3 item 4) */
                                w->cx->xdeny,
                                /* and whether this run may search in one pass */
                                w->cx->one_pass_denied, w->cx->says,
                                needs,
                                /* [K175] the parent's definition set and
                                 * composer, the SAME record it compiled
                                 * with: the target's own text calls `(?&d)`
                                 * and cannot resolve it without them */
                                w->cx->defs, w->cx->compose,
                                &cause, &w->out[i],
                                &w->err[i]);
        unsigned uses = pcrec_ctx_unlend(w->cx);
        if (w->rc[i] == 0) *text = w->out[i].c_src;
        if (uses)
            pcrec_ctx_fail(w->cx, 0, "internal error: a part compile used the "
                           "enclosing compile's error channel %u time(s) [K163]", uses);
        if (w->rc[i] != 0) part_failed(w, i, cause);
    }
    return w->rc[i];
}

/* A1: the DFA was chosen for P. */
static bool a1_dfa_chosen(CompWalk *w)
{
    return w->cx->job->fit.chosen == ENGM_DFA;
}

/* A1p: P is PARTLY anchored. Some way to match passes a start anchor (asked
 * of the NFA, which holds what the lowering kept: `(?:\G){0}a` has none; a
 * `(?m)^` counts), and not every way passes a `^`, `\A` or `\G` (asked of the
 * tree). Where every way does, or the emission request bounds the search to
 * one attempt, P is one attempt already and a split gains nothing. */
static bool a1p_partly_anchored(CompWalk *w)
{
    return pcrec_nfa_has_start_anchor(&w->cx->job->nfa) &&
           !pcrec_start_anchor_all(w->root) && !pcrec_emit_one_attempt(w->cx);
}

/* A1h: no part is one attempt that cannot host P's look-behinds. Part F is a
 * single attempt, and a look-behind longer than one character has only the
 * ordinary scan: F would be REFUSED, which fails the whole compile (K235).
 * Such a pattern stays whole (K199's `(?<=key=)[a-z]+[^#]*d(?:$|^)`). */
static bool a1h_parts_can_host(CompWalk *w)
{
    return !pcrec_look_product_first_lb(w->cx);
}

/* A1m: P's plain compile is not proven to match nothing (`ab\A`): the empty
 * matcher answers at once, and two parts cannot be cheaper. */
static bool a1m_may_match(CompWalk *w)
{
    return pcrec_fact_never_matches(w->cx) == PF_NEVER_NO;
}

/* A1b [K175]: Q's part compile did not decline for a reason of its own (a size
 * or machine limit): that is a NAMED decline, `A1b`, never read as `A2`. The
 * derivation's own decline (`rep.decline`: the tree has no
 * floor anchor to kill) also fails the part, and stays A2's. F's decline
 * is A4's (it compiles only once A1-A3 hold). */
static bool a1b_q_compiles(CompWalk *w)
{
    return walk_part(w, SPLIT_Q) == 0 || w->rep[SPLIT_Q].decline;
}

/* A2: Q's derivation ran and did not decline (it killed a floor anchor and
 * left no `\G`, G5's walk holding), and no called or referenced group was
 * kept as a never arm (the first build: B6 keeps such a group as DEFINE). */
static bool a2_derived(CompWalk *w)
{
    (void)walk_part(w, SPLIT_Q);
    const PcrecDeriveReport *r = &w->rep[SPLIT_Q];
    return r->killed >= 0 && !r->decline && r->kept_never == 0;
}

/* A3: no construct in P observes or changes the attempt sequence (the
 * registry's attempt-scope column, §B.8): the controller runs P's attempts
 * as separate calls. */
static bool a3_no_attempt_scope(CompWalk *w)
{
    return !pcrec_ast_crosses_attempts(w->root);
}

/* A4: every part compiled on the DFA with no fallback-table row fired (no
 * size-cap retry, no [SEL-1] rung, no collapse): D158 and Q's own caps. */
static bool a4_parts_dfa(CompWalk *w)
{
    for (int i = 0; i < w->row->nparts; i++)
        if (w->rc[i] != 0 || !w->facts[i].dfa || w->facts[i].degraded) return false;
    return true;
}

/* A5, PIN-ONLY: Q is never (the floor-only form), or Q's LOCATE walk is
 * seeded at the subject end (the `rev-end` walk's field, [KIT-VERIFY]
 * kit_proof.md §2.6) -- an end-pinned Q has at most the end matches per
 * subject; an unanchored Q's many-match cost waits for B5's cost conjunct. */
static bool a5_pin_only(CompWalk *w)
{
    return w->rep[SPLIT_Q].never || w->facts[SPLIT_Q].end_seeded;
}

static const CompConj split_conj[] = {
    { "A1", "the DFA was chosen", CC_PRE, a1_dfa_chosen },
    { "A1p", "some but not every way to match passes a start anchor, and more than one attempt is asked for",
      CC_PRE, a1p_partly_anchored },
    { "A1h", "no look-behind that only the ordinary scan can host",
      CC_PRE, a1h_parts_can_host },
    { "A1m", "the plain compile is not proven to match nothing", CC_PRE, a1m_may_match },
    { "A1b", "Q's part compile did not decline outside the derivation (a named decline)",
      CC_PRE, a1b_q_compiles },
    { "A2", "the derivation killed a floor anchor, left no \\G, and kept no group as a never arm",
      CC_PRE, a2_derived },
    { "A3", "no construct observes or changes the attempt sequence",
      CC_PRE, a3_no_attempt_scope },
    { "A4", "every part compiled on the DFA with no fallback row fired",
      CC_POST, a4_parts_dfa },
    { "A5", "pin-only: Q is never, or Q's LOCATE is rev-end",
      CC_POST, a5_pin_only },
};

static const CompRow compound_rows[] = {
    { "split", split_conj, (int)(sizeof split_conj / sizeof split_conj[0]),
      split_parts, (int)(sizeof split_parts / sizeof split_parts[0]),
      COMB_FIRST_NONZERO, { SPLIT_F, SPLIT_Q }, 0 },
};
#define NROWS ((int)(sizeof compound_rows / sizeof compound_rows[0]))

const CompRow *pcrec_compound_row(int i)
{
    return i >= 0 && i < NROWS ? &compound_rows[i] : NULL;
}

/* ---- `compound_place[]`: IN-JOB ROW OR COMPOUND PART (§A.2) ---------------
 *
 * A first-match table asked of every part of every row at table build: a
 * part must land on row 1 or 2; a part on row 3 is an in-Job row (a
 * `cand_rows[]` LOCATE or FINISH row: P's tree under erasure, P's options)
 * mis-placed as a part. Review asks it of every in-Job candidate. */
typedef struct {
    const char *name;
    bool (*holds)(const CompPart *p);
} CompPlace;

static bool place_tree(const CompPart *p)
{
    return p->derive && p->derive != &pcrec_derive_none;
}
static bool place_options(const CompPart *p)
{
    return p->flags_set || p->flags_clear || p->engine != PCREC_PE_AUTO ||
           p->bound == PCREC_PB_ONE_ATTEMPT;
}
static bool place_always(const CompPart *p) { (void)p; return true; }

static const CompPlace compound_place[] = {
    { "different-tree",    place_tree },
    { "different-options", place_options },
    { "erasure-only",      place_always },
};

int pcrec_compound_place(const CompPart *part)
{
    for (int i = 0; ; i++)
        if (compound_place[i].holds(part)) return i + 1;
}

/* ---- the combinator's type check (§A.2) ------------------------------------
 *
 * A part's entry hands a type read off its bound: one attempt is `verify-at`
 * (a SPAN at the point, or NOMATCH), an unbounded search `search-from`.
 * `first-nonzero` takes a `verify-at` first operand and a `search-from`
 * second. */
typedef enum { CT_VERIFY_AT, CT_SEARCH_FROM } CompEntryType;

static CompEntryType part_type(const CompPart *p)
{
    return p->bound == PCREC_PB_ONE_ATTEMPT ? CT_VERIFY_AT : CT_SEARCH_FROM;
}

static const struct {
    CompComb comb;
    int nargs;
    CompEntryType arg[2];
} comb_types[] = {
    { COMB_FIRST_NONZERO, 2, { CT_VERIFY_AT, CT_SEARCH_FROM } },
};

const char *pcrec_compound_rows_check(const CompRow *rows, int nrows)
{
    for (int r = 0; r < nrows; r++) {
        const CompRow *row = &rows[r];
        if (!row->name || !row->nconj || !row->conj) return "a row's admission is empty";
        if (row->nparts < 1 || row->nparts > PCREC_COMP_MAXPARTS)
            return "a row's part count is out of range";
        bool post = false;
        for (int i = 0; i < row->nconj; i++) {
            const CompConj *c = &row->conj[i];
            if (!c->id || !c->name || !c->holds || c->phase == CC_UNSTATED)
                return "a conjunct is unstated";
            if (c->phase == CC_PRE && post) return "a CC_PRE conjunct follows a CC_POST one";
            post |= c->phase == CC_POST;
            for (int j = 0; j < i; j++)
                if (!strcmp(row->conj[j].id, c->id)) return "two conjuncts share an id";
        }
        for (int i = 0; i < row->nparts; i++) {
            const CompPart *p = &row->parts[i];
            if (pcrec_comp_part_check(p)) return "a part is unstated or inconsistent";
            if (pcrec_compound_place(p) == 3)
                return "a part is an in-Job row (compound_place row 3)";
            /* The slot-coverage check's table half: every caller slot is
             * written on every success path, which a part derived from the
             * parent (identity) does for its own NCAPS and the pad for the
             * rest; no other map is built. */
            if (p->groups.kind != CG_IDENTITY) return "a part's group map is unbuilt";
        }
        bool typed = false;
        for (size_t t = 0; t < sizeof comb_types / sizeof comb_types[0]; t++) {
            if (comb_types[t].comb != row->comb) continue;
            typed = true;
            if (comb_types[t].nargs > row->nparts) return "a combinator has too few operands";
            for (int a = 0; a < comb_types[t].nargs; a++) {
                int k = row->arg[a];
                if (k < 0 || k >= row->nparts) return "a combinator operand is no part";
                if (part_type(&row->parts[k]) != comb_types[t].arg[a])
                    return "a combinator operand's entry type does not check";
            }
        }
        if (!typed) return "a row's combinator has no type row";
    }
    return NULL;
}

const char *pcrec_compound_tables_check(void)
{
    return pcrec_compound_rows_check(compound_rows, NROWS);
}

/* Runs `row`'s conjuncts of `phase` in table order; the first that fails, or
 * NULL. */
static const CompConj *walk_phase(CompWalk *w, CompPhase phase)
{
    for (int i = 0; i < w->row->nconj; i++) {
        const CompConj *c = &w->row->conj[i];
        if (c->phase != phase) continue;
        if (!c->holds(w)) return c;
    }
    return NULL;
}

void pcrec_compound_walk(Ctx *cx, const Ast *root)
{
#ifdef PCREC_CAND_TRACE
    const char *bad = pcrec_compound_tables_check();
    if (bad) pcrec_ctx_fail(cx, 0, "internal error: compound table self-check: %s", bad);
#endif
    for (int r = 0; r < NROWS; r++) {
        CompWalk w;
        memset(&w, 0, sizeof w);
        w.cx = cx;
        w.root = root;
        w.row = &compound_rows[r];
        const CompConj *fail = walk_phase(&w, CC_PRE);
        if (!fail)
            for (int i = 0; i < w.row->nparts; i++) (void)walk_part(&w, i);
        if (!fail) fail = walk_phase(&w, CC_POST);
        PCREC_CAND_TRACE_RECF("compound", "-", "compound", "%s %s", w.row->name,
                              fail ? fail->id : "admit");
        if (cx->emit_in && cx->emit_in->comp_verdict)
            *cx->emit_in->comp_verdict = fail ? fail->id : "admit";
        if (fail) continue;   /* the parts' texts are the arena's */
        /* THE SLOT-COVERAGE CHECK's compile half (§A.1): F is P, so its
         * slots are P's; Q's are at most P's, and the pad writes the rest. */
        const int ncaps = pcrec_dfa_ncaps(cx);
        if (w.facts[w.row->arg[0]].ncaps != ncaps ||
            w.facts[w.row->arg[1]].ncaps > ncaps)
            pcrec_ctx_fail(cx, 0, "internal error: compound: a part's slots do not "
                           "cover the caller's (%d, %d of %d)",
                           w.facts[w.row->arg[0]].ncaps, w.facts[w.row->arg[1]].ncaps,
                           ncaps);
        PcrecCompShell *sh = pcrec_arena_alloc(&cx->arena, sizeof *sh);
        sh->row = w.row->name;
        sh->comb = w.row->comb;
        sh->ncaps = ncaps;
        sh->floor_any = w.rep[SPLIT_Q].has_g;
        for (int a = 0; a < 2; a++) {
            const int k = w.row->arg[a];
            sh->role[a] = w.row->parts[k].role;
            sh->facts[a] = w.facts[k];
            /* the derived operand that matches nothing is never called */
            if (!(w.row->parts[k].derive != &pcrec_derive_none && w.rep[k].never))
                sh->text[a] = w.out[k].c_src;
            w.tried[k] = false;
        }
        cx->job->comp_shell = sh;
        return;
    }
}
