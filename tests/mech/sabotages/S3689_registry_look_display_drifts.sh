# S3689 ([GRAPH-FORM] U1) -- A LOOKAROUND REGISTRY ROW'S DISPLAYED ENGINES
# DRIFT FROM THE DECISION.
#
# THE CLAIM (graph_form.md §2.3): since U1 the lookaround's VM_ONLY DECISION is
# the `lookaround` lowering row's mask; registry.c's 18 `pcrec_laport_group`
# rows only DISPLAY it (`--list-syntax`, the compliance index), and
# tests/registry/registry_check.c's `check_look_row_tie` holds the two displays
# equal. This is S126's mutation before its U1 re-aim: it no longer moves an
# answer (the walk does not read the stamp's mask for A_LOOK), so only the tie
# can see it.
SAB_ID='S3689-registry-look-display-drifts'
SAB_FILE='src/parse/registry.c'
SAB_SUITES='registry'
SAB_DESC='the (?=...) registry row displays ANY_ENGINE while the lookaround lowering row decides VM_ONLY: the registry'"'"'s display drifts from the decision'
SAB_DOC_FIGURE='graph_form.md §2.3 (the 18-row tie). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3689'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='GROUP_LA('"'"'='"'"',  "(?=...)",       "positive lookahead"),'
SAB_AFTER='/* SABOTAGE S3689: this ROW alone widened to ANY_ENGINE */
{RK_GROUP, '"'"'='"'"', NULL, "(?=...)", M_lookaround, FLAV_PCRE2, ANY_ENGINE, RS_MODULE, RD_MODULE, NULL, NULL, 0, "positive lookahead", ROADMAP_PLANNED, QF_YES, NULL, 0, NULL, {PORT_FN, false, 0, NULL, pcrec_laport_group}, NO_PORT, NULL},'
