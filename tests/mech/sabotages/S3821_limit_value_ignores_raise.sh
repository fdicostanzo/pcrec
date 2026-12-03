# S3821 -- [GRAPH-FORM] U2c-1 BUILD-SITE-CAP (lane u2c1, 2026-12-03; r147 CAP-NARROWED's general form): `pcrec_limit_value`, the ONE accessor every limit column and the subset budget read, ignores a compile's raise-only override and answers the built-in value.
#
# Detector: tests/codegen/run_search_pinned.sh (searchpinned), §9's "whole form, big" witness,
# which raises --max-auto-dfa-elems so the DFA attempt completes. Drilled on lane u2c1's tree: under
# the plant that witness falls back to the VM (RX_ENGINE "vm", no RX_DFA_START) instead of
# stamping reverse-pass.
SAB_ID="S3821-limit-value-ignores-raise"
SAB_FILE="src/core/limits.c"
SAB_SUITES="searchpinned"
SAB_DESC='pcrec_limit_value ignores the compile'\''s raise-only override: --max-auto-dfa-elems (and every raised cap read by ID) no longer moves its limit, so a raised DFA attempt falls back to the VM'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3821."
SAB_REACH='grep -q -- "--max-auto-dfa-elems=100000000" "$TREE/tests/codegen/run_search_pinned.sh" && echo REACH-RAISED-WITNESS'
SAB_REACH_EXPECT='REACH-RAISED-WITNESS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (v) return v;'
SAB_AFTER='        if (v) return r->builtin;   /* SABOTAGE S3821 */'
