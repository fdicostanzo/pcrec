#!/usr/bin/env bash
# S5389 (D221 addendum 3, lane pairland) -- THE FRONT IS TESTED BEFORE THE TEXT.
# No answer moves: tests/litscan/text_first.py (arm memfnreach; tuning.md §2.61) is the detector: its rows as emitted read the switched order.
SAB_ID='S5389-front_before_text'
SAB_FILE='memfn/src/window_test.c'
SAB_SUITES='memfnreach'
SAB_DESC='a hit of the window search tests the byte in front and the classes before the literal text (the order PAIR moved `(?:(?<=b)|(?<=x))cd` to)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5389.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '"'"'.{3}cat'"'"' && grep -qF '"'"'"at", 2) && ('"'"' "$REACH_TMP/o.c" && echo REACH-TEXT-FIRST'
SAB_REACH_EXPECT='REACH-TEXT-FIRST'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                (w->text_first && run != (pass == 0))) {'
SAB_AFTER='                (w->text_first && run == (pass == 0))) {   /* SABOTAGE S5389 */'
