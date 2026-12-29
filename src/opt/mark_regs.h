/* src/opt/mark_regs.h -- [ENG-TDFA] the REGISTERS of a finish: what each step
 * writes so that the marks of a match can be read at its end
 * (docs/design/dfa_engine/tag_design.md section 1, "From slots to registers"). */
#ifndef PCREC_OPT_MARK_REGS_H
#define PCREC_OPT_MARK_REGS_H

#include "core/internal.h"

/* An operation, `register dst = value`, as four cells: dst, what the value
 * counts from, the source register, the constant k. The position is the one
 * AFTER the step's byte. A list is in the order to run it in, one at a time. */
enum { PCREC_MO_REG, PCREC_MO_CONST, PCREC_MO_POS, PCREC_MO_START, PCREC_MO_CELLS };

/* A mark's value read at E, as three cells: kind, register, k. A mark whose
 * group's other mark is statically unset is unset too. */
enum { PCREC_MV_UNSET, PCREC_MV_END /* E - k */, PCREC_MV_START /* S + k */,
       PCREC_MV_REG /* register + k */ };
enum { PCREC_MV_KIND, PCREC_MV_SRC, PCREC_MV_K, PCREC_MV_CELLS };

typedef struct {
    int            nreg;        /* registers; number `nreg` is the spare one a cycle
                                 * of copies takes */
    const int     *op, *opoff;  /* list l: op[opoff[l] .. opoff[l + 1]); 0 is empty */
    int            nlist;
    long long      slots, looked;   /* the live slots of all steps' targets, and how
                                     * many `ties` looked at: about twice as many */
    const uint8_t *shift;       /* by list: it reads a register it writes */
    const int     *val, *valoff; /* reading r, three cells a mark */
    int            nreading;
    int            startop[2][1 + PCREC_MAX_CTX_ATOMS];   /* the list each start of
                                 * `PcrecOrigins.start` runs, the position being S */
    /* by state of the merged machine: */
    const int     *settled;     /* the reading a walk may stop with here, or -1 */
    const int     *loop;        /* the list its loop runs once, at the exit, or -1 */
    const uint8_t *incell;      /* state * cells + cell: the loop stays on it */
} PcrecMarkRegs;

/* The threads of finish `d`'s state `s` that its cell `cell` moves, as places
 * in the source view's list, written to `out`; their number. */
int pcrec_fin_preset(const Nfa *nfa, const Dfa *d, int s, int cell, int *out);

/* Gives finish `d`, just built over `nfa` with `nmark` marks, its registers,
 * operations and final readings, and merges its states: `d` is rewritten to the
 * states a walk enters, their origins dropped. Charged to the subset budget. */
void pcrec_mark_regs(Ctx *cx, const Nfa *nfa, Dfa *d, int nmark, PcrecMarkRegs *r);

#endif
