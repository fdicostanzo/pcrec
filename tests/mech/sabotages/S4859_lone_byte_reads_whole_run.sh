#!/usr/bin/env bash
# S4859 ([KEEP], R-58, lane keepbyte) -- "IMPLIED" READS THE WHOLE RUN. No answer moves:
# tests/litscan/lone_byte.py (arm memfnreach; counted loads and the emitted
# tests, tuning.md §2.59) is the detector.
SAB_ID='S4859-lone-byte-reads-whole-run'
SAB_FILE='memfn/src/finder.c'
SAB_SUITES='memfnreach'
SAB_DESC='the bytes a TESTED run proves are read from the whole run and not from the 8 positions the pre-check compares, so a byte outside them is tested nowhere and its text is quadratic again (r280 F2)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4859.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern "(?<=key=)[a-z]+[^#]*zbcdefghijklmnopqrs[^#]*z(?:\$|^)" && grep -q ", 122, subject_length - search_from)" "$REACH_TMP/o.c" && echo REACH-BYTE-OUTSIDE-TESTED'
SAB_REACH_EXPECT='REACH-BYTE-OUTSIDE-TESTED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            fd_run_bytes(rs, cls->run.ver_lo, cls->run.ver_len, held);'
SAB_AFTER='            fd_run_bytes(rs, 0, rs->len, held);   /* SABOTAGE S4859 */'
