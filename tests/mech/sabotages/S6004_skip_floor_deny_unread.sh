#!/usr/bin/env bash
# S6004 -- R-68 unit (a) (docs/design/memfn/hop_limits.md rev 3 section 2.6 and 2.8): the deny `skip-floor` not read, so `--memfn=no-skip-floor` does not restore the build before. Answers unchanged (both searches are exact). Detector: wrap_shape_check.py --form skip-floor (suite simdfloor), its witnesses (`\b(\w\w)\b`, `..`, `\w\B\w`, `[^abc]{2,4}?`: the default declines, the deny hops) and its nulls (`...`, `\b[0-9a-f]{8}\b`, `\W{2}(?=a|)\W`: the hop kept, the deny's text), at every target, so red at any --every. Red by hand: lane r68a (docs/dev/lanes/r68a_report.md, "Sabotage rows").
# (Lane r68a, 2026-12-30; ids S6001-S6009 from the manager's brief.)
SAB_ID='S6004-skip-floor-deny-unread'
SAB_FILE='memfn/src/finder.c'
SAB_SUITES='simdfloor'
SAB_DESC='the skip-floor deny is not read: --memfn=no-skip-floor compiles the default, the hop at k = 2 is not restored'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6004. docs/dev/lanes/r68a_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures --memfn=no-skip-floor -o - --pattern ".." | grep -q "sh\\[256\\]"; then echo DENY-HOPS; else echo DENY-DECLINED; fi; if "$PCREC" --features all -p rx --no-captures -o - --pattern ".." | grep -q "sh\\[256\\]"; then echo K2-HOPS; else echo K2-DECLINED; fi'
SAB_REACH_EXPECT='DENY-HOPS
K2-DECLINED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (st->whi - st->wlo + 1 >= KIT_COST_HORS_WIN_MIN || kit_opt_denied(opts, "skip-floor"))'
SAB_AFTER='    if ((void)opts, st->whi - st->wlo + 1 >= KIT_COST_HORS_WIN_MIN)   /* SABOTAGE S6004 */'
