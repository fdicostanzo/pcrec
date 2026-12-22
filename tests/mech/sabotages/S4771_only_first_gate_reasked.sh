#!/usr/bin/env bash
# S4771 ([K192], lane k192fix2; review r273 F2) -- ONLY THE FIRST GATE IS ASKED
# AGAIN. With two gates or more the others keep a position the scan has
# passed, so a text whose last such byte is behind the scan is read to its
# end. No answer moves: gate_growth.py's three-gate `stop` cell (arm
# memfnreach) is the detector. Reached only under --memfn=no-fd-pres-pick.
SAB_ID='S4771-only-first-gate-reasked'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the re-entry asks the first kept gate alone again, so a further byte passed for the last time does not stop the search'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k192fix2_report.md, F2); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4771.'
SAB_REACH='"$PCREC" --features all --memfn=no-fd-pres-pick -p rx -o "$REACH_TMP/o.c" --pattern "x.{0,3}ab.{0,3}q[0-9]*7" && [ "$(grep -c "if (gate_[0-9]*_position < scan_position)" "$REACH_TMP/o.c")" -eq 3 ] && echo REACH-THREE-GATES'
SAB_REACH_EXPECT='REACH-THREE-GATES'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (!decl) pcrec_sb_printf(c, "%sif (%s < %s) {\n", indent, h.result, posvar);'
SAB_AFTER='        if (!decl && i > 0) break;   /* SABOTAGE S4771 */
        if (!decl) pcrec_sb_printf(c, "%sif (%s < %s) {\n", indent, h.result, posvar);'
