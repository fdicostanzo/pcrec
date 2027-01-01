# A kit matcher is found again by its intervals, not by how many there are. S6098 is the key that is the wrong set.
# Witness `^(?:[acegikm]+1|[bdfhjln]+2)` on "bb2".
SAB_ID="S6107-state-code-matcher-shared-by-the-number-of-intervals"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_HARNESS_RXTFLAGS="--tune=-2"
SAB_DESC=$'one matcher serves two sets that have only the number of their intervals in common'
SAB_DOC_FIGURE="docs/dev/lanes/walkerfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6107"
SAB_REACH=$'"$PCREC" -p rx --features all --tune=-2 -o - --pattern $\'^(?:[acegikm]+1|[bdfhjln]+2)\' | grep -F $\'rx__walk_set1(\' >/dev/null && echo REACH-SECOND-MATCHER'
SAB_REACH_EXPECT="REACH-SECOND-MATCHER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'if (k->n == n && !memcmp(k->iv, iv, (size_t)n * sizeof *iv)) return k->name;'
SAB_AFTER=$'if (k->n == n) return k->name;   /* SABOTAGE S6107 */'
