/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_check.c — THE STATEMENT'S RULES (wf_check).
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- THE STATEMENT'S RULES (wf_check) -------------------------------------- */

static int in_enum(unsigned v, unsigned last) { return v <= last; }

/* NULL iff window site `s` states none of the RENDERER INTERFACE's fields
 * (memfn.h "A WINDOW SITE STATES NOTHING ELSE"; the kit manager's R1, D172
 * S2 commit 6): those are the translation's and G2's, never a host's, so a
 * window site stating one beside its window facts is refused, naming it. */
static const char *wf_old_fields(const mf_site *s)
{
    const mf_pred *p = &s->pred;
    if (p->nterm) return "a window site states terms (`pred.nterm`): its spans are its statement";
    if (p->need) return "a window site states `pred.need` (the renderer interface's)";
    if (p->plan_hint && p->plan_hint != MF_NO_PRED)
        return "a window site states `plan_hint` (the renderer interface's)";
    if (p->plan_pos) return "a window site states `plan_pos` (the renderer interface's)";
    if (p->rank_n) return "a window site states a ranking (`rank_n`; the renderer interface's)";
    if (p->span_class) return "a window site states `span_class` (the renderer interface's)";
    /* THE PRESENCE CLASS's other facts, pres_span0_clear's (compose.c): a
       window site's host `pred` never reaches site_check, so they are held
       here too (R-55 LC-1a, landctx_design.md rev 3.1 "The statement") */
    if (p->omin || p->member_order || p->ctx_exact)
        return "a window site states a presence fact (`omin`, `member_order` or `ctx_exact`): "
               "only an `pspans` entry states one";
    /* ... and the rest of that family a window site never reaches site_check
       with (review r256 F3): its `preds[]` entries' presence facts
       (pres_pred_clear's), and the site-level presence statement, an
       ALL_PRESENT site's only (kit_presence_check's non-ALL_PRESENT branch);
       the window route reads none of them, so stated here they are refused,
       never silently dropped */
    for (unsigned i = 0; s->preds && i < s->npred; i++)
        if (s->preds[i].span_class == MF_SPAN_PRESENCE || s->preds[i].ctx_exact ||
            s->preds[i].omin || s->preds[i].member_order)   /* omin, member_order: r256 R1 */
            return "a window site's `preds[]` entry states a presence fact (`span_class` "
                   "PRESENCE, `omin`, `member_order` or `ctx_exact`): only an `pspans` entry "
                   "states one";
    if (s->npspan || s->pspans)
        return "a window site states presence spans (`npspan`, `pspans`): an ALL_PRESENT "
               "site's only";
    if (s->head_max) return "a window site states `head_max` (an ALL_PRESENT site's only)";
    if (s->pres_proof.byte || s->pres_proof.stop || s->pres_proof.run || s->pres_proof.stated)
        return "a window site states `pres_proof` (stated only where presence spans are)";
    if (s->end_back) return "a window site states `end_back` (the renderer interface's)";
    /* THE WALKER KIND (MF_SITE_ABI 32, R-54 U1; spans_design rev 4
       "REFUSALS"): an ADVANCE site's kind; a window site never reaches
       site_check, so it is refused here */
    if (s->walker) return "a window site states `walker` (an ADVANCE site's kind)";
    return NULL;
}

const char *wf_check(const mf_site *s, int frame)
{
    if (!s->nalt && !s->alts) {
        if (s->wfloor) return "`wfloor` stated on a site with no alternatives (`alts`)";
        return NULL;
    }
    if (!s->nalt || !s->alts) return "`nalt` and `alts` are stated together";
    const char *old = wf_old_fields(s);
    if (old) return old;
    if (s->nalt > MF_WMAX_ALT) return "`nalt` > MF_WMAX_ALT";
    if (!in_enum(s->wfloor, MF_WFLOOR_EXPR)) return "`wfloor` outside mf_wfloor";
    int below = 0, parked = 0, reseed = 0;
    for (unsigned a = 0; a < s->nalt; a++) {
        const mf_walt *al = &s->alts[a];
        if (!in_enum(al->entry, MF_ENTRY_RESEED)) return "`entry` outside mf_entry";
        if (al->entry == MF_ENTRY_UNSTATED)
            return "an alternative leaves `entry` UNSTATED (NONE, PARKED or RESEED is stated)";
        parked += al->entry == MF_ENTRY_PARKED;
        reseed += al->entry == MF_ENTRY_RESEED;
        if (!al->nspan || !al->spans) return "an alternative states no span (`nspan`, `spans`)";
        if (al->nspan > MF_WMAX_SPAN) return "`nspan` > MF_WMAX_SPAN";
        unsigned nrun = 0, nyes = 0;
        for (unsigned i = 0; i < al->nspan; i++) {
            const mf_wspan *sp = &al->spans[i];
            if (!sp->len || sp->len > MF_WSPAN_POS) return "a span's `len` is not 1..MF_WSPAN_POS";
            if (sp->start < -MF_MAX_BACK) return "a span's `start` < -MF_MAX_BACK";
            if ((int64_t)sp->start + sp->len > MF_WREACH)
                return "a span reaches past MF_WREACH (`start` + `len`)";
            if (!in_enum(sp->verify, MF_VERIFY_NO)) return "`verify` outside mf_verify";
            if (sp->verify == MF_VERIFY_UNSTATED)
                return "a span leaves `verify` UNSTATED (YES or NO is stated)";
            if (!in_enum(sp->core, MF_CORE_STATED)) return "`core` outside mf_core";
            if (sp->core == MF_CORE_UNSTATED)
                return "a span leaves `core` UNSTATED (an empty core is a value: core_len 0)";
            if ((unsigned)sp->core_lo + sp->core_len > sp->len)
                return "a span's core lies outside it (`core_lo` + `core_len` > `len`)";
            if (!sp->core_len && sp->core_lo)
                return "an empty core states `core_lo` 0 (one spelling of no core)";
            if (sp->start < 0) below = 1;
            nrun += (unsigned)run_role(sp);
            nyes += (unsigned)pinned_yes(sp);
        }
        if (nrun > 1)
            return "an alternative states two verify-NO spans of two or more positions: R is "
                   "identified by its role, so it is unique";
        if (nyes > 1)
            return "an alternative states two verify-YES spans of two or more positions, each "
                   "position one member or a cube: the span the kit compares whole is unique";
    }
    if (below && s->wfloor == MF_WFLOOR_UNSTATED)
        return "a span reaches below the candidate and `wfloor` is UNSTATED (SUBJECT or EXPR "
               "is stated, window_site.md §0)";
    if (s->nalt == 2 && !(parked == 1 && reseed == 1))
        return "two alternatives are one PARKED and one RESEED (the MARGIN row's case; no "
               "other pair is described)";
    if (!frame) return NULL;
    /* THE FRAME the family reads (window_site.md §0's frame row): the FIND
       sites of the family, forward, in the three frames Table E renders */
    if (s->op != MF_OP_FIND || s->reverse)
        return "a window site is a forward FIND (`op`, `reverse`)";
    int func = s->form == MF_FORM_FUNC && s->handoff == MF_H_RETURN;
    int stmt = s->form == MF_FORM_STMT &&
               (s->handoff == MF_H_ASSIGN || s->handoff == MF_H_ON_MISS);
    if (!func && !stmt)
        return "a window site's frame is FUNC/RETURN, STMT/ASSIGN or STMT/ON_MISS (`form`, "
               "`handoff`)";
    if (!in_enum(s->empty, MF_EMPTY_AT_N)) return "empty outside mf_empty";
    if (s->empty == MF_EMPTY_NOP && !stmt)
        return "an EXPR or FUNC site cannot write nothing on an empty range";
    if (s->use > MF_USE_DISCARD) return "a window site's `use` is POSITION or DISCARD";
    if (!in_enum(s->body, MF_BODY_PARAM) || s->body != MF_BODY_ONESHOT)
        return "a window site's `body` is ONESHOT (UNSTATED is no call mode; PARAM is "
               "reserved)";
    if (!in_enum(s->site_kind, MF_SK_REPORT)) return "`site_kind` outside mf_site_kind";
    if (s->decl_point > 1) return "`decl_point` is not 0 or 1";
    if (s->on_miss_leaves > 1) return "on_miss_leaves is not 0 or 1";
    if (s->on_miss_leaves && !stmt) return "on_miss_leaves is for an ON_MISS/ASSIGN site only";
    /* NOP's empty range is the chosen alternative's (wf_plan's `hy`): two
       alternatives must agree on it, or the outcome is a choice */
    if (s->empty == MF_EMPTY_NOP && s->nalt == 2) {
        int32_t hy[2];
        for (unsigned a = 0; a < 2; a++) {
            hy[a] = -1;
            const mf_walt *al = &s->alts[a];
            for (unsigned i = 0; i < al->nspan; i++) {
                const mf_wspan *sp = &al->spans[i];
                if (sp->verify != MF_VERIFY_YES) continue;
                for (unsigned j = sp->core_lo; j < (unsigned)sp->core_lo + sp->core_len; j++)
                    if (sp->start + (int32_t)j >= 0 && sp->start + (int32_t)j > hy[a])
                        hy[a] = sp->start + (int32_t)j;
            }
        }
        if (hy[0] != hy[1])
            return "a NOP site's two alternatives disagree on the empty range (their largest "
                   "verify-YES core offset)";
    }
    return NULL;
}
