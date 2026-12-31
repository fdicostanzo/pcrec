#!/usr/bin/env bash
# S6071 (lane featmixfix, 2026-12-31) -- [FACT-PROOF] (r449 F7) a listing that calls a group that moves one that is never set. Detector: WRONG lines of kind `dead`, each with a text that sets the group.
SAB_ID="S6071-moving-group-called-never-set"
SAB_FILE="src/facts/facts.c"
SAB_SUITES="factproof"
SAB_DESC='`group_offsets` says `dead` for a group it tracks'
SAB_DOC_FIGURE="Validated at landing (docs/dev/lanes/featmixfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6071."
SAB_REACH_POP='tests/factproof/floors.tsv|floor.dead|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            pcrec_sb_printf(&sb, "tracked(%s)", pf_go_reason_name[g->reason]);
'
SAB_AFTER='            pcrec_sb_puts(&sb, "dead");
'
