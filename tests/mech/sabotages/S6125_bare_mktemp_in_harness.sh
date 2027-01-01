# S6125 (K287, lane k287) -- one bare call planted back in the harness: on a Mac its work directory lands under /var/folders,
# outside the temp root, and nothing on Linux behaves differently. The detector is the temp-root census of
# tests/lib/run_gen_timeout_tests.sh section 8. The anchor is spelled 'mk''temp' so that the census does not read this file.
SAB_ID="S6125-bare-mktemp-in-harness"
SAB_FILE="tests/harness/run.sh"
SAB_SUITES="gentimeout"
SAB_DESC="the harness makes its work directory with a bare call (no template), which a Mac puts outside the temp root"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6125."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='WORKDIR="$(mk''temp -d "$TMPDIR/tmp.XXXXXXXXXX")"'
SAB_AFTER='WORKDIR="$(mk''temp -d)"   # SABOTAGE S6125'
