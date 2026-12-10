# S3870 -- [CHECKERS] U2d (lane u2d, 2026-12-03): the phase is dropped from the state key (hash and compare): an ADMIT state merges with an equal-content RESOLVE state; caught by the exact counts and the phase/twin facts (r162: the phase-closure clause among them). The COMPARE edit alone is S3934 (r162 CHECKS-2; its net is the collide pass); the hash edit alone is answer- and size-identical (not a defect: the compare keeps the phases apart)
#
# Witness: tests/core/product_check.c (vs libpcre2; count rows read the build trace).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3870
SAB_ID="S3870-phase-out-of-key"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the phase is dropped from the state key (hash and compare): an ADMIT state merges with an equal-content RESOLVE state; caught by the exact counts and the phase/twin facts'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3870."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ab\{250\}\)b\*|1"
SAB_COUNT=1
SAB_BEFORE='    if (phase) h = fnv1a_32_mix(h, 0x5e50u + (uint32_t)phase);   /* U2d */'
SAB_AFTER='    (void)phase; /* SABOTAGE S3870 */'
SAB_FILE2="src/ir/dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='        if (s->eolvar == eolvar && s->endvar == endvar && s->gchk == gchk &&
            s->phase == phase) {'
SAB_AFTER2='        if (s->eolvar == eolvar && s->endvar == endvar && s->gchk == gchk) { /* SABOTAGE S3870 */'
