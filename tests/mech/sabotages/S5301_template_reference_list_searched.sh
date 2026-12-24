# S5301 (K223) -- a template's reference list is searched from its start.
SAB_ID='S5301-template_reference_list_searched'
SAB_FILE='src/parse/subst_template.c'
SAB_SUITES='resource'
SAB_DESC='st_ref searches the reference list for each name: same template, quadratic; tests/resource Section 1f reads the missing index work in the record of the names'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5301.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^for kind in substnames|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        const size_t k = pcrec_names_get(&ps->ref_names, name, len, &ps->name_probes);
        if (k != SIZE_MAX) return (int)k;
'
SAB_AFTER='        for (int r = 0; r < t->nrefs; r++)   /* SABOTAGE S5301 */
            if (t->refs[r].name && strlen(t->refs[r].name) == len
                && !memcmp(t->refs[r].name, name, len)) return r;
'
