/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/kit_pick.c — THE TIE TABLE (window_site.md §2.1) and the functions that search it: the pick's one before-relation and the two TIE predicates (O3).
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"

/* ---- THE TIE TABLE (window_site.md §2.1 [rev3.2 n6]) ---------------------- */
/* The T_* row names live in kit.h (the readers outside this file use them). */

typedef enum { TIE_HIGHER, TIE_LOWER, TIE_EXCHANGE, TIE_PARKED, TIE_RESEED,
               TIE_LEFTMOST } wf_tie_to;   /* LEFTMOST = LOWER over window starts */
static const struct {
    const char *where;
    wf_tie_to   to;
    const char *code;           /* the code it reproduces                    */
    const char *basis;
} wf_ties[T_N] = {
    [T_MASS_STRETCH] = { "A-mass at a position inside a stated run stretch (one-member or cube, "
                         "C-run's grouping), the run MEMBER and C-pin included", TIE_HIGHER,
                         "pcrec_find_run_scan_index / pcrec_find_run_rank ([n-1..0]), "
                         "pcrec_run_pin (exact positions highest first)",
                         "equals pcrec_find_run_scan_index's tie, which pcrec's own picks keep (the "
                         "req_byte fact, rn_scan_mass); the pre-check's scan and the stamp's `@` read "
                         "this decision's reply since R-38 K38-2 (req_run_member and "
                         "pres_layout_check's pick agreement retired there); on REPORT literal "
                         "stretches UNMEASURED DEFAULT" },
    [T_MASS_SET]     = { "A-mass at a set position", TIE_LOWER, "strict < over ascending offsets",
                         "MEASURED on REPORT (581: the rightmost loses 1.23-1.57x on year4)" },
    [T_MODEL]        = { "A-model, stop offsets of equal cost", TIE_LOWER,
                         "prefix_k's strict `cost < best` over walk-index order",
                         "today's; under the walk-index listing obligation" },
    [T_CMODEL]       = { "C-model, verify-NO offsets of equal mass", TIE_EXCHANGE,
                         "prefix_k's exchange sort over walk-index order (unstable)", "today's" },
    [T_MARGIN]       = { "MARGIN, best * NUM == base * DEN", TIE_PARKED,
                         "prefix_k's `>=` rejects", "today's" },
    [T_WINDOW]       = { "P3's run window, the run decision's KIT_RUN_WINDOW stretch "
                         "(presence.c stretch_window), over its window starts",
                         TIE_LEFTMOST, "stretch_window's kit_pick_takes over ascending starts",
                         "the incumbent's (pcrec_find_run_window_start's strict <, deleted at "
                         "R-38 K38-2), reproduced; UNMEASURED DEFAULT" },
    [T_PRES_MEMBER]  = { "P3's set pick, presence member spans of equal mass (keyed by "
                         "kit_tie_member_key)", TIE_HIGHER,
                         "the member LAST in pattern order (an UNKNOWN order below every known "
                         "one), then the larger byte", "today's" },
    [T_RUN_LEFT]     = { "the run decision's ties (kit_run_decide) on an art under the "
                         "test-only lever run-tie-left (kit_run_opts_of; R-38 K38-2a)",
                         TIE_LOWER, "none: no shipped compile reads it",
                         "C4's reaching regime (span_runs_sheet.md §2.4): pcrec's index stays "
                         "the higher position, so a reader fed it names a moved offset" },
};

/* 1 iff a candidate keyed `c` (an offset, or T_PRES_MEMBER's member key), of
 * a mass EQUAL to the best's keyed `b` that the walk met first, takes the tie
 * under row `r`. */
static int kit_tie_takes(int r, int32_t c, int32_t b)
{
    wf_tie_to to = wf_ties[r].to;
    return to == TIE_HIGHER ? c > b : to == TIE_LOWER || to == TIE_LEFTMOST ? c < b : 0;
}

/* 1 iff row `r` breaks its tie by an EXCHANGE sort (C-model's verify-NO
 * order), 1 iff it RE-SEEDS on an equal margin (MARGIN): the two TIE reads
 * that are no pick (kit.h). */
int kit_tie_exchanges(int r) { return wf_ties[r].to == TIE_EXCHANGE; }
int kit_tie_reseeds(int r)   { return wf_ties[r].to == TIE_RESEED; }


/* 1 iff a candidate of value `v` keyed `key` is taken over the best so far
 * `b` (none yet: taken): a lesser value, or an equal one TIE row `r` sends
 * its way. THE PICK's ONE before-relation (span_pick.md §The tables, the
 * pick-side tables; unit 1d): every argmin over (value, tie row) asks it
 * (A-mass, A-model, the run member and its `after` walk, P3's set pick and
 * run window), so a re-ruled TIE row moves each the same way. */
int kit_pick_takes(const kit_pick *b, unsigned long long v, int r, int32_t key)
{
    return b->pos < 0 || v < b->v || (v == b->v && kit_tie_takes(r, key, b->key));
}
