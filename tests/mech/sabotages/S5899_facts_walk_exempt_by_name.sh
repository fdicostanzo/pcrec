#!/usr/bin/env bash
# S5899 -- R-64 U2' (walk_vector.md rev 4.1 §0.7 item 12, §6, its sabotage table; r414 W9; id from main, 2026-12-29): tests/codegen/run_facts_checks.sh [facts-decisions] exempts the window search's walk macro by its FUNCTION-LIKE name pattern (`^#define [A-Z_][A-Z0-9_]*_MF[0-9]+_WV[(]`, read off the raw line). The plant drops the `[(]`, so the exemption goes by NAME alone, and a VALUE stamp named like the macro (`#define RX_MF7_WV 3`) would be skipped and never compared.
# (Lane r64u2p, 2026-12-29.) Detector: the section's in-script control (suite facts), a value stamp `RX_MF7_WV` with no decisions row beside a function-like walk macro, which must be KEPT and red the compare ("decisions != the file's stamps"); with the plant it is exempted and the control reds. Answers cannot move (a check-only plant). THE RED LINE: `FAIL: [facts-decisions-control] the walk macro's exemption is not by its function-like name pattern alone ...`.
SAB_ID='S5899-facts-walk-exempt-by-name'
SAB_FILE='tests/codegen/run_facts_checks.sh'
SAB_SUITES='facts'
SAB_DESC='the facts-decisions exemption of the walk macro goes by name alone, so a value stamp named like it is never compared; the in-script control must red'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5899. docs/dev/lanes/r64u2p_report.md carries the lane run.'
# REACH re-aimed by lane r67loop1 (R-14 CHECK-1): the BEFORE line's own spelling, `_W[VLT][(]` since RECHECK-2.
SAB_REACH='grep -c "^WALKMACRO=.*_W\[VLT\]\[(\]" "$TREE/tests/codegen/run_facts_checks.sh"'
SAB_REACH_EXPECT='1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# (Re-anchored by lane r67u1, 2026-12-30: the pattern is `_W[VLT][(]` since R-67 U1's loop and test macros, RECHECK-2.)
SAB_BEFORE="WALKMACRO='^#define [A-Z_][A-Z0-9_]*_MF[0-9]+_W[VLT][(]'   # \`[(]\`: awk -v reads backslashes"
SAB_AFTER="WALKMACRO='^#define [A-Z_][A-Z0-9_]*_MF[0-9]+_W[VLT]'   # SABOTAGE S5899: by name alone"
