#!/usr/bin/env bash
# S6005 -- R-68 unit (a) (docs/design/memfn/hop_limits.md rev 3 section 2.6 and 2.8): the fact never stated: every D-hors site declines, k >= 3 and the deny included. Answers unchanged (both searches are exact). Detector: wrap_shape_check.py --form skip-floor (suite simdfloor), its witnesses (`\b(\w\w)\b`, `..`, `\w\B\w`, `[^abc]{2,4}?`: the default declines, the deny hops) and its nulls (`...`, `\b[0-9a-f]{8}\b`, `\W{2}(?=a|)\W`: the hop kept, the deny's text), at every target, so red at any --every. Red by hand: lane r68a (docs/dev/lanes/r68a_report.md, "Sabotage rows").
# (Lane r68a, 2026-12-30; ids S6001-S6009 from the manager's brief.)
SAB_ID='S6005-skip-floor-never-stated'
SAB_FILE='memfn/src/finder.c'
SAB_SUITES='simdfloor'
SAB_DESC='SF_HORS_LONG is never stated: every window search declines the hop, its deny too'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6005. docs/dev/lanes/r68a_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o - --pattern "\\b[0-9a-f]{8}\\b" | grep -q "sh\\[256\\]"; then echo K8-HOPS; else echo K8-DECLINED; fi; if "$PCREC" --features all -p rx --no-captures --memfn=no-skip-floor -o - --pattern ".." | grep -q "sh\\[256\\]"; then echo DENY-HOPS; else echo DENY-DECLINED; fi'
SAB_REACH_EXPECT='K8-HOPS
DENY-HOPS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (st->whi - st->wlo + 1 >= KIT_COST_HORS_WIN_MIN || kit_opt_denied(opts, "skip-floor"))'
SAB_AFTER='    if (0 && (st->whi - st->wlo + 1 >= KIT_COST_HORS_WIN_MIN || kit_opt_denied(opts, "skip-floor")))   /* SABOTAGE S6005 */'
