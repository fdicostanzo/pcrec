# S3951 -- [CHECKERS] r164 R-14 (lane u2efix, 2026-12-04): a NEW start-state reader bypasses the start-index accessor: the ENG_ATTEMPT `\G` BOUND row reads `s1u[]` by hand again
#
# Witness: tests/core/ (start_readers_check.py: `cand_bound_gstart_attempt_applies` reads a start state directly
# and is not a census row). Answer-neutral on every corpus pattern (no product machine reaches ENG_ATTEMPT), so
# only the structural check can see it: that is the check's reason.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3951
SAB_ID="S3951-start-reader-bypass"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC='the ENG_ATTEMPT \G BOUND row reads s1u by hand, bypassing pcrec_dfa_interior_dead (r164 R-14: a reader outside the census)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3951."
SAB_REACH_POP='tests/core/start_readers.tsv|^src/|19'
SAB_COUNT=1
SAB_BEFORE='{ return pcrec_emit_one_attempt(s->cx) || pcrec_dfa_interior_dead(s->d); }'
SAB_AFTER='{ for (int u = 0; u < s->d->natoms; u++) if (s->d->s1u[u] >= 0) return pcrec_emit_one_attempt(s->cx); return true; }   /* SABOTAGE S3951 */'
