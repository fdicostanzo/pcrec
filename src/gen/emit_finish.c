/* src/gen/emit_finish.c -- [ENG-TDFA] THE FINISH AS C: `<prefix>__groups`, which
 * walks a match the DFA search found from its start to its end and gives the
 * position of each edge of the pattern's moving groups
 * (docs/design/dfa_engine/tag_design.md section 1, "The emitted finish").
 *
 * What it is given is a machine with registers (src/opt/mark_finish.h): each
 * step has a list of register writes, each way to stand at the match's end a
 * reading of the registers. It is written as code (decisions.md D19): a label a
 * state, the registers locals. The states are written by the one writer of such
 * code (src/gen/state_code.c) from the records this file gives it; the readings,
 * the function's head and the bound on its text are this file's. It is ONE
 * function an artifact, never inlined, and it writes one value for each edge into
 * the caller's `moved`; which slot a value goes to is the success writer's
 * (`group_fill_rows[]`, emit_dfa.c).
 *
 * THE BYTES A WALK CANNOT MEET. [match_start, match_end) is a match, so the walk
 * reaches the end: a byte with no step out of a state never comes there. No test
 * is written for one, and each test the writer makes is free to answer either way
 * on it (state_code.h). The end itself is tested in every state all the same, and a
 * state no match can end in traps there: a search and a finish that disagreed would
 * stop, and never read on past the subject.
 *
 * ONLY WHAT A START REACHES is written: the retry's starts lead to states no
 * ordinary walk enters, and an artifact without the retry has none of them. */
#include <string.h>

#include "gen/state_code.h"
#include "opt/mark_finish.h"

typedef struct {
    Ctx                   *cx;
    Scope                 *sc;
    const Dfa             *d;
    const PcrecMarkFinish *f;
    StrBuf                *b;        /* the body */
    uint8_t               *used;     /* by register: something reads it */
    const uint8_t        (*cls)[32]; /* the bytes of each class */
    int                   *op, *opoff;  /* the write lists without the registers nobody reads */
    const char           **reg;      /* the registers' names */
} Fin;

/* `base` plus the constant `k`, as text. */
static const char *plus(const Fin *w, const char *base, int k)
{
    return pcrec_code_plus(&w->cx->arena, base, k);
}

/* ---- the records the writer asks for (state_code.h) ---- */

/* Fills the write lists and the registers' names, once `used` is known. */
static void fill_lists(Fin *w)
{
    const PcrecMarkRegs *r = &w->f->regs;
    Arena *a = &w->cx->arena;
    int n = 0;
    w->op = pcrec_arena_alloc(a, (size_t)(r->opoff[r->nlist] + 1) * sizeof *w->op);
    w->opoff = pcrec_arena_alloc(a, (size_t)(r->nlist + 1) * sizeof *w->opoff);
    w->reg = pcrec_arena_alloc(a, (size_t)(r->nreg + 1) * sizeof *w->reg);
    for (int l = 0; l < r->nlist; l++) {
        w->opoff[l] = n;
        for (int i = r->opoff[l]; i < r->opoff[l + 1]; i += PCREC_MO_CELLS) {
            if (!w->used[r->op[i]]) continue;
            memcpy(w->op + n, r->op + i, PCREC_MO_CELLS * sizeof *w->op);
            n += PCREC_MO_CELLS;
        }
    }
    w->opoff[r->nlist] = n;
    for (int i = 0; i <= r->nreg; i++) w->reg[i] = pcrec_sb_fragf(a, "r%d", i);
}

/* List `l` as a record names it: 0 where nothing it writes is read. */
static int list_of(const Fin *w, int l)
{
    return w->opoff[l] < w->opoff[l + 1] ? l : 0;
}

/* The step of state `t` on cell `cell`. */
static CodeGo step_go(const Fin *w, const DState *t, int cell)
{
    return (CodeGo){ t->tr[cell], list_of(w, pcrec_dfa_step_op(t, cell)) };
}

/* The way to reading `v`; to the trap where it is -1, no match ends here. */
static CodeGo read_go(int v)
{
    return (CodeGo){ v < 0 ? CODE_FAIL : CODE_READ - v, 0 };
}

/* Fills what a walk that stands at the match's end in state `t` reads: one reading,
 * or one by the text's end, the last newline, or the class of the next byte. */
static void end_record(const Fin *w, const DState *t, CodeState *o)
{
    const Dfa *d = w->d;
    const int *read = t->read;
    int one = -1;
    bool same = true;
    for (int c = 0; c < d->ncls + 2; c++) {
        if (read[c] < 0) continue;
        if (one < 0) one = read[c];
        same &= read[c] == one;
    }
    o->end = read_go(same ? one : read[d->ncls + 1]);
    if (same) return;
    const int nl = d->org->has_nl ? d->org->nlcls : -1, last = read[d->ncls];
    if (nl >= 0 && last >= 0 && read[nl] >= 0 && last != read[nl])
        o->has_end_nl = true, o->end_nl = read_go(last);
    for (int c = 0; c < d->ncls; c++) {
        const int v = c == nl && read[c] < 0 ? last : read[c];
        if (v >= 0) pcrec_code_add(o->end_way, &o->nend_way, read_go(v), w->cls[c]);
    }
    if (!o->nend_way) pcrec_code_add(o->end_way, &o->nend_way, read_go(-1), w->cls[0]);
}

/* Fills the record of state `s`: its loop, the match's end, its steps. */
static void state_record(const void *who, int s, CodeState *o)
{
    const Fin *w = who;
    const Dfa *d = w->d;
    const PcrecMarkRegs *r = &w->f->regs;
    const DState *t = &d->st[s];
    const int nl = d->org->has_nl ? d->org->nlcls : -1;
    const uint8_t *in = r->incell + (size_t)s * (size_t)pcrec_dfa_ncell(d);
    if (r->settled[s] >= 0) {
        o->end = read_go(r->settled[s]);
        return;
    }
    for (int c = 0; c < d->ncls; c++) {
        if (r->loop[s] >= 0 && in[c]) {
            pcrec_code_join(o->stay, w->cls[c]);
            o->stay_writes = list_of(w, r->loop[s]);
            continue;
        }
        const int from = c == nl && t->tr[c] < 0 ? d->ncls : c;
        if (t->tr[from] >= 0) pcrec_code_add(o->way, &o->nway, step_go(w, t, from), w->cls[c]);
    }
    /* the last newline has a step of its own, unlike any other newline's */
    const bool own = nl >= 0 && t->tr[d->ncls] >= 0 && t->tr[nl] >= 0 &&
                     (t->tr[d->ncls] != t->tr[nl] ||
                      pcrec_dfa_step_op(t, d->ncls) != pcrec_dfa_step_op(t, nl));
    if (own) o->has_last_nl = true, o->last_nl = step_go(w, t, d->ncls);
    end_record(w, t, o);
}

/* Writes the jump to the state a walk of family `fam` starts in (0 the ordinary
 * one, 1 the retry after an empty match), by the byte before the match. */
static void write_start(const Fin *w, CodeWriter *cw, int fam, const char *ind)
{
    const Dfa *d = w->d;
    const int *start = d->org->start[fam], *op = w->f->regs.startop[fam];
    CodeWay *way = pcrec_scope_calloc(w->sc, (size_t)d->ncls + 1, sizeof *way);
    CodeWay zero = { .go = { start[0], list_of(w, op[0]) } };
    CodeStart c[2];
    int n = 0, nway = 0;
    if (start[0] >= 0) c[n++] = (CodeStart){ CODE_AT_ZERO, 1, &zero };
    for (int k = 0; k < d->ncls; k++) {
        const int a = 1 + d->catom[k];
        if (start[a] >= 0)
            pcrec_code_add(way, &nway, (CodeGo){ start[a], list_of(w, op[a]) }, w->cls[k]);
    }
    if (nway) c[n++] = (CodeStart){ CODE_AT_OTHER, nway, way };
    pcrec_code_start(cw, c, n, ind);
    pcrec_scope_free(w->sc, way);
}

/* Refuses the pattern where the walk's text alone is over a limit on the emitted
 * text: no rung of the size ladder shortens the walk, so no other attempt could
 * ship (review r418 F2). What is written so far is a lower bound of the artifact's
 * code, and so of its source. */
static void stop_if_too_long(const Fin *w)
{
    static const struct { int id; const char *option; } limits[] = {
        { PCREC_LIMIT_ID(PCREC_MAX_VM_EMIT_CODE_BYTES), "--max-emit-code-bytes" },
        { PCREC_LIMIT_ID(PCREC_MAX_EMIT_BYTES),         "--max-emit-bytes" },
    };
    for (size_t i = 0; i < sizeof limits / sizeof *limits; i++) {
        const unsigned long long cap = pcrec_limit_value(w->cx, limits[i].id);
        if (w->b->len > cap)
            pcrec_mark_finish_refuse(w->cx, w->f,
                pcrec_sb_fragf(&w->cx->arena, "the code that finds them is over a limit "
                               "(%llu bytes, %s)", cap, limits[i].option));
    }
}

/* Writes reading `v`: the value of each edge, then the return. */
static void write_reading(Fin *w, int v)
{
    const PcrecMarkRegs *r = &w->f->regs;
    pcrec_sb_printf(w->b, "end%d:\n", v);
    for (int i = r->valoff[v], e = 0; i < r->valoff[v + 1]; i += PCREC_MV_CELLS, e++) {
        const int *c = r->val + i;
        const char *t = c[PCREC_MV_KIND] == PCREC_MV_UNSET ? "PCREC_UNSET"
                      : c[PCREC_MV_KIND] == PCREC_MV_END   ? plus(w, "match_end", -c[PCREC_MV_K])
                      : c[PCREC_MV_KIND] == PCREC_MV_START ? plus(w, "match_start", c[PCREC_MV_K])
                      : plus(w, w->reg[c[PCREC_MV_SRC]], c[PCREC_MV_K]);
        pcrec_sb_printf(w->b, "    moved[%d] = %s;\n", e, t);
    }
    pcrec_sb_puts(w->b, "    return;\n");
}

/* Marks the registers that something a start of the families `first..last`
 * reaches reads: a reading, or a write of a register that is read. */
static void find_used(Fin *w, int first, int last)
{
    const Dfa *d = w->d;
    const PcrecMarkRegs *r = &w->f->regs;
    const int ncell = pcrec_dfa_ncell(d);
    uint8_t *list = pcrec_scope_calloc(w->sc, (size_t)r->nlist, 1);
    uint8_t *seen = pcrec_scope_calloc(w->sc, (size_t)d->n, 1);
    int *q = pcrec_scope_malloc(w->sc, (size_t)d->n * sizeof *q), nq = 0;
#define REACH(S) do { if (!seen[S]) { seen[S] = 1; q[nq++] = (S); } } while (0)
#define READS(V) do { for (int j_ = r->valoff[V]; j_ < r->valoff[(V) + 1]; j_ += PCREC_MV_CELLS) \
        if (r->val[j_] == PCREC_MV_REG) w->used[r->val[j_ + PCREC_MV_SRC]] = 1; } while (0)
    for (int f = first; f <= last; f++)
        for (int k = 0; k <= d->natoms; k++)
            if (d->org->start[f][k] >= 0) {
                REACH(d->org->start[f][k]);
                list[r->startop[f][k]] = 1;
            }
    for (int i = 0; i < nq; i++) {
        const DState *t = &d->st[q[i]];
        if (r->settled[q[i]] >= 0) {
            READS(r->settled[q[i]]);
            continue;
        }
        for (int c = 0; c < d->ncls + 2; c++)
            if (t->read[c] >= 0) READS(t->read[c]);
        for (int c = 0; c < ncell; c++)
            if (t->tr[c] >= 0) {
                REACH(t->tr[c]);
                list[pcrec_dfa_step_op(t, c)] = 1;
            }
    }
#undef READS
#undef REACH
    /* and what is copied into one of those: the copies by the register they
     * write, each looked at once */
    int *by = pcrec_scope_calloc(w->sc, (size_t)r->nreg + 3, sizeof *by), ncopy = 0;
    for (int l = 0; l < r->nlist; l++)
        for (int i = r->opoff[l]; list[l] && i < r->opoff[l + 1]; i += PCREC_MO_CELLS)
            if (r->op[i + 1] == PCREC_MO_REG) by[r->op[i] + 2]++, ncopy++;
    for (int i = 2; i < r->nreg + 3; i++) by[i] += by[i - 1];
    int *from = pcrec_scope_malloc(w->sc, (size_t)(ncopy + 1) * sizeof *from);
    for (int l = 0; l < r->nlist; l++)
        for (int i = r->opoff[l]; list[l] && i < r->opoff[l + 1]; i += PCREC_MO_CELLS)
            if (r->op[i + 1] == PCREC_MO_REG) from[by[r->op[i] + 1]++] = r->op[i + 2];
    int *todo = pcrec_scope_malloc(w->sc, (size_t)(r->nreg + 1) * sizeof *todo), n = 0;
    for (int i = 0; i <= r->nreg; i++)
        if (w->used[i]) todo[n++] = i;
    for (int i = 0; i < n; i++)
        for (int k = by[todo[i]]; k < by[todo[i] + 1]; k++)
            if (!w->used[from[k]]) {
                w->used[from[k]] = 1;
                todo[n++] = from[k];
            }
    pcrec_scope_free(w->sc, todo);
    pcrec_scope_free(w->sc, from);
    pcrec_scope_free(w->sc, by);
    pcrec_scope_free(w->sc, q);
    pcrec_scope_free(w->sc, seen);
    pcrec_scope_free(w->sc, list);
}

/* The families of starts this artifact's callers use: 0 the ordinary one, which
 * a compound leaves to its parts; 1 the retry's, where there is a retry. */
static void families(Ctx *cx, int *first, int *last)
{
    *first = cx->job->comp_shell ? 1 : 0;
    *last = pcrec_entry_emitted(cx, PCREC_ENTRY_RETRY) ? 1 : 0;
}

void pcrec_emit_finish_call(Ctx *cx, StrBuf *c, const PcrecSuccess *s, const char *ind)
{
    const PcrecMarkFinish *f = cx->job->finish;
    int first, last;
    families(cx, &first, &last);
    if (!s->subject || !s->length)
        pcrec_ctx_fail(cx, 0, "internal error: a success site writes moving groups "
                       "and names no subject to find them in");
    pcrec_sb_printf(c,
        "%sptrdiff_t moved[%d];\n"
        "%s%s__groups(%s, (ptrdiff_t)%s, (ptrdiff_t)%s, (ptrdiff_t)%s, moved%s);\n",
        ind, 2 * f->nmoving, ind, cx->opt->prefix, s->subject, s->length, s->start, s->end,
        first == last ? "" : s->retry ? ", 1" : ", 0");
}

void pcrec_emit_finish(Ctx *cx, StrBuf *c)
{
    const PcrecMarkFinish *f = cx->job->finish;
    const Dfa *d = &cx->job->fdfa;
    int first, last;
    families(cx, &first, &last);
    const bool retry = first < last;     /* it has to be told which */
    Scope sc = pcrec_scope_open(&cx->arena);
    StrBuf defs = pcrec_sb_scratch(&cx->arena), b = pcrec_sb_scratch(&cx->arena);
    uint8_t *used = pcrec_scope_calloc(&sc, (size_t)f->regs.nreg + 1, 1);
    Fin w = { .cx = cx, .sc = &sc, .d = d, .f = f, .b = &b, .used = used,
              .cls = pcrec_code_classes(&cx->arena, d->clsmap, d->ncls) };
    find_used(&w, first, last);
    fill_lists(&w);
    const CodeMachine m = {
        .cx = cx, .nstate = d->n, .nreading = f->regs.nreading, .ncls = d->ncls, .cls = w.cls,
        .op = w.op, .opoff = w.opoff, .nlist = f->regs.nlist, .reg = w.reg,
        .end = "match_end", .text_end = "subject_length", .start = "match_start",
        .fail = "lost", .stem = pcrec_sb_fragf(&cx->arena, "%s__groups", cx->opt->prefix),
        .state = state_record, .who = &w };
    CodeOut out = { .defs = &defs, .b = &b };
    CodeWriter *cw = pcrec_code_open(&m, &out);

    if (retry) {
        pcrec_sb_puts(&b, "    if (retry) {\n");
        write_start(&w, cw, 1, "        ");
        pcrec_sb_puts(&b, "    }\n");
    }
    write_start(&w, cw, first, "    ");
    while (pcrec_code_next(cw)) stop_if_too_long(&w);
    for (int i = 0; i < out.nreading; i++) write_reading(&w, out.reading[i]);
    stop_if_too_long(&w);
    if (out.failed) pcrec_sb_puts(&b, "lost:\n    __builtin_trap();\n");

    pcrec_tbl_emit(cx, c);
    if (defs.len) pcrec_sb_puts(c, defs.p);
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* The groups whose place moves with the text. The search found a match,\n"
        "   [match_start, match_end); this walks it once more and gives the position\n"
        "   of each edge of those groups, two to a group. It is one function for all\n"
        "   its callers, whose code the search would otherwise share registers with. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "static %svoid %s__groups(const unsigned char *subject, ptrdiff_t subject_length,\n"
        "                         ptrdiff_t match_start, ptrdiff_t match_end, ptrdiff_t *moved%s)\n"
        "{\n"
        "    ptrdiff_t at = match_start;\n",
        pcrec_attr_text(PCREC_ATTR_NOINLINE), cx->opt->prefix, retry ? ", int retry" : "");
    /* No walk reads a register before it writes it. But gcc takes every jump by a table
     * for one that may go to every label, and would warn of a read it cannot rule out. */
    for (int i = 0; i <= f->regs.nreg; i++)
        if (w.used[i]) pcrec_sb_printf(c, "    ptrdiff_t r%d%s;\n", i, out.tables ? " = 0" : "");
    pcrec_sb_puts(c, "    (void)subject; (void)subject_length; (void)match_end; (void)moved; (void)at;\n");
    pcrec_sb_puts(c, b.p);
    pcrec_sb_puts(c, "}\n\n");
    cx->job->finish_len = b.len;
    pcrec_scope_close(&sc);
}
