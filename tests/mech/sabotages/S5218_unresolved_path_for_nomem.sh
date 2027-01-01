# S5218 -- lane oom2, 2026-12-23. K226 (the class: want of memory read as an answer about a file): `realpath` out of memory is taken for a path that does not resolve, so an `include` line is refused as unresolved instead of the compile for want of memory (a fixture reached through a symlinked directory would also show the reach graph naming other files).
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5218
SAB_ID="S5218-unresolved-path-for-nomem"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:alloc"
SAB_DESC='a path that could not be resolved for want of memory is taken for one that does not resolve'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5218."
SAB_REACH_POP='tests/core/alloc_check.c|"pcrec_rxt_reach_fragments"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (there.is == KS_NOT_KNOWN) rxt_unread(a, by, path, there.why);'
SAB_AFTER='    /* SABOTAGE S5218 */'
