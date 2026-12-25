# S5384 (K158) -- the class re-spelling hands strstr the rest of the program per read.
SAB_ID='S5384-class_respell_by_strstr'
SAB_FILE='src/gen/vm_stmt.c'
SAB_SUITES='resource'
SAB_DESC='pcrec_vm_stmt_respell asks strstr again from each hit: same text, and a checking C library reads the whole rest of the program each time; tests/resource Section 1f counts the text given to strstr'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5384.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^    strstr_case .N distinct classes|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='(hit = pcrec_text_find(q, end, needle, nl)) != NULL'
SAB_AFTER='(void)nl, (hit = strstr(q, needle)) != NULL'
