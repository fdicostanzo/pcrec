#!/usr/bin/env bash
# S5022 (lane classfold, 2026-12-22, K211) -- a fold copies the list of the class it widens.
#
# WHAT IT BREAKS. K211: n one-letter branches keep n copies of the growing class, 1,443 MB at 16,000. No answer moves, and the count of copies does not see it: the copy is made beside it.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (letters 16000), a memory ceiling.
SAB_ID="S5022-altnf-fold-copies-the-class"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='a fold copies the list of the class it widens'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5022."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_cpset_add_set(&g->set, j->cl[p]->iv, j->cl[p]->n);
'
SAB_AFTER='    PcrecCpSet was = g->set;   /* SABOTAGE S5022 */
    pcrec_cpset_init(&g->set, &r->cx->arena);
    pcrec_cpset_add_set(&g->set, was.iv, was.n);
    pcrec_cpset_add_set(&g->set, j->cl[p]->iv, j->cl[p]->n);
'
