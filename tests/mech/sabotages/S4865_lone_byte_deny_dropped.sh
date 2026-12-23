#!/usr/bin/env bash
# S4865 ([KEEP], R-58, lane keepbyte) -- THE ROW'S SWITCH IS DEAD. No answer moves:
# tests/litscan/lone_byte.py (arm memfnreach; counted loads and the emitted
# tests, tuning.md §2.59) is the detector.
SAB_ID='S4865-lone-byte-deny-dropped'
SAB_FILE='memfn/src/finder.c'
SAB_SUITES='memfnreach'
SAB_DESC='row PL loses its deny, so --memfn=no-lone-byte still tests the byte (a caller cannot take the extra memchr away)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4865.'
SAB_REACH='"$PCREC" --features all -p rx --memfn=no-lone-byte -o "$REACH_TMP/o.c" --pattern "foo\\d*," && grep -q "define RX_REQ_WHY \"dominated\"" "$REACH_TMP/o.c" && echo REACH-LONE-DENIED'
SAB_REACH_EXPECT='REACH-LONE-DENIED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='{ 1, 0, 0, 0 }, "lone-byte", FB_UNMEASURED_DEFAULT, "R-58",'
SAB_AFTER='{ 1, 0, 0, 0 }, NULL /* SABOTAGE S4865 */, FB_UNMEASURED_DEFAULT, "R-58",'
