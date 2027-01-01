/* tests/core/state_code_check.c -- the one writer of a DFA written as code
 * (src/gen/state_code.c) against machines described by hand, below any compile.
 *
 * `state_code_check text` prints each machine below as a C function; state_code_check.py
 * compiles them and asks python's `re` for the answers. The machines use what no
 * customer of today does and the design promises (one_writer_design.md section 2):
 * CODE_DONE, a write before a byte, a write behind a loop beside one, a write at
 * the end, a '\n' that leaves where the rest of its class stays, a start by `from`.
 *
 * `state_code_check refuse` hands the writer records that break a promise of
 * state_code.h, with `--harness=state-records` set: each has to be refused, by its
 * own reason and under its own name, and the whole machines not. There is a record
 * for each clause of the check (review r445 F8). */
#include <setjmp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "gen/state_code.h"
#include "opt/mark_regs.h"

enum { A, B, COMMA, NL, X, REST, NCLS };      /* 'x' and the other bytes go together (BIT_REST) but where a machine says BIT_X */
enum { BIT_A = 1 << A, BIT_B = 1 << B, BIT_COMMA = 1 << COMMA, BIT_NL = 1 << NL,
       BIT_X = 1 << X, NOT_X = 1 << REST, BIT_REST = BIT_X | NOT_X, ALL = (1 << NCLS) - 1, WORD = BIT_A | BIT_B,
       ONE_NL = 1 << NCLS, REST_LESS_NL = 1 << (NCLS + 1),     /* parts of REST where it holds '\n' (`joined`) */
       A_LESS_NL = 1 << (NCLS + 2) };      /* .. and of A where that does (`joined_a`) */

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
    HWay   end_nl;      /* `classes` != 0: there is one */
    HWay   end_way[3];
    HWay   last_nl;     /* the same */
    int    writes;
    HWay   way[5];
} HState;
typedef struct { CodeWhere where; HWay way[3]; } HStart;
typedef struct {
    const char *name;
    int         nstate;
    HState      st[4];
    int         start[3];   /* at 0, at `from`, elsewhere: a state or CODE_FAIL */
    bool        joined;     /* '\n' is in the class of the rest */
    bool        joined_a;   /* .. of 'a' */
    bool        no_fail, no_done, no_from;      /* the name is not given */
    bool        every_byte; /* the customer says that any byte can come */
    bool        by_cases;   /* starts by these instead */
    int         ncase;
    HStart      cases[2];
} Machine;

static const uint8_t (*cls)[32];

static void set_of(uint8_t set[32], int classes)
{
    for (int c = 0; c < NCLS; c++)
        if (classes >> c & 1) pcrec_code_join(set, cls[c]);
    uint8_t nl[32] = { 0 }, less[32], a[32];
    nl['\n' >> 3] = 1u << ('\n' & 7);
    for (int i = 0; i < 32; i++) less[i] = cls[REST][i] & (uint8_t)~nl[i], a[i] = cls[A][i] & (uint8_t)~nl[i];
    if (classes & ONE_NL) pcrec_code_join(set, nl);
    if (classes & REST_LESS_NL) pcrec_code_join(set, less), pcrec_code_join(set, cls[X]);
    if (classes & A_LESS_NL) pcrec_code_join(set, a);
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
    if (h->end_nl.classes) o->has_end_nl = true, o->end_nl = h->end_nl.go;
    add(o->way, &o->nway, h->way, 5);
    add(o->end_way, &o->nend_way, h->end_way, 3);
}

#define FAIL_ { CODE_FAIL, 0 }
#define DONE_ { CODE_DONE, 0 }
#define FEW_WAYS .end = DONE_, .way = { { BIT_B, { 1, 0 } }, { BIT_COMMA, { CODE_DONE, L_LAST } }, { ONE_NL, { 2, 0 } }, { BIT_X, { CODE_DONE, L_LAST1 } }, { NOT_X, DONE_ }
#define FEW_REST \
        { .writes = L_LAST, .end = { CODE_DONE, L_LAST }, .way = { { WORD | BIT_COMMA | BIT_REST | ONE_NL, DONE_ } } }, \
        { .end = DONE_, .way = { { BIT_B, { 1, 0 } }, { BIT_A | BIT_COMMA | BIT_REST | ONE_NL, DONE_ } } }
static const Machine machines[] = {
    /* ^([ab]+),([ab]+)$, group 1's end in r0: the design's first table of section 5 */
    { "groups", 4, {
        { .end = FAIL_, .way = { { WORD, { 1, 0 } }, { ALL & ~WORD, FAIL_ } } },
        { .stay = WORD, .end = FAIL_, .way = { { BIT_COMMA, { 2, 0 } }, { ALL & ~WORD & ~BIT_COMMA, FAIL_ } } },
        { .end = FAIL_, .way = { { WORD, { 3, L_R02 } }, { ALL & ~WORD, FAIL_ } } },
        { .stay = WORD, .end = { CODE_DONE, L_LAST }, .last_nl = { BIT_NL, { CODE_DONE, L_LAST1 } },
          .way = { { ALL & ~WORD, FAIL_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* ^ab?: the texts of the rows `after-writes` and `with-the-way`; the longer row answers the same */
    { "ends", 3, {
        { .end = DONE_, .way = { { BIT_A, { 1, 0 } }, { ALL & ~BIT_A, DONE_ } } },
        { .writes = L_LAST, .end = { CODE_DONE, L_LAST }, .way = { { BIT_B, { 2, 0 } }, { ALL & ~BIT_B, DONE_ } } },
        { .writes = L_LAST, .end = { CODE_DONE, L_LAST }, .way = { { ALL, DONE_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* ^a+(?!\Z): the end writes nothing, a byte after the loop does, and the loop passed over one */
    { "behind", 2, {
        { .end = DONE_, .way = { { BIT_A, { 1, 0 } }, { ALL & ~BIT_A, DONE_ } } },
        { .stay = BIT_A, .stay_writes = L_LAST1, .writes = L_LAST, .end = DONE_, .way = { { ALL & ~BIT_A, DONE_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* ^a(?=\Z|,): the text's end writes, and so does the way of one byte, one back */
    { "follows", 2, {
        { .end = DONE_, .way = { { BIT_A, { 1, 0 } }, { ALL & ~BIT_A, DONE_ } } },
        { .end = { CODE_DONE, L_LAST }, .way = { { BIT_COMMA, { CODE_DONE, L_LAST1 } }, { ALL & ~BIT_COMMA, DONE_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* at 0 [ab], at `from` a, elsewhere b */
    { "starts", 4, {
        { .end = DONE_, .way = { { WORD, { 3, 0 } }, { ALL & ~WORD, DONE_ } } },
        { .end = DONE_, .way = { { BIT_A, { 3, 0 } }, { ALL & ~BIT_A, DONE_ } } },
        { .end = DONE_, .way = { { BIT_B, { 3, 0 } }, { ALL & ~BIT_B, DONE_ } } },
        { .writes = L_LAST, .end = { CODE_DONE, L_LAST }, .way = { { ALL, DONE_ } } } },
      .start = { 0, 1, 2 } },
    /* at 0 [ab], elsewhere the same behind a letter and nothing behind another byte: the case at 0 goes where the first way of
     * the next one goes, and still stands in front of it: behind it the byte before the text would be asked (review r453 F4) */
    { "zerofirst", 2, {
        { .end = DONE_, .way = { { WORD, { 1, 0 } }, { ALL & ~WORD, DONE_ } } },
        { .writes = L_LAST, .end = { CODE_DONE, L_LAST }, .way = { { ALL, DONE_ } } } },
      .by_cases = true, .ncase = 2,
      .cases = { { CODE_AT_ZERO, { { ALL, { 0, 0 } } } }, { CODE_AT_OTHER, { { WORD, { 0, 0 } }, { ALL & ~WORD, DONE_ } } } } },
    /* (?s)^.{0,2}\Z: states that differ in the byte alone, whose end writes: no line of steps (review r445 F6) */
    { "atend", 3, {
        { .end = { CODE_DONE, L_LAST }, .way = { { ALL, { 1, 0 } } } },
        { .end = { CODE_DONE, L_LAST }, .way = { { ALL, { 2, 0 } } } },
        { .end = { CODE_DONE, L_LAST }, .way = { { ALL, DONE_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* the same, of a customer that says any byte can come: every state and the start leave none out */
    { "everybyte", 3, {
        { .end = { CODE_DONE, L_LAST }, .way = { { ALL, { 1, 0 } } } },
        { .end = { CODE_DONE, L_LAST }, .way = { { WORD, { 2, 0 } }, { ALL & ~WORD, { 2, 0 } } } },
        { .stay = BIT_NL, .end = { CODE_DONE, L_LAST }, .way = { { ALL & ~BIT_NL, DONE_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL }, .every_byte = true },
    /* (?s)^.{0,2}(?=.): the same, and they write before a byte */
    { "before", 3, {
        { .writes = L_LAST, .end = DONE_, .way = { { ALL, { 1, 0 } } } },
        { .writes = L_LAST, .end = DONE_, .way = { { ALL, { 2, 0 } } } },
        { .writes = L_LAST, .end = DONE_, .way = { { ALL, DONE_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* (?s)^()....: a line stops behind a step that writes */
    { "marked", 4, {
        { .end = FAIL_, .way = { { ALL, { 1, 0 } } } },
        { .end = FAIL_, .way = { { ALL, { 2, L_R02 } } } },
        { .end = FAIL_, .way = { { ALL, { 3, 0 } } } },
        { .end = FAIL_, .way = { { ALL, { CODE_DONE, L_LAST } } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* ^b: the way to the end's place is not the only one */
    { "firstway", 2, {
        { .end = DONE_, .way = { { ALL & ~BIT_B, DONE_ }, { BIT_B, { 1, 0 } } } },
        { .writes = L_LAST, .end = { CODE_DONE, L_LAST }, .way = { { ALL, DONE_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* (?s)^(?=.): the only way goes to the end's place, and writes */
    { "waywrites", 1, {
        { .end = DONE_, .way = { { ALL, { CODE_DONE, L_LAST1 } } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* (?s)^a.*: every byte stays, and what the state writes before a byte is idle */
    { "whole", 2, {
        { .end = DONE_, .way = { { BIT_A, { 1, 0 } }, { ALL & ~BIT_A, DONE_ } } },
        { .stay = ALL, .writes = L_LAST, .end = { CODE_DONE, L_LAST } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* ^a(?!\n?\Z): neither the end nor the last newline sees what is written before a byte */
    { "notlast", 2, {
        { .end = DONE_, .way = { { BIT_A, { 1, 0 } }, { ALL & ~BIT_A, DONE_ } } },
        { .writes = L_LAST, .end = DONE_, .last_nl = { BIT_NL, DONE_ }, .way = { { ALL, DONE_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* ^[^,a]*$\n: '\n' leaves by a way, its class stays, and a `switch` tells the ways apart */
    { "lastline", 1, {
        { .stay = BIT_B | REST_LESS_NL, .end = DONE_, .last_nl = { ONE_NL, { CODE_DONE, L_LAST } },
          .way = { { BIT_A, FAIL_ }, { BIT_COMMA, DONE_ }, { ONE_NL, { 0, 0 } } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL }, .joined = true },
    /* ^a*(?:b|,|\nb|(?=x)): one byte stays beside five ways, and the `switch` sends it back */
    { "fewstay", 3, { { .stay = BIT_A, FEW_WAYS } }, FEW_REST },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* the same where '\n' is of the class of 'a' and goes elsewhere: a `switch` over classes cannot tell them apart */
    { "fewshared", 3, { { .stay = A_LESS_NL, FEW_WAYS } }, FEW_REST },
      .start = { 0, CODE_FAIL, CODE_FAIL }, .joined_a = true },
    /* ^[ab]* up to a range's end short of the text's: by the byte that follows (state_code_check.py says what is right) */
    { "rangeway", 1, {
        { .stay = WORD, .end = { CODE_DONE, L_LAST },
          .end_way = { { WORD | BIT_REST, FAIL_ }, { BIT_COMMA, { CODE_DONE, L_LAST2 } }, { BIT_NL, { CODE_DONE, L_LAST1 } } },
          .way = { { ALL & ~WORD, FAIL_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* .. by the last newline alone */
    { "rangenl", 1, {
        { .stay = WORD, .end = { CODE_DONE, L_LAST }, .end_nl = { BIT_NL, { CODE_DONE, L_LAST1 } },
          .way = { { ALL & ~WORD, FAIL_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
    /* ^[ab\n]*$ over a range: a '\n' comes back, in the loop, but the text's last one, which ends the walk before it; the range's last is neither */
    { "rangeback", 1, {
        { .stay = WORD, .end = { CODE_DONE, L_LAST }, .last_nl = { BIT_NL, { CODE_DONE, L_LAST1 } },
          .way = { { BIT_NL, { 0, 0 } }, { ALL & ~WORD & ~BIT_NL, FAIL_ } } } },
      .start = { 0, CODE_FAIL, CODE_FAIL } },
};
#define NMACHINE ((int)(sizeof machines / sizeof *machines))

/* A machine of one state, and one whose state is right and whose start is not. */
#define STATE(...) { "b", 1, { { __VA_ARGS__ } }, .start = { 0, 0, 0 } }
#define ANY .way = { { ALL, DONE_ } }
#define START(n, ...) { "b", 1, { { .end = DONE_, ANY } }, .by_cases = true, .ncase = n, .cases = { __VA_ARGS__ } }
#define NOWHERE "a jump to a place there is none of"
#define NOLIST "a write list there is none of"
#define NOSTATE "an end goes to a state"
#define NOLOOP "it writes behind a loop it has not"
#define NOWAY "a byte has no way"
#define EVERY(n, ...) { "b", n, { __VA_ARGS__ }, .start = { 0, 0, 0 }, .every_byte = true }

/* Records that break a promise: whose record it is (-1: the start), and the reason that has to be given. */
static const struct { int state; const char *why; Machine m; } broken[] = {
    { 0, "a byte takes two ways", STATE(.end = DONE_, .way = { { WORD, DONE_ }, { ALL & ~BIT_A, FAIL_ } }) },
    { 0, "a byte takes two ways", STATE(.end = DONE_, .end_way = { { WORD, DONE_ }, { BIT_A, FAIL_ } }, ANY) },
    { 0, "a class takes two ways", { "b", 1, { { .end = DONE_, .way = { { ALL & ~BIT_REST & ~BIT_NL, DONE_ }, { REST_LESS_NL, FAIL_ }, { ONE_NL, { 0, 0 } } } } }, .start = { 0, 0, 0 }, .joined = true } },
    { 0, "a class takes two ways", { "b", 1, { { .end = DONE_, .way = { { (ALL & ~BIT_REST) | REST_LESS_NL, FAIL_ }, { ONE_NL, DONE_ } } } }, .start = { 0, 0, 0 }, .joined = true } },
    { 0, "a byte stays and takes a way", STATE(.stay = BIT_A, .end = DONE_, ANY) },
    { 0, NOWHERE, STATE(.end = DONE_, .way = { { ALL, { 1, 0 } } }) },
    { 0, NOWHERE, STATE(.end = { CODE_READ, 0 }, ANY) },
    { 0, NOWHERE, STATE(.end = { CODE_DONE - 1, 0 }) },
    { 0, NOWHERE, STATE(.end = DONE_, .end_nl = { BIT_NL, { CODE_READ, 0 } }, ANY) },
    { 0, NOWHERE, STATE(.end = DONE_, .end_way = { { ALL, { CODE_READ, 0 } } }, ANY) },
    { 0, NOWHERE, STATE(.end = DONE_, .last_nl = { BIT_NL, { 1, 0 } }, ANY) },
    { 0, NOWHERE, { "b", 1, { { .end = FAIL_, ANY } }, .start = { 0, 0, 0 }, .no_fail = true } },
    { 0, NOWHERE, { "b", 1, { { .end = DONE_, .way = { { ALL, FAIL_ } } } }, .start = { 0, 0, 0 }, .no_done = true } },
    { 0, NOLIST, STATE(.end = DONE_, .way = { { ALL, { CODE_DONE, NLIST } } }) },
    { 0, NOLIST, STATE(.end = { CODE_DONE, -1 }, ANY) },
    { 0, NOLIST, STATE(.end = DONE_, .writes = NLIST, ANY) },
    { 0, NOLIST, STATE(.stay = BIT_A, .stay_writes = NLIST, .end = DONE_, .way = { { ALL & ~BIT_A, DONE_ } }) },
    { 0, NOLOOP, STATE(.stay_writes = L_LAST, .end = DONE_, ANY) },
    { 0, NOSTATE, STATE(.end = { 0, 0 }, ANY) },
    { 0, NOSTATE, STATE(.end = DONE_, .end_nl = { BIT_NL, { 0, 0 } }, ANY) },
    { 0, NOSTATE, STATE(.end = DONE_, .end_way = { { WORD, DONE_ }, { ALL & ~WORD, { 0, 0 } } }, ANY) },
    { 0, "the last newline has a step and no newline takes a way", STATE(.stay = ALL & ~BIT_A, .end = DONE_, .last_nl = { BIT_NL, DONE_ }, .way = { { BIT_A, DONE_ } }) },
    { 0, "the last newline has a step and no newline takes a way", STATE(.end = DONE_, .last_nl = { BIT_NL, DONE_ }) },
    /* a state behind the first; one a line of steps passes over, which is never written itself */
    { 1, "a byte takes two ways", { "b", 2, { { .end = DONE_, .way = { { WORD, { 1, 0 } }, { ALL & ~WORD, DONE_ } } }, { .end = DONE_, .way = { { WORD, DONE_ }, { BIT_A, FAIL_ } } } }, .start = { 0, 0, 0 } } },
    { 1, NOLOOP, { "b", 3, { { .end = DONE_, .way = { { ALL, { 1, 0 } } } }, { .stay_writes = L_LAST, .end = DONE_, .way = { { ALL, { 2, 0 } } } }, { .end = DONE_, ANY } }, .start = { 0, 0, 0 } } },
    { -1, NOWHERE, { "b", 1, { { .end = DONE_, ANY } }, .by_cases = true, .no_fail = true } },
    { -1, NOWHERE, START(1, { CODE_AT_OTHER, { { ALL, { 100000, 0 } } } }) },
    { -1, NOWHERE, START(2, { CODE_AT_ZERO, { { ALL, { 0, 0 } } } }, { CODE_AT_OTHER, { { ALL, { CODE_READ, 0 } } } }) },
    { -1, NOLIST, START(1, { CODE_AT_OTHER, { { ALL, { 0, 77 } } } }) },
    { -1, "a byte takes two ways", START(1, { CODE_AT_OTHER, { { ALL, { 0, 0 } }, { ALL, DONE_ } } }) },
    { -1, "a case has no way", START(1, { CODE_AT_OTHER, { { 0, { 0, 0 } } } }) },
    { -1, "a case asks the byte before the text", START(1, { CODE_AT_ZERO, { { WORD, { 0, 0 } }, { ALL & ~WORD, DONE_ } } }) },
    { -1, "a case asks for a place that has no name", { "b", 1, { { .end = DONE_, ANY } }, .no_from = true, .by_cases = true, .ncase = 2, .cases = { { CODE_AT_FROM, { { ALL, { 0, 0 } } } }, { CODE_AT_OTHER, { { ALL, DONE_ } } } } } },
    { -1, "a case stands behind the one for every other place", START(2, { CODE_AT_OTHER, { { ALL, { 0, 0 } } } }, { CODE_AT_ZERO, { { ALL, DONE_ } } }) },
    /* any byte can come (CodeMachine.every_byte): one is left out of a state, of a line of steps, of a start */
    { 0, NOWAY, EVERY(1, { .end = DONE_, .way = { { ALL & ~BIT_COMMA, DONE_ } } }) },
    { 0, NOWAY, EVERY(1, { .stay = WORD, .end = DONE_, .way = { { ALL & ~WORD & ~BIT_NL, DONE_ } } }) },
    { 1, NOWAY, EVERY(3, { .end = DONE_, .way = { { ALL, { 1, 0 } } } }, { .end = DONE_, .way = { { ALL & ~BIT_A, { 2, 0 } } } }, { .end = DONE_, ANY }) },
    { -1, NOWAY, { "b", 1, { { .end = DONE_, ANY } }, .every_byte = true, .by_cases = true, .ncase = 1, .cases = { { CODE_AT_OTHER, { { WORD, { 0, 0 } }, { BIT_NL, DONE_ } } } } } },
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
        map['a'] = A, map['b'] = B, map[','] = COMMA, map['x'] = X, map['\n'] = m->joined ? REST : m->joined_a ? A : NL;
        cls = pcrec_code_classes(&cx->arena, map, NCLS);
        StrBuf defs = pcrec_sb_scratch(&cx->arena), b = pcrec_sb_scratch(&cx->arena);
        const CodeMachine cm = {
            .cx = cx, .nstate = m->nstate, .ncls = NCLS, .cls = cls, .op = ops, .opoff = opoff,
            .nlist = NLIST, .reg = regs, .end = "end", .text_end = "text", .start = "start",
            .from = m->no_from ? NULL : "from", .fail = m->no_fail ? NULL : "none", .done = m->no_done ? NULL : "done",
            .stem = pcrec_sb_fragf(&cx->arena, "t_%s", m->name), .every_byte = m->every_byte, .state = fill, .who = m };
        CodeOut out = { .defs = &defs, .b = &b };
        CodeWriter *w = pcrec_code_open(&cm, &out);
        CodeWay way[3][3] = { 0 };
        CodeStart c[3] = { { CODE_AT_ZERO, 1, way[0] }, { CODE_AT_FROM, 1, way[1] }, { CODE_AT_OTHER, 1, way[2] } };
        for (int i = 0; i < 3; i++) way[i][0].go.to = m->start[i];
        if (m->by_cases) memset(way, 0, sizeof way);
        for (int i = 0; i < m->ncase; i++) {
            c[i] = (CodeStart){ m->cases[i].where, 0, way[i] };
            add(way[i], &c[i].nway, m->cases[i].way, 3);
        }
        pcrec_code_start(w, c, m->by_cases ? m->ncase : 3, "    ");
        while (pcrec_code_next(w)) ;
        if (f) {
            StrBuf t = pcrec_sb_scratch(&cx->arena);
            pcrec_tbl_emit(cx, &t);
            fprintf(f, "%s%s\nlong %s(const unsigned char *subject, long end, long text, long start, long from, long *group)\n{\n"
                    "    long at = start, last = -1, r0 = -1;\n    (void)from; (void)text; (void)subject; (void)end;\n%s", t.len ? t.p : "", defs.len ? defs.p : "", m->name, b.p);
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
    setvbuf(stdout, NULL, _IOLBF, 0);   /* a record that is let through may crash the writer: what was said before stays */
    for (int i = 0; i < NMACHINE; i++) {
        const char *why = one(&machines[i], NULL);
        printf("%s: machine %s is taken%s%s\n", *why ? "FAIL" : "PASS", machines[i].name, *why ? ": " : "", why);
        fails += *why != 0;
    }
    for (int i = 0; i < NBROKEN; i++) {
        const char *why = one(&broken[i].m, NULL);
        char want[200], whose[20] = "the start";
        if (broken[i].state >= 0) snprintf(whose, sizeof whose, "state %d", broken[i].state);
        snprintf(want, sizeof want, "the record of %s of t_b: %s", whose, broken[i].why);
        const bool good = strstr(why, want) != NULL;
        printf("%s: broken record %d is refused: %s: %s%s%s\n", good ? "PASS" : "FAIL", i, whose, broken[i].why,
               good ? "" : "; it said: ", good ? "" : why);
        fails += !good;
    }
    return fails != 0;
}
