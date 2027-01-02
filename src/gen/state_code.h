/* src/gen/state_code.h -- THE ONE WRITER OF A DFA WRITTEN AS CODE: a label a
 * state, its bytes told apart by tests or a `switch`
 * (docs/design/dfa_engine/one_writer_design.md).
 *
 * A customer (the walk that finds moving groups, emit_finish.c; the search that
 * tries one start at a time, emit_dfa.c `emit_attempt`) describes its machine by
 * the records below, in numbers and byte sets, and never hands over C text of a
 * state. The writer asks for one state at a time and holds two.
 *
 * WHAT A RECORD PROMISES
 *  - The fields of a state stand in the order the state is run.
 *  - "No way on" is a way too, to CODE_DONE: the registers decide there, and may
 *    say that there is no match. CODE_FAIL is for a customer that knows that no end
 *    can have been passed; the `^` walker does not ask, and never goes there. A byte in no way and not in `stay`
 *    cannot come: no test is written for one, and each test is free to answer
 *    either way on it. Where every byte can come, `CodeMachine.every_byte` says
 *    so, and none may be left out.
 *  - The ways stand in the order of the first class of each; ties between them
 *    are broken by it. A '\n' that leaves alone (below) comes last, whatever its class:
 *    no answer hangs on the order. They never share a class. A class may be shared between a way
 *    and `stay`: '\n' leaves by a way where the rest of its class stays.
 *  - Where there is a `last_nl`, '\n' is in a way. The loop runs first: a '\n' that
 *    stays, or is in nothing, would be passed over there, the last one too.
 *  - A STEP COMES BEFORE ITS WRITES. A way, and `last_nl`, first steps over the
 *    byte, then writes, then jumps: "the match ended before this byte" is
 *    `at - 1` there. `end`, `end_nl` and `end_way` step over nothing, and none of
 *    them goes to a state.
 *  - The record of a state is the same each time it is asked for.
 * `--harness=state-records` holds the bytes and classes, the places and the lists,
 * the ends, the last newline, and `every_byte`. It does not hold the order of the
 * ways, nor CODE_FAIL's word, nor that a second asking gives the same record.
 *
 * WHAT THE TEXT TAKES FROM THE FUNCTION IT STANDS IN: `at` and every register of
 * `reg[]`, declared and set by the customer; the array `subject`; and the labels
 * `s<N>` and `end<v>`, which are the writer's. */
#ifndef PCREC_STATE_CODE_H
#define PCREC_STATE_CODE_H

#include "core/internal.h"

/* Where a walk goes: a state's number, or one of these. */
enum {
    CODE_FAIL = -1,     /* no match, and none was passed */
    CODE_DONE = -2,     /* the walk is over; the last end passed decides */
    CODE_READ = -16     /* CODE_READ - v: over, by reading v */
};

/* A jump, and the write list it runs first (0: none). */
typedef struct { int to, writes; } CodeGo;

/* The bytes that take one jump, a bit each. */
typedef struct { uint8_t in[32]; CodeGo go; } CodeWay;

typedef struct {
    uint8_t  stay[32];      /* 1 the bytes that lead back here */
    int      stay_writes;   /*   run once behind the last of them, if there was one */
    CodeGo   end;           /* 2 at the range's end, where that is the text's end;
                             *   with no `end_way` and no `end_nl`, whatever follows */
    CodeGo   end_nl;        /*   .. where the byte that follows is the text's last, a '\n' */
    bool     has_end_nl;
    CodeWay *end_way;       /*   .. by the byte that follows */
    int      nend_way;
    CodeGo   last_nl;       /* 3 the byte is the text's last, a '\n' */
    bool     has_last_nl;
    int      writes;        /* 4 a byte follows; idle where there is no way on */
    CodeWay *way;           /* 5 by that byte; both arrays have room for one a class
                             *   and one more */
    int      nway;
} CodeState;

/* One case of a start, by where the walk begins; the first that holds. A case with
 * more than one way asks the byte before; the last case of a list is not tested.
 * A case that cannot come is left out. */
typedef enum { CODE_AT_ZERO, CODE_AT_FROM, CODE_AT_OTHER } CodeWhere;
typedef struct { CodeWhere where; int nway; CodeWay *way; } CodeStart;

/* The machine. The position is `at` in every state and every write; behind the labels
 * of CODE_FAIL, CODE_DONE and a reading it is not kept, and what is needed there is
 * in a register. A write list is mark_regs.h's cells,
 * without a write of a register that nobody reads; list 0 is empty, and stands for
 * every list with nothing left in it. */
typedef struct {
    Ctx               *cx;
    int                nstate, nreading;
    int                ncls;
    const uint8_t    (*cls)[32];    /* the bytes of each class (`pcrec_code_classes`) */
    const int         *op, *opoff;  /* list l: op[opoff[l] .. opoff[l + 1]) */
    int                nlist;
    const char *const *reg;         /* the registers' names */
    const char        *end;         /* the name of the range's end */
    const char        *text_end;    /* .. and of the text's */
    const char        *start;       /* what a write of the start takes */
    const char        *from;        /* what CODE_AT_FROM compares with; NULL: no case asks it */
    const char        *fail, *done; /* the labels behind CODE_FAIL and CODE_DONE, which
                                     * the customer writes; NULL: no record goes there */
    const char        *stem;        /* of the names of the tables and matchers */
    bool               tables;      /* every step of PCREC_WORDLIST_MIN_WAYS ways on or more
                                     * jumps by the table, whatever the machine is: the
                                     * least code there is, a table's contents being none */
    bool               every_byte;  /* any byte can come in any state, and before a start;
                                     * read by `--harness=state-records` alone */
    void             (*state)(const void *who, int s, CodeState *out);
                                    /* fills the cleared record of state s */
    const void        *who;
} CodeMachine;

/* What the writer writes to, and what it gives back. */
typedef struct {
    StrBuf    *defs;            /* the matchers the states call, to stand before the function */
    StrBuf    *b;               /* the function's body */
    const int *reading;         /* the readings jumped to, in the order of the first jump: */
    int        nreading;        /* the customer writes `end<v>:` for each */
    bool       failed, done;    /* CODE_FAIL, CODE_DONE were jumped to */
    bool       tables;          /* a label's address was taken: gcc cannot copy the function */
    bool       untabled;        /* such a step has no table: `CodeMachine.tables` would help */
    int        switches;        /* so many states end in a `switch` over the byte's class */
} CodeOut;

typedef struct CodeWriter CodeWriter;

/* Begins machine `m`; `m` and `out` live as long as the writer, whose memory is the
 * attempt's arena's. */
CodeWriter *pcrec_code_open(const CodeMachine *m, CodeOut *out);

/* Writes the jump to the state a walk starts in: `c[0..n)`, which it may shorten,
 * at indent `ind`. No case at all: CODE_FAIL. Another family of starts is another
 * call. */
void pcrec_code_start(CodeWriter *w, CodeStart *c, int n, const char *ind);

/* Writes the next state that was jumped to, in the order of the first jump; false:
 * none is left. */
bool pcrec_code_next(CodeWriter *w);

/* The bytes of each of `ncls` classes, from the class of each byte. */
const uint8_t (*pcrec_code_classes(Arena *a, const uint8_t *clsmap, int ncls))[32];

/* Adds the bytes `in` to the way that goes `go` among `way[0..*n)`, a new last one
 * where there is none. */
void pcrec_code_add(CodeWay *way, int *n, CodeGo go, const uint8_t in[32]);

/* Do `x` and `y` share a byte? Of a set and itself: has it one? */
bool pcrec_code_meet(const uint8_t x[32], const uint8_t y[32]);

/* Adds the bytes `in` to `set`. */
void pcrec_code_join(uint8_t set[32], const uint8_t in[32]);

/* `base` plus the constant `k`, as text. */
const char *pcrec_code_plus(Arena *a, const char *base, int k);

#endif
