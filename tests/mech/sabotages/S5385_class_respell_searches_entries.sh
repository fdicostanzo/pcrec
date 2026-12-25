# S5385 (K158) -- the class re-spelling searches its entries for each read.
SAB_ID='S5385-class_respell_searches_entries'
SAB_FILE='src/gen/vm_stmt.c'
SAB_SUITES='resource'
SAB_DESC='pcrec_vm_stmt_respell compares a read with every entry in turn: same text, quadratic in the distinct classes; tests/resource Section 1f counts the index steps, which are then none'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5385.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case vmrespell|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            const size_t r = pcrec_names_get(&at, hit, read_head(hit), &probes);'
SAB_AFTER='            size_t r = 0;   /* SABOTAGE S5385 */
            while (r < (size_t)n && strncmp(hit, from[r], strlen(from[r])) != 0) r++;
            if (r == (size_t)n) r = SIZE_MAX;'
