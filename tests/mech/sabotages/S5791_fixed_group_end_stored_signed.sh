# S5791 ([ENG-TDFA], D241, lane caprepb, 2026-12-27) -- A FIXED GROUP'S END IS STORED SIGNED AGAIN.
# Group 0 keeps the form: the match's own end is free, and later groups join (25 of 542 splits, the design's table 1.3).
SAB_ID="S5791-fixed-group-end-stored-signed"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="spanstore"
SAB_DESC='the per-group fill writes each end with the signed type while group 0 keeps the unsigned one; gcc joins the later groups'
SAB_DOC_FIGURE="docs/dev/lanes/caprepb_report.md, Checks run. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5791"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(ab|cd)(ef|gh)" | grep -F "*(unsigned __PTRDIFF_TYPE__ *)&capture_spans[2][1]" >/dev/null && echo REACH-UNSIGNED-END'
SAB_REACH_EXPECT="REACH-UNSIGNED-END"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='span_store(cx, s->spans, n, j == 1, v));'
SAB_AFTER='pcrec_sb_fragf(&cx->arena, "%s[%d][%d] = %s;", s->spans, n, j, v));   /* SABOTAGE S5791 */'
