# S5790 ([ENG-TDFA], D241, lane caprepb, 2026-12-27) -- GROUP 0'S END IS STORED SIGNED AGAIN.
# The premise of the repair undone in one of its two writers: gcc joins the match's start and end into one 16-byte store.
SAB_ID="S5790-group0-end-stored-signed"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="spanstore"
SAB_DESC='group 0 writes its end with the slot'"'"'s own signed type, so gcc joins start and end into one store and the next search waits for it; no answer moves'
SAB_DOC_FIGURE="docs/dev/lanes/caprepb_report.md, Checks run. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5790"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(dog|cat|bird|fish)" | grep -F "*(unsigned __PTRDIFF_TYPE__ *)&capture_spans[0][1]" >/dev/null && echo REACH-UNSIGNED-END'
SAB_REACH_EXPECT="REACH-UNSIGNED-END"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='span_store(cx, a, 0, true, pcrec_sb_fragf(&cx->arena, "(ptrdiff_t)%s", s->end)),'
SAB_AFTER='pcrec_sb_fragf(&cx->arena, "%s[0][1] = (ptrdiff_t)%s;", a, s->end),   /* SABOTAGE S5790 */'
