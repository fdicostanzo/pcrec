#!/usr/bin/env bash
# S4410 (K179, lanes k179fix/k179fix2, 2026-12-06) -- THE NFA-CAP ARRIVAL NO LONGER RECORDS THE
# CAP IT CROSSED. src/ir/dfa.c's `decline_arrival` skips `dfa_overflow_nfa_cap`, so the retry's
# prefilter derivation (src/core/compile.c `exact_unbuilt`) believes the exact NFA is buildable,
# builds it first, crosses the cap again and `sel1-drop` ships `VM_PREFILTER "none"`
# (r186 F1: the collapsed prefilter is lost, `-fno-prefilter-collapse` is a no-op).
# Detector (arm fallbacktable): run_fallback_table.sh's seq-nfaovf, att-nfaovf, nfapf-def.
# The REACH proves the witness takes the path on the unplanted tree: the default artifact ships
# the collapsed prefilter after the NFA-cap arrival.
SAB_ID='S4410-nfa-cap-arrival-not-recorded'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='fallbacktable'
SAB_DESC='the NFA cap arrival does not record the cap it crossed, so the retry rebuilds the exact NFA, crosses again and loses the collapsed prefilter'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k179fix2_report.md, Plants); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4410.'
SAB_REACH='"$PCREC" -p rx -o - --pattern "a{0,65535}b" 2>/dev/null | grep -c "RX_VM_PREFILTER_LANG_WHY \"dfa overflow retry, exact nfa over 131072\""'
SAB_REACH_EXPECT='1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (r->nfa_cap) cx->dfa_overflow_nfa_cap = a.limit;'
SAB_AFTER='    if (r->nfa_cap) (void)a.limit;   /* SABOTAGE S4410 */'
