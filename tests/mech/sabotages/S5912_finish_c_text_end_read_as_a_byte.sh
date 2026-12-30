# S5912 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- A match that ends at the text's end takes the reading of some byte.
# Meant for `(a+)(\s*$)?` (tests/captures/finish_pops.py).
# The right reading stays in the text, on a branch no walk takes: without it a register is set and not read, and gcc's
# -Werror refuses the C, which is no catch.
SAB_ID="S5912-finish-c-text-end-read-as-a-byte"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'a match that ends at the text\'s end takes the reading of some byte'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5912"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(a+)(\\\\s*$)?\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    pcrec_sb_printf(w->b, "%sif (at == subject_length) goto %s;\\n", ind,\n                    reading_label(w, read[d->ncls + 1]));\n'
SAB_AFTER=$'    pcrec_sb_printf(w->b, "%sif (match_start < 0) goto %s;\\n%sif (at == subject_length) goto %s;\\n", ind,\n                    reading_label(w, read[d->ncls + 1]), ind, reading_label(w, one));   /* SABOTAGE S5912 */\n'
