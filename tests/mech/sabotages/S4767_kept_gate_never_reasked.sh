#!/usr/bin/env bash
# S4767 ([K192], lane k192fix) -- A STALE MEMORY KEPT. The re-entry never asks a
# kept gate again, so a text whose last gate byte is behind the scan is read to
# its end instead of answering at the passed position. A hit only ever lets the
# scan go on, so no answer moves: gate_growth.py's `stop` cells (loads a byte)
# are the detector.
SAB_ID='S4767-kept-gate-never-reasked'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='a kept gate is asked at the entry alone, so the search no longer stops past the byte'\''s last occurrence'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k192fix_report.md, Tests); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4767.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(?<=ab)ab[a-z]*q" && grep -q "if (gate_113_position < scan_position)" "$REACH_TMP/o.c" && echo REACH-KEPT-GATE'
SAB_REACH_EXPECT='REACH-KEPT-GATE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (!decl) pcrec_sb_printf(c, "%sif (%s < %s) {\n", indent, h.result, posvar);'
SAB_AFTER='        if (!decl) pcrec_sb_printf(c, "%sif (%s < %s && 0) {\n", indent, h.result, posvar);   /* SABOTAGE S4767 */'
