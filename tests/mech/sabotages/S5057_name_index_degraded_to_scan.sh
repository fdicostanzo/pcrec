#!/usr/bin/env bash
# S5057 (K213) -- the name index starts every probe at slot 0.
SAB_ID='S5057-name_index_degraded_to_scan'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='resource'
SAB_DESC='the name index starts every probe at slot 0: same answers, each lookup a scan; tests/resource Section 1f counts the slots inspected'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5057.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|compose_case wide|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    size_t i = (size_t)pcrec_ks_fnv1a(pcrec_ks_fnv_basis, key, len);
'
SAB_AFTER='    size_t i = 0;   /* SABOTAGE S5057 */
'
