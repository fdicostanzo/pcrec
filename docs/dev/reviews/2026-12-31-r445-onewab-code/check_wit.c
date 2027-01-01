/* tests/core/state_code_check.c -- the one writer of a DFA written as code
 * (src/gen/state_code.c) against machines described by hand, below any compile.
 *
 * `state_code_check text` prints each machine below as a C function; state_code_check.py
 * compiles them and asks python's `re` for the answers. The machines use what no
 * customer of today does and the design promises (one_writer_design.md section 2):
 * CODE_DONE, a write before a byte, a write behind a loop beside one, a write at
 * the end, a start by `from`.
 *
 * `state_code_check refuse` hands the writer records that break a promise of
 * state_code.h, with `--harness=state-records` set: each has to be refused, by its
 * own reason, and the whole machines not. */
#include <setjmp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "gen/state_code.h"
#include "opt/mark_regs.h"

enum { A, B, COMMA, NL, REST, NCLS };
enum { BIT_A = 1 << A, BIT_B = 1 << B, BIT_COMMA = 1 << COMMA, BIT_NL = 1 << NL,
       BIT_REST = 1 << REST, ALL = (1 << NCLS) - 1, WORD = BIT_A | BIT_B };

/* the write lists: `last` is register 0, `r0` register 1 */
enum { L_NONE, L_LAST, L_LAST1, L_LAST2, L_R02, NLIST };
static const int ops[] = {
    0, PCREC_MO_POS, 0, 0,    /* last = at */
    0, PCREC_MO_POS, 0, -1,   /* last = at - 1 */
    0, PCREC_MO_POS, 0, -2,
    1, PCREC_MO_POS, 0, -2,   /* r0 = at - 2 */
};
static const int opoff[NLIST + 1] = { 0, 0, 4, 8, 12, 16 };
static const char *const regs[] = { "last", "r0" };

/* A state by hand: classes as bits. */
typedef struct { int classes; CodeGo go; } HWay;
typedef struct {
    int    stay, stay_writes;
    CodeGo end;
    HWay   end_way[3];
    HWay   last_nl;     /* `classes` != 0: there is one */
    int    writes;
    HWay   way[4];
} HState;
typedef struct {
    const char *name;
    int         nstate;
    HState      st[4];
    int         start[3];   /* at 0, at `from`, elsewhere: a state or CODE_FAIL */
} Machine;

static const uint8_t (*cls)[32];

static void set_of(uint8_t set[32], int classes)
{
    for (int c = 0; c < NCLS; c++)
        if (classes >> c & 1) pcrec_code_join(set, cls[c]);
}

static void add(CodeWay *way, int *n, const HWay *h, int most)
{
    for (int i = 0; i < most && h[i].classes; i++) {
        way[*n].go = h[i].go;
        set_of(way[(*n)++].in, h[i].classes);
    }
}

static void fill(const void *who, int s, CodeState *o)
{
    const HState *h = &((const Machine *)who)->st[s];
    set_of(o->stay, h->stay);
    o->stay_writes = h->stay_writes;
    o->end = h->end;
    o->writes = h->writes;
    if (h->last_nl.classes) o->has_last_nl = true, o->last_nl = h->last_nl.go;
    add(o->way, &o->nway, h->way, 4);
    add(o->end_way, &o->nend_way, h->end_way, 3);
}

#define FAIL_ { CODE_FAIL, 0 }
#define DONE_ { CODE_DONE, 0 }
static const Machine machines[] = {
    /* ^([ab]+),([ab]+)$, group 1's end in r0: the design's first table of section 5 */
    { "groups", 4, {
        { .end = FAIL_, .way = { { WORD, { 1, 0 } }, { ALL & ~WORD, FAIL_ } } },
        { .stay = WORD, .end = FAIL_, .way = { { BIT_COMMA, { 2, 0 } }, { ALL & ~WORD & ~BIT_COMMA, FAIL_ } } },
        { .end = FAIL_, .way = { { WORD, { 3, L_R02 } }, { ALL & ~WORD, FAIL_ } } },
        { .stay = WORD, .end = { CODE_DONE, L_LAST }, .last_nl = { BIT_NL, { CODE_DONE, L_LAST1 } },
          .way = { { ALL & ~WORD, FAIL_ } } } },
      { 0, CODE_FAIL, CODE_FAIL } },
    /* ^ab?: the rows `after-writes` and `with-the-way` */
    { "ends", 3, {
        { .end = DONE_, .way = { { BIT_A, { 1, 0 } }, { ALL & ~BIT_A, DONE_ } } },
        { .writes = L_LAST, .end = { CODE_DONE, L_LAST }, .way = { { BIT_B, { 2, 0 } }, { ALL & ~BIT_B, DONE_ } } },
        { .writes = L_LAST, .end = { CODE_DONE, L_LAST }, .way = { { ALL, DONE_ } } } },
      { 0, CODE_FAIL, CODE_FAIL } },
    /* ^a+(?!\Z): the end writes nothing, a byte after the loop does, and the loop passed over one */
    { "behind", 2, {
        { .end = DONE_, .way = { { BIT_A, { 1, 0 } }, { ALL & ~BIT_A, DONE_ } } },
        { .stay = BIT_A, .stay_writes = L_LAST1, .writes = L_LAST, .end = DONE_, .way = { { ALL & ~BIT_A, DONE_ } } } },
      { 0, CODE_FAIL, CODE_FAIL } },
    /* ^a(?=\Z|,): the end by the byte that follows, and a way that writes one back */
    { "follows", 2, {
        { .end = DONE_, .way = { { BIT_A, { 1, 0 } }, { ALL & ~BIT_A, DONE_ } } },
        { .end = { CODE_DONE, L_LAST }, .way = { { BIT_COMMA, { CODE_DONE, L_LAST1 } }, { ALL & ~BIT_COMMA, DONE_ } } } },
      { 0, CODE_FAIL, CODE_FAIL } },
    /* at 0 [ab], at `from` a, elsewhere b */
    { "starts", 4, {
        { .end = DONE_, .way = { { WORD, { 3, 0 } }, { ALL & ~WORD, DONE_ } } },
        { .end = DONE_, .way = { { BIT_A, { 3, 0 } }, { ALL & ~BIT_A, DONE_ } } },
        { .end = DONE_, .way = { { BIT_B, { 3, 0 } }, { ALL & ~BIT_B, DONE_ } } },
        { .writes = L_LAST, .end = { CODE_DONE, L_LAST }, .way = { { ALL, DONE_ } } } },
      { 0, 1, 2 } },
    { "atend", 3, {
        { .end = { CODE_DONE, L_LAST }, .way = { { ALL, { 1, 0 } } } },
        { .end = { CODE_DONE, L_LAST }, .way = { { ALL, { 2, 0 } } } },
        { .end = { CODE_DONE, L_LAST }, .way = { { ALL, DONE_ } } } },
      { 0, CODE_FAIL, CODE_FAIL } },
    { "before", 3, {
        { .writes = L_LAST, .end = DONE_, .way = { { ALL, { 1, 0 } } } },
        { .writes = L_LAST, .end = DONE_, .way = { { ALL, { 2, 0 } } } },
        { .writes = L_LAST, .end = DONE_, .way = { { ALL, DONE_ } } } },
      { 0, CODE_FAIL, CODE_FAIL } },
    { "firstway", 2, {
        { .end = DONE_, .way = { { ALL & ~BIT_B, DONE_ }, { BIT_B, { 1, 0 } } } },
        { .writes = L_LAST, .end = { CODE_DONE, L_LAST }, .way = { { ALL, DONE_ } } } },
      { 0, CODE_FAIL, CODE_FAIL } },
    { "waywrites", 1, {
        { .end = DONE_, .way = { { ALL, { CODE_DONE, L_LAST1 } } } } },
      { 0, CODE_FAIL, CODE_FAIL } },
};
#define NMACHINE ((int)(sizeof machines / sizeof *machines))

/* Records that break a promise, and the reason that has to be given. */
static const struct { const char *why; Machine m; } broken[] = {
    { "a byte takes two ways", { "b", 1, { { .end = DONE_, .way = { { WORD, DONE_ }, { ALL & ~BIT_A, FAIL_ } } } }, { 0, 0, 0 } } },
    { "a byte takes two ways", { "b", 1, { { .end = DONE_, .end_way = { { WORD, DONE_ }, { BIT_A, FAIL_ } }, .way = { { ALL, DONE_ } } } }, { 0, 0, 0 } } },
    { "a byte stays and takes a way", { "b", 1, { { .stay = BIT_A, .end = DONE_, .way = { { ALL, DONE_ } } } }, { 0, 0, 0 } } },
    { "a jump to a place there is none of", { "b", 1, { { .end = DONE_, .way = { { ALL, { 1, 0 } } } } }, { 0, 0, 0 } } },
    { "a jump to a place there is none of", { "b", 1, { { .end = { CODE_READ, 0 }, .way = { { ALL, DONE_ } } } }, { 0, 0, 0 } } },
    { "a jump to a place there is none of", { "b", 1, { { .end = { CODE_DONE - 1, 0 } } }, { 0, 0, 0 } } },
    { "a write list there is none of", { "b", 1, { { .end = DONE_, .writes = NLIST, .way = { { ALL, DONE_ } } } }, { 0, 0, 0 } } },
    { "it writes behind a loop it has not", { "b", 1, { { .stay_writes = L_LAST, .end = DONE_, .way = { { ALL, DONE_ } } } }, { 0, 0, 0 } } },
    { "it says what a byte does and has no way for one", { "b", 1, { { .writes = L_LAST, .end = DONE_ } }, { 0, 0, 0 } } },
};
#define NBROKEN ((int)(sizeof broken / sizeof *broken))

/* Writes `m` as a function to `f`, NULL: nowhere. The writer's refusal, or "". */
static const char *one(const Machine *m, FILE *f)
{
    static char why[sizeof ((pcrec_error *)0)->msg];
    Ctx *cx = calloc(1, sizeof *cx);
    pcrec_options opt;
    pcrec_error err = { 0 };
    const PcrecHarnessOptions harness = { .state_records = 1 };
    PcrecEmitIn in = { .harness = &harness };
    if (!cx || !(cx->job = calloc(1, sizeof(Job)))) exit(3);
    pcrec_default_options(&opt);
    cx->opt = &opt;
    cx->err = &err;
    cx->arena.cx = cx;
    cx->user_prefix = "t";
    cx->emit_in = &in;
    why[0] = 0;
    if (setjmp(cx->jb)) {
        snprintf(why, sizeof why, "%s", err.msg[0] ? err.msg : "refused without a word");
    } else {
        uint8_t map[256];
        memset(map, REST, sizeof map);
        map['a'] = A, map['b'] = B, map[','] = COMMA, map['\n'] = NL;
        cls = pcrec_code_classes(&cx->arena, map, NCLS);
        StrBuf defs = pcrec_sb_scratch(&cx->arena), b = pcrec_sb_scratch(&cx->arena);
        const CodeMachine cm = {
            .cx = cx, .nstate = m->nstate, .ncls = NCLS, .cls = cls, .op = ops, .opoff = opoff,
            .nlist = NLIST, .reg = regs, .end = "end", .text_end = "end", .start = "start",
            .from = "from", .fail = "none", .done = "done",
            .stem = pcrec_sb_fragf(&cx->arena, "t_%s", m->name), .state = fill, .who = m };
        CodeOut out = { .defs = &defs, .b = &b };
        CodeWriter *w = pcrec_code_open(&cm, &out);
        CodeWay way[3] = { { .go = { m->start[0], 0 } }, { .go = { m->start[1], 0 } }, { .go = { m->start[2], 0 } } };
        CodeStart c[3] = { { CODE_AT_ZERO, 1, &way[0] }, { CODE_AT_FROM, 1, &way[1] }, { CODE_AT_OTHER, 1, &way[2] } };
        pcrec_code_start(w, c, 3, "    ");
        while (pcrec_code_next(w)) ;
        if (f) {
            StrBuf t = pcrec_sb_scratch(&cx->arena);
            pcrec_tbl_emit(cx, &t);
            fprintf(f, "%s%s\nlong %s(const unsigned char *subject, long end, long start, long from, long *group)\n{\n"
                    "    long at = start, last = -1, r0 = -1;\n    (void)from;\n%s", t.len ? t.p : "", defs.len ? defs.p : "", m->name, b.p);
            if (out.failed) fprintf(f, "none:\n    return -1;\n");
            fprintf(f, "done:\n    *group = r0;\n    return last;\n}\n\n");
        }
    }
    pcrec_arena_free(&cx->arena);
    free(cx->job);
    free(cx);
    return why;
}

int main(int argc, char **argv)
{
    int fails = 0;
    if (argc == 2 && !strcmp(argv[1], "text")) {
        printf("typedef __PTRDIFF_TYPE__ ptrdiff_t;\n");
        for (int i = 0; i < NMACHINE; i++) {
            const char *why = one(&machines[i], stdout);
            if (*why) fprintf(stderr, "machine %s: %s\n", machines[i].name, why), fails++;
        }
        return fails != 0;
    }
    if (argc != 2 || strcmp(argv[1], "refuse")) return 2;
    for (int i = 0; i < NMACHINE; i++) {
        const char *why = one(&machines[i], NULL);
        printf("%s: machine %s is taken%s%s\n", *why ? "FAIL" : "PASS", machines[i].name, *why ? ": " : "", why);
        fails += *why != 0;
    }
    for (int i = 0; i < NBROKEN; i++) {
        const char *why = one(&broken[i].m, NULL);
        const bool good = strstr(why, broken[i].why) != NULL;
        printf("%s: broken record %d is refused: %s%s%s\n", good ? "PASS" : "FAIL", i, broken[i].why,
               good ? "" : "; it said: ", good ? "" : why);
        fails += !good;
    }
    return fails != 0;
}
