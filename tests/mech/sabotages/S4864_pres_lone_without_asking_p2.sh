#!/usr/bin/env bash
# S4864 ([KEEP], R-58, lane keepbyte) -- THE FIELD IS SET WITHOUT ASKING P2. No answer moves:
# tests/litscan/lone_byte.py (arm memfnreach; counted loads and the emitted
# tests, tuning.md §2.59) is the detector.
SAB_ID='S4864-pres-lone-without-asking-p2'
SAB_FILE='memfn/src/finder.c'
SAB_SUITES='memfnreach'
SAB_DESC='mf_class.pres_lone is set on every pick row PL decides, also where P2 (here denied) would not have dropped it, so pcrec takes `lone-test` and loses the handoff'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4864.'
SAB_REACH='"$PCREC" --features all -p rx --memfn=no-fd-pres-g1 -o "$REACH_TMP/o.c" --pattern "(?<=ab|b)a" && grep -q "define RX_REQ_HANDOFF \"0\"" "$REACH_TMP/o.c" && echo REACH-P2-DENIED-HANDS-OFF'
SAB_REACH_EXPECT='REACH-P2-DENIED-HANDS-OFF'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            cls->pres_lone = p2 < FD_NROWS &&'
SAB_AFTER='            cls->pres_lone = 1 || p2 < FD_NROWS &&   /* SABOTAGE S4864 */'
