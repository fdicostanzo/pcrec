# S5303 (K223) -- the macros a code block leaves live are searched for in their list.
SAB_ID='S5303-macro_list_searched'
SAB_FILE='src/gen/emit_code.c'
SAB_SUITES='resource'
SAB_DESC='code_undef_live searches its macro list for every #define line: same text, quadratic; tests/resource Section 1f reads the missing index work'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5303.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case macros|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                size_t k = n ? pcrec_names_get(&mac_at, nm, n, &probes) : SIZE_MAX;
'
SAB_AFTER='                size_t k = 0;   /* SABOTAGE S5303 */
                while (k < nmac && !(mac[k].n == n && !memcmp(mac[k].p, nm, n))) k++;
                if (k == nmac) k = SIZE_MAX;
'
