#!/usr/bin/env bash
# S6002 -- R-68 unit (a) (docs/design/memfn/hop_limits.md rev 3 section 2.6 and 2.8): the bound one too low (k >= HORS_WIN_MIN - 1): every window of two positions keeps the hop. Answers unchanged (both searches are exact). Detector: wrap_shape_check.py --form skip-floor (suite simdfloor), its witnesses (`\b(\w\w)\b`, `..`, `\w\B\w`, `[^abc]{2,4}?`: the default declines, the deny hops) and its nulls (`...`, `\b[0-9a-f]{8}\b`, `\W{2}(?=a|)\W`: the hop kept, the deny's text), at every target, so red at any --every. Red by hand: lane r68a (docs/dev/lanes/r68a_report.md, "Sabotage rows"); ported onto main without R-67 and its REACH made POSITIVE (each state a token its own text prints: `sh[256]` the hop, `_MF1_WV(` the walk below; the compiler's rc checked: r429 COORD-1) by lane r68b (docs/dev/lanes/r68b_report.md).
# (Lane r68a, 2026-12-30; ids S6001-S6009 from the manager's brief; lane r68b, 2026-12-31.)
SAB_ID='S6002-skip-floor-bound-one-low'
SAB_FILE='memfn/src/finder.c'
SAB_SUITES='simdfloor'
SAB_DESC='the floor is two positions (one too low): no k = 2 window declines, the fact moves nothing'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6002. docs/dev/lanes/r68a_report.md carries the lane run.'
SAB_REACH='o=$("$PCREC" --features all -p rx --no-captures -o - --pattern ".."); rc=$?; if [ $rc -ne 0 ]; then echo K2-RC$rc; elif printf %s "$o" | grep -q "sh\\[256\\]"; then echo K2-HOPS; elif printf %s "$o" | grep -q "_MF1_WV("; then echo K2-DECLINED; else echo K2-NEITHER; fi'
SAB_REACH_EXPECT='K2-DECLINED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (st->whi - st->wlo + 1 >= KIT_COST_HORS_WIN_MIN || kit_opt_denied(opts, "skip-floor"))'
SAB_AFTER='    if (st->whi - st->wlo + 1 >= KIT_COST_HORS_WIN_MIN - 1 || kit_opt_denied(opts, "skip-floor"))   /* SABOTAGE S6002 */'
