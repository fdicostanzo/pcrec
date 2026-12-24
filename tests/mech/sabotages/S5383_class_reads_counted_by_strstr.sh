# S5383 (K158) -- the count of the class reads hands strstr the rest of the program per read.
SAB_ID='S5383-class_reads_counted_by_strstr'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='resource'
SAB_DESC='vm_cls_reads asks strstr again from each hit: same counts, and a checking C library reads the whole rest of the program each time; tests/resource Section 1f counts the text given to strstr'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5383.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^    strstr_case .N distinct classes|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    while ((q = pcrec_text_find(q, end, needle, nl)) != NULL) {'
SAB_AFTER='    while ((void)end, (q = strstr(q, needle)) != NULL) {   /* SABOTAGE S5383 */'
