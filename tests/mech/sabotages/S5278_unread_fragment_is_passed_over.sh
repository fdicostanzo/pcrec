# S5278 -- lane notknown, 2026-12-23. K234: a fragment that could not be opened is its own refusal, which a reader of fragments passes over: the entry is read as if the fragment held nothing, exit 0.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5278
SAB_ID="S5278-unread-fragment-is-passed-over"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="resource"
SAB_DESC='an included fragment that could not be opened is passed over as a broken one'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5278."
SAB_REACH_POP='tests/core/alloc_check.c|"pcrec_rxt_reach_fragments"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (opened.is == KS_NOT_KNOWN) rxt_unread(p->arena, p->by, p->path, opened.why);'
SAB_AFTER='    if (opened.is == KS_NOT_KNOWN && !p->fragment) rxt_unread(p->arena, p->by, p->path, opened.why);   /* SABOTAGE S5278 */'
