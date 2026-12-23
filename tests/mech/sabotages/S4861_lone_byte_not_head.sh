#!/usr/bin/env bash
# S4861 ([KEEP], R-58, lane keepbyte) -- THE CHAIN HEAD IS NOT SET. No answer moves:
# tests/litscan/lone_byte.py (arm memfnreach; counted loads and the emitted
# tests, tuning.md §2.59) is the detector.
SAB_ID='S4861-lone-byte-not-head'
SAB_FILE='memfn/src/finder.c'
SAB_SUITES='memfnreach'
SAB_DESC='a pick row PL decided is not put in front of the tested run, so the run is searched first and the byte is tested after it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4861.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern "(?:alpha|alps|alp)x" && grep -q ", 120, subject_length - search_from)" "$REACH_TMP/o.c" && echo REACH-PICK-BESIDE-RUN'
SAB_REACH_EXPECT='REACH-PICK-BESIDE-RUN'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if ((led[i] || (int)i == lone) && trun) head = (int)i;'
SAB_AFTER='        if (led[i] && trun) head = (int)i;   /* SABOTAGE S4861 */'
