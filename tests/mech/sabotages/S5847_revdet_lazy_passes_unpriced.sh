#!/usr/bin/env bash
# S5847 (lane k276, 2026-12-28; K276) -- revdet-lazy-passes-unpriced.
#
# WHAT IT BREAKS. a lazy loop on the backward walk runs its body again for each
# iteration past its minimum, with the scan's own writes still on the trail. The
# price leaves the second runs out, so the stamped trail is short and the
# artifact gives up (PCREC_ERR_FRAMES) on texts it can answer.
#
# WHERE IT IS SEEN. tests/rungselect/k276_lazy_trail.rxt (libpcre2's answers), and
# tests/vm/need_check.py, which counts the entries.
SAB_ID="S5847-revdet-lazy-passes-unpriced"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="harness ceiling"
SAB_HARNESS_TARGET='tests/rungselect/k276_lazy_trail.rxt'
SAB_DESC='the body runs of a lazy extension on the backward walk are left out of the trail price'
SAB_DOC_FIGURE="Read the figure from a run: bash tests/mech/run_sabotage_matrix.sh S5847."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                c->trail = base + (a->u.rep.rmax + again) * periter;'
SAB_AFTER='                c->trail = base + (a->u.rep.rmax + 0 * again) * periter;   /* SABOTAGE S5847 */'
