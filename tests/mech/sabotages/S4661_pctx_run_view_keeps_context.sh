#!/usr/bin/env bash
# S4661 ([MEMFN] R-55 unit LC-1a, lane lc1a, 2026-12-19) -- pctx-run-view-keeps-context:
# THE RUN'S OWN VIEW KEEPS ITS CONTEXT'S LENGTH.
#
# WHAT IT BREAKS. landctx_design.md rev 3.1 "The readers raised" and "The
# statement": kit_pres_run_span returns the run's OWN positions, its context
# (w span indexes before position 0) stepped over, `len` L. The plant steps
# the sets over w but keeps the widened `len` w + L, so every reader of the
# run (kit_run_decide, run_part_terms, the finder) reads w positions past the
# run and the reply's `n` is no longer L (memfn.h mf_run_reply, MF_SITE_ABI 31).
# Byte-invisible on pcrec's corpus (nothing states a context before unit 4).
#
# WHERE IT IS SEEN. G2's presence family (memfn/tests/run_g2_pres.sh): the
# generator's LC-1a TWIN (g2_pres_gen.c ctx_twin) defines each even site's
# statement WIDENED in a fresh art and holds its links, run reply, form and
# text equal to the plain site's; under the plant the widened run's reply and
# text differ (FAIL g2p ... LC-1a twin).
SAB_ID="S4661-pctx-run-view-keeps-context"
SAB_FILE="memfn/src/presence.c"
SAB_SUITES="g2pres"
SAB_DESC="kit_pres_run_span steps the run's sets over its context but keeps the widened len (w + L), so the run's readers see w positions past the run"
SAB_DOC_FIGURE="HAND-MEASURED by lane lc1a 2026-12-19 (docs/dev/lanes/lc1a_report.md \"Plants and mech\"). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4661."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    v.len = (uint16_t)(v.len - c.w);'
SAB_AFTER='    v.len = (uint16_t)(v.len - 0 * c.w);   /* SABOTAGE S4661 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pres.sh" --reach'
SAB_REACH_EXPECT="REACH-G2P-CTX-TWIN"
