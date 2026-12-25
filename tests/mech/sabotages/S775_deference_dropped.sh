#!/usr/bin/env bash
# S775 ([OPT-REVEND] L2, lane revbuild; docs/design/locate_finish.md §4.3 (LR-G6); docs/dev/lanes/revbuild_report.md) -- PRESENCE no longer defers to a walk that asks for none: a pre-check is admitted ahead of the walk.
# Detector: the walk's own assertion refuses the compile (`internal error: a whole-window pre-check was admitted ahead of the rev-end walk`) on every walking pattern with a necessary byte.
SAB_ID='S775-deference-dropped'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='harness'
SAB_DESC='PRESENCE no longer defers to a walk that asks for none: a pre-check is admitted ahead of the walk'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S775.'
SAB_HARNESS_TARGET='tests/assertions/rev_end.rxt'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "abc$" && grep -qF "#define RX_REQ_WHY \"dominated\"" "$REACH_TMP/o.c" && echo REACH-DOMINATED'
SAB_REACH_EXPECT='REACH-DOMINATED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-AIMED 2026-12-24 (lane needbyte, K249): the deference is the answer CLP_SELF of `req_proving_scan`. Intent unchanged.
SAB_BEFORE='    if (req_proving_scan(s->cx, &cs) == CLP_SELF && scan_proves_needed(s->cx)) return true;'
SAB_AFTER='    req_proving_scan(s->cx, &cs);   /* SABOTAGE S775: the CLP_SELF deference dropped */'

# RE-AIMED 2026-12-25 (lane k262, K262), intent re-verified: the anchor carries the new conjunct; the plant is unchanged.
