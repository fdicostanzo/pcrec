#!/usr/bin/env bash
# S4765 ([K192], lane k192fix) -- THE MEMORY DROPPED. The re-entry asks each
# kept gate again on every landmark hit, as before K192: O(run hits x n) in one
# search. No answer moves, so the counted loads of tests/litscan/gate_growth.py
# (`linear` cells, arm memfnreach) are the detector.
SAB_ID='S4765-kept-gate-memory-dropped'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the re-entry asks a kept gate again on every run hit, whatever its kept position'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k192fix_report.md, Tests); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4765.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(?<=ab)ab[a-z]*q" && grep -q "if (gate_113_position < scan_position)" "$REACH_TMP/o.c" && echo REACH-KEPT-GATE'
SAB_REACH_EXPECT='REACH-KEPT-GATE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (!decl) pcrec_sb_printf(c, "%sif (%s < %s) {\n", indent, h.result, posvar);'
SAB_AFTER='        if (!decl) pcrec_sb_printf(c, "%s{\n", indent);   /* SABOTAGE S4765 */'
