/* TRIAL (lane onewriter2): the one writer of a DFA written as code. The records are those of one_writer_design.md section 2. */
#ifndef PCREC_GEN_STATE_CODE_H
#define PCREC_GEN_STATE_CODE_H
#include "gen/clskit.h"

/* where a step goes: a state's number, or one of */
enum { CODE_FAIL = -1,       /* no match, and none was passed */
       CODE_DONE = -2,       /* the walk is over; the last end passed decides */
       CODE_READ = -16 };    /* CODE_READ - v: over, by reading v */
typedef struct { int to, writes; } CodeGo;           /* `writes`: a list of the machine's, 0 none, run before the jump */
typedef struct { uint8_t in[32]; CodeGo go; } CodeWay;   /* the BYTES that take it */
typedef struct {                          /* in the order the state is run */
    uint8_t  stay[32];                    /* 1 the bytes that lead back here */
    int      stay_writes;                 /*   run once behind the last of them, if there was one */
    CodeGo   end;                         /* 2 at the range's end: where that is the text's end */
    CodeGo   end_nl;                      /*   .. where the byte that follows is the text's last, a '\n' */
    bool     has_end_nl;
    int      nend_way;                    /*   .. by the byte that follows; 0 with !has_end_nl: `end` whatever follows */
    CodeGo   last_nl;                     /* 3 the byte is the text's last, a '\n': stepped over by this */
    bool     has_last_nl;
    int      writes;                      /* 4 a byte follows */
    int      nway;                        /* 5 by that byte, stepped over; a byte in no way and not in `stay` cannot come */
    CodeWay *way, *end_way;               /* room for one a class, and one more */
} CodeState;
typedef enum { CODE_AT_ZERO, CODE_AT_FROM, CODE_AT_OTHER } CodeWhere;
typedef struct { CodeWhere where; int nway; CodeWay *way; } CodeStart;   /* by the byte before; AT_ZERO: one way, `in` unread */

typedef struct CodeOut CodeOut;
typedef struct {
    Ctx               *cx;
    int                nstate, nreading;
    const uint8_t     *cls;               /* the class of each byte; */
    int                ncls;              /* two ways never share a class */
    const int         *op, *opoff;        /* the write lists, mark_regs.h's cells; list 0 is empty */
    const char *const *reg;               /* the registers' names */
    const char        *end, *text_end;    /* the range's end, the text's; the position is `at` */
    const char        *match_start, *from;
    const char        *fail, *done;       /* labels the customer writes */
    const char        *stem;              /* of the names of tables and matchers */
    bool               unit_c;            /* TRIAL: false: today's spelling and a kit matcher a place, for unit B's comparison; the build has no such field */
    void             (*state)(const void *who, int s, CodeState *out);   /* fills a cleared record */
    const void        *who;
} CodeMachine;
struct CodeOut { StrBuf *defs, *b; const int *reading; int nreading; bool failed, finished; };

struct CodeW;
struct CodeW *pcrec_code_open(const CodeMachine *m, Scope *sc, CodeOut *out);
void pcrec_code_start(struct CodeW *w, CodeStart *c, int n, const char *ind);
void pcrec_code_body(struct CodeW *w, StrBuf *b);   /* what follows goes to `b` */
bool pcrec_code_next(struct CodeW *w);     /* writes the next state that was jumped to; false: none is left */
void pcrec_code_add(const CodeMachine *m, CodeWay *way, int *n, CodeGo go, int cls);
extern char ow_drop;                       /* TRIAL: the rule left out, by OW_DROP */
#endif
