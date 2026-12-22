#!/usr/bin/env bash
# S4858 ([KEEP], R-58, lane keepbyte) -- "IMPLIED" IGNORES THE RUN'S BYTES. No answer moves:
# tests/litscan/lone_byte.py (arm memfnreach; counted loads and the emitted
# tests, tuning.md §2.59) is the detector.
SAB_ID='S4858-lone-byte-ignores-run-bytes'
SAB_FILE='memfn/src/finder.c'
SAB_SUITES='memfnreach'
SAB_DESC='row PL no longer counts a byte the tested run holds as implied, so `foo.*bar` gains a memchr for `b` in front of the search for `bar`'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4858.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "foo.*bar" && grep -q "define RX_REQ_RUN \"626172@0\"" "$REACH_TMP/o.c" && echo REACH-RUN-HOLDS-PICK'
SAB_REACH_EXPECT='REACH-RUN-HOLDS-PICK'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (!scanned && !(b >= 0 && kit_pos_in(held, (unsigned)b)))'
SAB_AFTER='                if (!scanned)   /* SABOTAGE S4858 */'
