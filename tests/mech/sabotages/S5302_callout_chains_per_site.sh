# S5302 (K223) -- --list-callouts searches the reach graph again for every site.
SAB_ID='S5302-callout_chains_per_site'
SAB_FILE='src/dump/callouts_dump.c'
SAB_SUITES='resource'
SAB_DESC='--list-callouts finds the chains again for every site: same listing, quadratic; tests/resource Section 1f counts the searches'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5302.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^lcr1="..lc_records|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (c->g != g) { c->g = g; c->ch = pcrec_rxt_reach_chains(&cx->arena, g); }
'
SAB_AFTER='    c->ch = pcrec_rxt_reach_chains(&cx->arena, g);   /* SABOTAGE S5302 */
'
