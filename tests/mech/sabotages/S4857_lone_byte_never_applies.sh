#!/usr/bin/env bash
# S4857 ([KEEP], R-58, lane keepbyte) -- THE ROW NEVER APPLIES. No answer moves:
# tests/litscan/lone_byte.py (arm memfnreach; counted loads and the emitted
# tests, tuning.md §2.59) is the detector.
SAB_ID='S4857-lone-byte-never-applies'
SAB_FILE='memfn/src/finder.c'
SAB_SUITES='memfnreach'
SAB_DESC='the kit'"'"'s PRES row PL never holds, so a needed byte that nothing implies is dropped again where P2 calls it redundant or P3 tests the run: the K199 text is quadratic and `foo\d*,` reads a text with no comma to its end'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4857.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "foo\\d*," && grep -q ", 44, subject_length - search_from)" "$REACH_TMP/o.c" && echo REACH-LONE-COMMA'
SAB_REACH_EXPECT='REACH-LONE-COMMA'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (!scanned && !(b >= 0 && kit_pos_in(held, (unsigned)b)))'
SAB_AFTER='                if (0 && !scanned && !(b >= 0 && kit_pos_in(held, (unsigned)b)))   /* SABOTAGE S4857 */'
