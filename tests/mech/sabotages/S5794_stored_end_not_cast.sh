# S5794 ([ENG-TDFA], D241, lane caprepb, 2026-12-27) -- THE STORED END IS NOT CAST (r400 F1).
# The machine code is the same; a user who builds with -Wconversion -Werror loses the build.
SAB_ID="S5794-stored-end-not-cast"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="spanstore"
SAB_DESC='the value of an end is stored without its cast to the unsigned type: -Wconversion warns at every store, gcc and clang'
SAB_DOC_FIGURE="docs/dev/lanes/caprepb_report.md, Checks run. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5794"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(dog|cat|bird|fish)" | grep -F "= (unsigned __PTRDIFF_TYPE__)(" >/dev/null && echo REACH-UNSIGNED-END'
SAB_REACH_EXPECT="REACH-UNSIGNED-END"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='end ? "%s = (unsigned __PTRDIFF_TYPE__)(%s);" : "%s = %s;"'
SAB_AFTER='end ? "%s = (%s);" : "%s = %s;"   /* SABOTAGE S5794 */'
