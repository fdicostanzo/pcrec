#!/usr/bin/env bash
# S4860 ([KEEP], R-58, lane keepbyte) -- THE FIELD IS SET FROM THE PICK, NOT FROM THE ROW. No answer moves:
# tests/litscan/lone_byte.py (arm memfnreach; counted loads and the emitted
# tests, tuning.md §2.59) is the detector.
SAB_ID='S4860-pres-lone-set-from-pick'
SAB_FILE='memfn/src/finder.c'
SAB_SUITES='memfnreach'
SAB_DESC='mf_class.pres_lone is set wherever the pick is implied by nothing, whether or not row PL decided it, so with PL and P2 both denied pcrec still takes `lone-test` and hands no start over (r280 F1)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4860.'
SAB_REACH='"$PCREC" --features all -p rx --memfn=no-lone-byte,no-fd-pres-g1 -o "$REACH_TMP/o.c" --pattern "foo\\d*," && grep -q "define RX_REQ_HANDOFF \"0\"" "$REACH_TMP/o.c" && echo REACH-BOTH-DENIED-HANDS-OFF'
SAB_REACH_EXPECT='REACH-BOTH-DENIED-HANDS-OFF'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                    q.facts |= SF_LONE_BYTE;'
SAB_AFTER='                    q.facts |= SF_LONE_BYTE, cls->pres_lone = 1;   /* SABOTAGE S4860 */'
