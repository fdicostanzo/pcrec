/* src/opt/mark_finish.h -- [ENG-TDFA] THE FINISH: the machine that writes a
 * match's moving groups (docs/design/dfa_engine/tag_design.md).
 *
 * The DFA search finds a match's span [S, E] as it does for a pattern with no
 * groups. The finish then walks S to E over a machine of its own, whose NFA
 * has a MARK node at each edge of a MOVING group (one the group fact leaves
 * `tracked`), and gives the position of each mark.
 *
 * The driver builds it where the DFA writes the artifact of a pattern whose
 * groups move (`--engine=dfa`), and src/gen/emit_finish.c writes it as C;
 * `--harness=finish-listing` writes it as text for any pattern. */
#ifndef PCREC_OPT_MARK_FINISH_H
#define PCREC_OPT_MARK_FINISH_H

#include "core/internal.h"
#include "facts/facts.h"
#include "opt/mark_regs.h"

typedef struct PcrecMarkFinish {
    const char           *declined;  /* why there is none; NULL: it is built */
    const Ast            *root;      /* the pattern, for a refusal's offset */
    const GroupOffsets   *groups;    /* every group's fact, moving or not */
    const int            *marks;     /* by group number: 1 + its place among the
                                      * moving ones, 0 not moving (`NfaLower.marks`) */
    int                   nmoving;
    const PcrecBuildSite *site;      /* the row its machine is built under */
    PcrecMarkRegs         regs;      /* what its steps write and its ends read */
} PcrecMarkFinish;

/* The first reason a tracked group of `go` has that no finish serves, as the
 * refusal and the listing say it, or NULL: a finish may serve every group.
 * What splits the captures verdict MOVING from LIVE. */
const char *pcrec_mark_finish_unserved(const GroupOffsets *go);

/* Builds the finish of `root`'s moving groups into `Job.fnfa` and `Job.fdfa`,
 * or says in `declined` why this pattern has none. `listed`: writes the machine
 * with its origins to standard error on the way, before they go. */
void pcrec_mark_finish_build(Ctx *cx, Ast *root, bool listed, PcrecMarkFinish *f);

/* Ends the attempt because the pattern's groups have no finish, `why`: a pattern of
 * its own is refused, a compound's part declines, and the pattern is then compiled
 * whole. */
_Noreturn void pcrec_mark_finish_refuse(Ctx *cx, const PcrecMarkFinish *f, const char *why);

/* Why a pattern whose search is past a limit has no finish. */
#define PCREC_FIN_NO_SEARCH "the DFA of its search is over a limit"

#endif
