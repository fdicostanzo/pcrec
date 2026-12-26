/* src/opt/scan_choice.h -- WHICH SCAN searches for this pattern (contract:
 * docs/design/caret_scan_design.md, unit RM-1).
 *
 * Two questions, one home each. "Does the NFA hold a start anchor?" is
 * `pcrec_nfa_has_start_anchor` (src/ir/nfa.c), a fact about the pattern.
 * "Which scan does the search take?" is `scan_rows[]` (scan_choice.c), a
 * decision whose rows read such facts. The driver asks once an attempt, on
 * the forward NFA it built and before that NFA is wrapped, and records the
 * row in `EngineFit.scan_row`. Its one reader of the record is the next line,
 * which writes the row's scan to `job->engine`; later readers take that. */
#ifndef PCREC_OPT_SCAN_CHOICE_H
#define PCREC_OPT_SCAN_CHOICE_H

#include "core/internal.h"

/* What the rows are asked about: the one input record. `anchor` is read off
 * the NFA (or, before one exists, off the tree); a row that needs the tree, the
 * emission request or the encoding reads `root` and `cx`. */
typedef struct {
    Ctx       *cx;
    const Ast *root;
    bool       anchor;    /* a start anchor (`pcrec_bot_node`) is held */
} PcrecScanAsk;

/* The record for `nfa`, the forward NFA of `root` before it is wrapped. */
PcrecScanAsk pcrec_scan_ask_nfa(Ctx *cx, const Ast *root, const Nfa *nfa);

/* One row of the table: the scan taken where `applies` holds. */
typedef struct PcrecScanRow {
    const char *name;
    bool      (*applies)(const PcrecScanAsk *q);   /* NULL: the fallback, never asked */
    int         scan;   /* PCREC_ENG_UNANCH the ordinary scan, one pass over the
                         * text; PCREC_ENG_ATTEMPT one start after another */
} PcrecScanRow;

/* The table's answer for `q`: its first row that applies.
 * Never NULL, and recorded nowhere: the driver's fork records it, and a test
 * program that builds its own machines asks here. */
const PcrecScanRow *pcrec_scan_choice(const PcrecScanAsk *q);

/* The row the driver recorded for this attempt (one caller, the fork). Asked
 * before the fork, or on an artifact with no DFA scan, it refuses the compile
 * as an internal error; no check reaches that refusal. */
const PcrecScanRow *pcrec_scan_choice_of(Ctx *cx);

#endif
