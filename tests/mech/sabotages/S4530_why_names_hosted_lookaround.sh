# S4530 -- K190 (review r232, lane u3fix, 2026-12-13): the ONE WHY WALK counts every `product` lookbehind as DFA-excluding (its `attempt_form` argument forced true), so `--engine=dfa`'s refusal and `RX_ENGINE_WHY` name a lookbehind the checker product HOSTS instead of the node that really needs the VM
#
# The defect this row binds is the one K190 fixed: before it the walk took the
# attempt's product record beside the excluding nodes, so `(?<=foo)\Kbar` was
# refused as "(?<=...) requires the VM engine" (offset 0) though the DFA hosts
# the lookbehind and `\K` (offset 8) is the cause. The plant is NARROW: only
# the naming walk moves; `forces_registry` keeps its own `false`, so no engine
# moves (an answer-level suite cannot see it, which is why this row exists).
# Witness: tests/core/run_core_tests.sh's K190 rows (12 refusals, 2 stamps)
# and the attempt-look block's `(?<=ab)c\K` row.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4530
SAB_ID="S4530-why-names-hosted-lookaround"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="core"
SAB_DESC='the ONE WHY walk names a hosted product lookbehind as the DFA-excluding node (K190 re-opened: (?<=foo)\Kbar names (?<=...), not \K)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4530."
SAB_REACH='"$TREE/build/pcrec" -p rx --features all --engine=dfa -o r.c --pattern "(?<=foo)\Kbar" 2>&1 >/dev/null | head -1'
SAB_REACH_EXPECT='\K requires the VM engine, which --engine=dfa excludes (pattern offset 8)'
SAB_COUNT=1
SAB_BEFORE='        earliest_dfa_excluding(cx, root, pcrec_scan_may_attempt(cx), &n);'
SAB_AFTER='        earliest_dfa_excluding(cx, root, true, &n); /* SABOTAGE S4530 */'
