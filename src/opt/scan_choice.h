/* src/opt/scan_choice.h -- WHICH SCAN searches for this pattern (contract:
 * docs/design/caret_scan_design.md, units RM-1 and U-A1).
 *
 * "Which scan does the search take?" is `scan_rows[]` (scan_choice.c), a
 * decision whose rows read facts of the pattern ("does the NFA hold a start
 * anchor?" is `pcrec_nfa_has_start_anchor`, src/ir/nfa.c). It is asked twice
 * an attempt, of one input record:
 *   - by SELECTION, before an NFA exists: the forecast, over the tree. It may
 *     say "attempt" where the table will say "ordinary", never the other way;
 *   - by the driver's FORK, on the forward NFA before it is wrapped: the
 *     answer, recorded in `EngineFit.scan_row` and held to the forecast.
 * The record's one reader is the next line, which writes the row's scan to
 * `job->engine`; later readers take that. */
#ifndef PCREC_OPT_SCAN_CHOICE_H
#define PCREC_OPT_SCAN_CHOICE_H

#include "core/internal.h"

/* What the rows are asked about: the one input record. The two bits are read
 * off the NFA, or off the tree before one exists; a row that needs the
 * pattern's shape, the emission request or the encoding reads `root`, `cx`. */
typedef struct {
    Ctx       *cx;
    const Ast *root;
    bool       anchor;    /* a start anchor (`pcrec_bot_node`) is held */
    bool       gstart;    /* a `\G` is held */
} PcrecScanAsk;

/* The record for `nfa`, the forward NFA of `root` before it is wrapped. */
PcrecScanAsk pcrec_scan_ask_nfa(Ctx *cx, const Ast *root, const Nfa *nfa);

/* One row of the table: the scan taken where `applies` holds. */
typedef struct PcrecScanRow {
    const char *name;
    bool      (*applies)(const PcrecScanAsk *q);   /* NULL: the fallback, never asked */
    int         scan;     /* PCREC_ENG_UNANCH the ordinary scan, one pass over the
                           * text; PCREC_ENG_ATTEMPT one start after another */
    bool        denied;   /* wanted, but not taken: a later row answers */
} PcrecScanRow;

/* The table's answer for `q` (`PcrecScanPick`, core/internal.h), recorded
 * nowhere: a test program that builds its own machines asks here. */
PcrecScanPick pcrec_scan_choice(const PcrecScanAsk *q);

/* Makes selection's forecast for the attempt's tree `root` and records it in
 * `cx->scan_bound`. Once an attempt, after the call graph is built. */
void pcrec_scan_choice_bound(Ctx *cx, const Ast *root);

/* The forecast's one reading: may this attempt take the attempt scan? A no is
 * a promise. Refuses, as an internal error, before the forecast is made. */
bool pcrec_scan_may_attempt(Ctx *cx);

/* The driver's fork: asks the table about the attempt's forward NFA and
 * records the row taken. Refuses, as an internal error, where the forecast
 * promised the ordinary scan and the table answers the attempt scan. */
void pcrec_scan_choice_record(Ctx *cx, const Ast *root);

/* The row the driver recorded for this attempt (one caller, the fork). Asked
 * before the fork, or on an artifact with no DFA scan, it refuses the compile
 * as an internal error; no check reaches that refusal. */
const PcrecScanRow *pcrec_scan_choice_of(Ctx *cx);

#endif
