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
# REACH (r158 S3821-REACH; it was a static grep of the suite file, which printed on the plant too):
# the witness compiles to the VM at the built-in budget and to the DFA only when raised, so the
# raised compile's DFA is the accessor's raise branch answering.
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/d.c" --pattern "(?:[a-z]{0,8192})\z" >/dev/null 2>&1 && grep -q "define RX_ENGINE \"vm\"" "$REACH_TMP/d.c" && "$PCREC" -p rx --features all --max-auto-dfa-elems=100000000 -o "$REACH_TMP/r.c" --pattern "(?:[a-z]{0,8192})\z" >/dev/null 2>&1 && grep -q "define RX_ENGINE \"dfa\"" "$REACH_TMP/r.c" && echo REACH-RAISED-WITNESS'
SAB_REACH_EXPECT='REACH-RAISED-WITNESS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (v) return v;'
SAB_AFTER='        if (v) return r->builtin;   /* SABOTAGE S3821 */'
