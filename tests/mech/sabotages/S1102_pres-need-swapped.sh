#!/usr/bin/env bash
# S1102 (lane b3afix, [MEMFN] R17-b' B3a review MAJOR-2) -- the presence spans' NEED is swapped (REQUIRED where a DFA scan fronts the route, OPTIONAL on VM_ATTEMPT): answer- and byte-invisible before B3b, since no row renders the stated spans; its detector is C10 check 7 (tests/memfn/c10_presence.tsv), which lands with main's apply of docs/design/memfn/r17b_prime/b3a/proposed/c10_presence.diff
SAB_ID="S1102-pres-need-swapped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="memfndeleg harness"
SAB_HARNESS_TARGET="tests/lookaround/k262_needed_proof.rxt"
SAB_DESC="the presence spans' NEED is swapped in req_entry_need (REQUIRED where the scan in front proves the needed bytes, OPTIONAL where nothing does); C10 check 7 reads the stated need off the MFPRES record of each presence fixture, and the K262 cases give up where an unproven run is tested in part"
SAB_REACH='test -f "$TREE/tests/memfn/c10_presence.tsv" && grep -q "the presence fixtures" "$TREE/tests/memfn/run_deleg_sites.sh" && echo REACH-C10-PRESENCE-FIXTURES'
SAB_REACH_EXPECT="REACH-C10-PRESENCE-FIXTURES"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return proven ? MF_OPTIONAL : MF_REQUIRED;'
SAB_AFTER='    return proven ? MF_REQUIRED : MF_OPTIONAL;   /* SABOTAGE S1102 */'
SAB_DOC_FIGURE="HAND-MEASURED by lane b3afix: see docs/dev/lanes/b3a_report.md §9 (the solo mech run of this row, reach:ok(1/1),memfndeleg:5fail/13pass DETECTED at ebfb5a88a)."

# RE-AIMED 2026-12-25 (lane k262fix, K262), intent re-verified: each entry's need asks what the scan proves of it, where the site kind decided for all; the plant still swaps it, and the K262 cases are its second detector.
