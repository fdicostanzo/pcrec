# S4555 — [ENG-TDFA] U3 (review r240 F5): the manifest's one `start-reset`
# witness row is DELETED. Before r240 the manifest arm's count control read
# the file it checked, so a deleted row moved both sides and stayed silent
# (with S4551 planted as well, the manifest arm went green).
#
# THE DETECTOR is `run_facts_checks.sh` [facts-groups] (a): the witness arm's
# count against the literal GO_EXPECT pins (8), and the reason coverage off
# facts.h's PF_GO_REASON_ROWS (start-reset has no witness row).
SAB_ID="S4555-group-offsets-manifest-row-deleted"
SAB_FILE="docs/design/dfa_engine/dfa_captures/fixcap_witness.tsv"
SAB_SUITES="facts"
SAB_DESC="[ENG-TDFA] the group_offsets manifest loses its start-reset witness row (a comment line now), so the check would compare one row fewer and witness no start-reset reason"
SAB_DOC_FIGURE="facts:1fail+ expected -- [facts-groups] manifest: witness 7 rows, pinned 8; reason start-reset has no witness row. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4555."
SAB_COUNT=1
SAB_BEFORE='start-reset	a\\K(b)'
SAB_AFTER='#SABOTAGE S4555 deleted	a\\K(b)'
