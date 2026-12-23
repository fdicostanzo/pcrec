/* mod_boolops.c — module `bool-ops` ([CHECKERS] U7b): `A&B` and `A&~B` in a
 * pattern, the text A matches kept only where B matches (or, with `~`, does
 * not match) exactly the same stretch.
 *
 * Design: docs/design/checkers/span_row.md, "The first writer" and refusal
 * rows 1 and 2; rulings D214, D217, D218.
 *
 * THE GRAMMAR IS IN parse.c (`p_and`, between `p_alt` and `p_cat`), because
 * it needs the branch parser; this file builds the node and finishes the
 * tree. With the module off neither character is looked at: `cat_ends`,
 * `p_and` and `p_atom` ask `pcrec_bool_on` first, and `&` and `~` are plain.
 *
 * TWO THINGS CANNOT BE DECIDED WHERE THE CHAIN IS PARSED, so the node records
 * them and `pcrec_bool_finish` decides at the end of the parse:
 *   - whether a chain of complements alone has a left operand after all: it
 *     has one when it is itself a filter, `A & (~B & ~C)`;
 *   - row 2 comes after row 1 in the table, whatever the order in the text. */

#include <string.h>

#include "core/internal.h"
#include "parse/parse_mods.h"

#define NO_POS ((size_t)-1)

bool pcrec_bool_on(const Ctx *cx)
{
    return pcrec_feature_enabled(cx->enabled_features, FEAT_BOOL_OPS);
}

/* The registry row of operator `sel` (`&` or `~`). Looked up, not held:
 * mod_vars.c's `vars_row`. */
static const RegRow *bool_row(int sel)
{
    size_t n;
    const RegRow *rows = pcrec_registry(RK_BARE, &n);
    for (size_t i = 0; i < n; i++)
        if (rows[i].sel == sel) return &rows[i];
    return NULL;   /* unreachable: the row is a static table entry */
}

/* Whether the inline flags in force differ from the pattern's start state
 * (row 2). `ucp` is left out: it is set by a leading `(*UCP)`, which belongs
 * to the start state, and no inline flag can change it. Field by field, not
 * `memcmp`: the struct has padding. */
bool pcrec_bool_flags_moved(const Ctx *cx)
{
    const ParseMods d = pcrec_parse_mods_default(cx);
    const ParseMods *m = cx->mods;
    return m->caseless != d.caseless || m->dotall != d.dotall ||
           m->multiline != d.multiline || m->ungreedy != d.ungreedy ||
           m->nocap != d.nocap || m->dupnames != d.dupnames ||
           m->arestrict != d.arestrict || m->xlevel != d.xlevel;
}

void pcrec_bool_add(Ctx *cx, BoolChain *c, Ast *body, bool neg, size_t at)
{
    if (c->n == c->cap) {
        int cap = c->cap ? 2 * c->cap : 4;
        AstFilter *v = pcrec_arena_alloc(&cx->arena, (size_t)cap * sizeof *v);
        if (c->n) memcpy(v, c->op, (size_t)c->n * sizeof *v);
        c->op = v;
        c->cap = cap;
    }
    c->op[c->n++] = (AstFilter){ body, neg, at };
}

/* The first positive operand is the left one, wherever it stands: `~B & A` is
 * `A & ~B`. The filters keep their pattern order. */
Ast *pcrec_bool_node(Ctx *cx, const BoolChain *c)
{
    Ast *a = pcrec_ast_node(cx, A_BOOL);
    AstSpan *s = a->u.span;
    s->f = pcrec_arena_alloc(&cx->arena, (size_t)c->n * sizeof *s->f);
    for (int i = 0; i < c->n; i++) {
        if (!a->l && !c->op[i].neg) a->l = c->op[i].body;
        else                        s->f[s->n++] = c->op[i];
    }
    s->at = c->amp != NO_POS ? c->amp : c->op[0].at;
    s->flag_at = c->flag_at;
    s->headless = !a->l;
    if (s->headless) a->l = pcrec_ast_node(cx, A_EMPTY);
    pcrec_ast_stamp(a, bool_row(s->f[0].neg ? '~' : '&'), s->at);
    cx->nbools++;
    return a;
}

typedef struct { Ctx *cx; Ast **v; int n, cap; } BoolList;

static void collect(void *ud, const Ast *a)
{
    BoolList *L = ud;
    if (a->k != A_BOOL) return;
    if (L->n == L->cap) {
        int cap = L->cap ? 2 * L->cap : 8;
        Ast **v = pcrec_arena_alloc(&L->cx->arena, (size_t)cap * sizeof *v);
        if (L->n) memcpy(v, L->v, (size_t)L->n * sizeof *v);
        L->v = v;
        L->cap = cap;
    }
    L->v[L->n++] = (Ast *)a;
}

/* The slot of the chain filter `f` consists of, or NULL: its body, or the
 * body of the capture groups around it. */
static Ast **chain_slot(AstFilter *f)
{
    Ast **s = &f->body;
    while ((*s)->k == A_CAP) s = &(*s)->l;
    return (*s)->k == A_BOOL ? s : NULL;
}

/* What one outermost chain collects: its filters, and the earliest inline flag
 * in force at any `&` of it. */
typedef struct { BoolChain ops; size_t flag_at; } FlatChain;

/* Appends filter `f`, or, where it is a whole chain, that chain's operands in
 * pattern order; the chain leaves the tree. Every filter is appended once,
 * however deep its chain stands ([CHECKERS] U7d; r298 F7). */
static void flat_add(Ctx *cx, FlatChain *to, AstFilter f)
{
    Ast **in = f.neg ? NULL : chain_slot(&f);
    if (!in) {
        pcrec_bool_add(cx, &to->ops, f.body, f.neg, f.at);
        return;
    }
    const AstSpan *t = (*in)->u.span;
    Ast *chain = *in;
    int i = 0;
    if (t->flag_at < to->flag_at) to->flag_at = t->flag_at;   /* NO_POS is the largest */
    /* the groups stay, around the chain's first operand */
    if (t->headless) { f.neg = t->f[0].neg; *in = t->f[0].body; i = 1; }
    else             *in = chain->l;
    chain->u.span = NULL;   /* gone from the tree: `finish` skips it */
    pcrec_bool_add(cx, &to->ops, f.body, f.neg, f.at);
    for (; i < t->n; i++) flat_add(cx, to, t->f[i]);
}

/* `A & (B & ~C)` is `A & B & ~C`, exactly (span_row.md "Flattening"): each
 * positive filter of `a` that is a whole chain is replaced by the chain's
 * operands. Its groups stay, around the chain's first operand, so a live
 * capture is still there for row 11 to name.
 *
 * SO A FLATTENED GROUP'S BODY IS NOT THE GROUP'S TEXT: `x&(a&b(?1)?)` leaves
 * group 1 around `a` alone, its other operands beside it. A later reader of
 * "what does group N hold" (a copy of a callee) must not take the A_CAP's
 * child for the answer inside an operand (`AstSpan.flat`; row 4's advice). */
static void flatten(Ctx *cx, Ast *a)
{
    AstSpan *s = a->u.span;
    FlatChain to = { .flag_at = s->flag_at };
    bool any = false;
    PCREC_FILTER_EACH(f, a) any |= !f->neg && chain_slot(f);
    if (!any) return;
    PCREC_FILTER_EACH(f, a) flat_add(cx, &to, *f);
    s->f = to.ops.op;
    s->n = to.ops.n;
    s->flag_at = to.flag_at;
    s->flat = true;
    pcrec_ast_stamp(a, bool_row(s->f[0].neg ? '~' : '&'), a->reg_at);
}

/* Whether chain `a` stands in a filter or a lookaround, where row 1's advice
 * does not hold: the chain it gives is refused in a filter, and a lookbehind
 * cannot hold `.*`. For the refusal's wording only: it walks a nest once per
 * level. */
typedef struct { const Ast *a; bool inside; } LoneAt;
static void lone_seen(void *ud, const Ast *a)
{
    LoneAt *l = ud;
    l->inside |= a == l->a;
}
static void lone_visit(void *ud, const Ast *a)
{
    if (a->k == A_LOOK) pcrec_ast_visit(a->l, lone_seen, ud);
    if (a->k == A_BOOL)
        PCREC_FILTER_EACH(f, a) pcrec_ast_visit(f->body, lone_seen, ud);
}

/* The end of the parse for a pattern with an `&` or a `~`: flattens, then
 * refusal rows 1 and 2, each at its earliest place. `pcrec_ast_visit` lists a
 * node before what it holds, so the first chain met of a nest is the outermost,
 * and it collects the others. */
void pcrec_bool_finish(Ctx *cx, const Ast *root)
{
    if (!cx->nbools) return;
    BoolList L = { cx, NULL, 0, 0 };
    pcrec_ast_visit(root, collect, &L);
    for (int i = 0; i < L.n; i++)
        if (L.v[i]->u.span) flatten(cx, L.v[i]);
    size_t lone = NO_POS, flag = NO_POS;
    const Ast *lone_a = NULL;
    for (int i = 0; i < L.n; i++) {
        const AstSpan *s = L.v[i]->u.span;
        if (!s) continue;
        if (s->headless && s->at < lone) { lone = s->at; lone_a = L.v[i]; }
        if (s->flag_at < flag) flag = s->flag_at;
    }
    if (lone != NO_POS) {
        LoneAt in = { .a = lone_a };
        pcrec_ast_visit(root, lone_visit, &in);
        pcrec_span_refuse(cx, cx->code_def, lone, "'&' needs a part that matches "
                          "text; every part here is a complement",
                          in.inside ? "" : "; for any text except B, write (?s:.*)&~B");
    }
    if (flag != NO_POS)
        pcrec_span_refuse(cx, cx->code_def, flag, "an inline flag is in force "
                          "around '&', which is not supported yet; write it on "
                          "each part that needs it, operands included, as "
                          "(?i:...)", "");
}
