#!/usr/bin/env bash
# S4862 ([KEEP], R-58, lane keepbyte) -- "IMPLIED" IGNORES THE SCAN'S BYTE. No answer moves:
# tests/litscan/lone_byte.py (arm memfnreach; counted loads and the emitted
# tests, tuning.md §2.59) is the detector.
SAB_ID='S4862-lone-byte-ignores-scan-byte'
SAB_FILE='memfn/src/finder.c'
SAB_SUITES='memfnreach'
SAB_DESC='row PL no longer counts the start scan'"'"'s own byte as implied, so `x\d*` searches for `x` twice'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4862.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "x\\d*" && grep -q "define RX_REQ_WHY \"dominated\"" "$REACH_TMP/o.c" && echo REACH-SCAN-IMPLIES-PICK'
SAB_REACH_EXPECT='REACH-SCAN-IMPLIES-PICK'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                int scanned = s->pres_proof.stated && b >= 0 && s->pres_proof.byte == b;'
SAB_AFTER='                int scanned = 0;   /* SABOTAGE S4862 */'
