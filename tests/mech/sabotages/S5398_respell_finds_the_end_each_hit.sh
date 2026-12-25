# S5398 (K158, r351 F2) -- the re-spelling pass looks for the text's end at every hit.
SAB_ID='S5398-respell_finds_the_end_each_hit'
SAB_FILE='src/gen/vm_stmt.c'
SAB_SUITES='resource'
SAB_DESC='pcrec_vm_stmt_respell asks strlen for the end of the text at each hit: same output, quadratic, and no strstr to count; tests/resource Section 1f counts what strlen walks'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5398.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|strstr_case .N distinct classes, re-spelled|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        while ((hit = pcrec_text_find(q, end, needle, nl)) != NULL) {'
SAB_AFTER='        while ((hit = pcrec_text_find(q, q + strlen(q), needle, nl)) != NULL) {   /* SABOTAGE S5398 */'
