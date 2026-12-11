#!/usr/bin/env bash
# S3728 ([CHECKERS] U2 stage A, lane gfu2; docs/design/checkers/checkers.md §3.6, r129 A5) -- the rev-end form W's by-name AXIS D lookup names the wrong candidate (`seeded` for `constant`)
# Detector: the harness's `-Werror` (r147 S3728-WERROR): the plant moves no answer (16 cells AGREE); the emitted form-W walk then carries an unused `rx_reverse_seed_state` seed table, which fails the harness's compile under `-Werror`. No structural check reads form W's seed text yet (run_b3_checks.sh G4 compares forward and anchored tables only; extending it to reverse seed tables is PLAN, U2e).
# Re-anchored (lane u2c1, r147 CAND-NAMED-WALKER): the by-name lookup is gone;
# form W now SELECTS `constant` because AXIS D's `seeded` declines on
# `UnanchStart.formw`. The plant drops that fact from the reverse form's
# selection input, so `seeded` is selected for form W again: the same wrong
# object the by-name plant chose (measured on `\B$`: one more seed_state
# reference, the unused table).
# Reach: `\B$` takes form one-seed (--emit-facts' end_mark), the form-W walk whose reverse form the lookup sets. The row
# guards the reader checkers.md §3.6 names: the positional `&dfa_seeds[1]` it replaced would have been re-aimed silently by a
# prepended `primed` row; the by-name lookup makes that re-aim a one-word edit this plant performs.
SAB_ID='S3728-formw-seed-by-name-wrong'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='endmark'
SAB_DESC='the rev-end form W'\''s reverse form is selected without its form-W fact, so AXIS D selects `seeded` instead of `constant`'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3728.'
SAB_REACH='"$PCREC" --emit-facts --features all --pattern "\\B$" | grep -F "form=one-seed" >/dev/null && echo REACH-FORM'
SAB_REACH_EXPECT='REACH-FORM'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    rus.formw = formw;'
SAB_AFTER='    rus.formw = false;   /* SABOTAGE S3728 */'
