#!/usr/bin/env bash
# S5390 (D221 addendum 3, lane pairland) -- THE ORDER IGNORES ITS SWITCH.
# No answer moves: tests/litscan/text_first.py (arm memfnreach; tuning.md §2.61) is the detector: its switched rows read the emitted order.
SAB_ID='S5390-text_first_ignores_switch'
SAB_FILE='memfn/src/window_efind.c'
SAB_SUITES='memfnreach'
SAB_DESC='--memfn=no-text-first is listed and does nothing'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5390.'
SAB_REACH='"$PCREC" --features all -p rx --memfn=no-text-first -o "$REACH_TMP/o.c" --pattern '"'"'.{3}cat'"'"' && grep -qF '"'"'&& !memcmp('"'"' "$REACH_TMP/o.c" && echo REACH-TEXT-FIRST-DENY'
SAB_REACH_EXPECT='REACH-TEXT-FIRST-DENY'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    w->text_first = !kit_opt_denied(d->s->opts, "text-first");'
SAB_AFTER='    w->text_first = 1;   /* SABOTAGE S5390 */'
