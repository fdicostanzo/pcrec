#!/usr/bin/env bash
# S4663 ([MEMFN] R-55 unit LC-1a, lane lc1a, 2026-12-19; review r255 F10) --
# pctx-run-context-unbounded: A RUN CONTEXT DEEPER THAN MF_MAX_BACK ADMITTED.
#
# WHAT IT BREAKS. r255 F10, ruled to LC-1a: the composer refuses a context
# deeper than MF_MAX_BACK, because kit_pres_ctx's view holds MF_MAX_BACK sets
# and no longer clamps (a clamp read the context as the run's own positions,
# failing open). The plant drops pres_run_check's `start < -MF_MAX_BACK`
# refusal, so a run stating w = MF_MAX_BACK + 1 reaches the readers.
#
# WHERE IT IS SEEN. G2's presence family (memfn/tests/run_g2_pres.sh), the
# generator's LC-1a ctx table: the witness "run context: w = MF_MAX_BACK + 1"
# must be refused naming MF_MAX_BACK; under the plant it is admitted (FAIL g2p
# ... a refusal not refused by its rule).
SAB_ID="S4663-pctx-run-context-unbounded"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="g2pres"
SAB_DESC="pres_run_check no longer refuses a run context deeper than MF_MAX_BACK (start below -MF_MAX_BACK), r255 F10's bound"
SAB_DOC_FIGURE="HAND-MEASURED by lane lc1a 2026-12-19 (docs/dev/lanes/lc1a_report.md \"Plants and mech\"). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4663."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (w->start < -MF_MAX_BACK)'
SAB_AFTER='    if (0 && w->start < -MF_MAX_BACK)   /* SABOTAGE S4663 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pres.sh" --reach'
SAB_REACH_EXPECT="REACH-G2P-CTX-TABLE"
