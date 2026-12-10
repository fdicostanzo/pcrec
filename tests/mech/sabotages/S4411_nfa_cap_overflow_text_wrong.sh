#!/usr/bin/env bash
# S4411 (K179, lanes k179fix/k179fix2, 2026-12-06) -- THE NFA-CAP OVERFLOW RECORD NAMES THE WRONG CAP. The
# record's text (carried to `<PREFIX>_ENGINE_WHY`) reads "dfa overflowed: >N states", the DFA
# state cap's wording, instead of naming the NFA ceiling that was crossed. The artifact still ships
# on the VM, so only the stamp reader sees it.
# Detector (arm fallbacktable): run_fallback_table.sh's `fwhy seq-nfaovf`.
# The REACH (the NFA overflow text) holds on the unplanted tree.
SAB_ID='S4411-nfa-cap-overflow-text-wrong'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='fallbacktable'
SAB_DESC='the NFA cap overflow record reads the DFA state cap wording, so ENGINE_WHY does not name the NFA ceiling'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k179fix2_report.md, Plants); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4411.'
SAB_REACH='"$PCREC" -p rx -o - --pattern "a{0,65535}b" 2>/dev/null | grep -c "ENGINE_WHY \"dfa overflowed: >131072 NFA states"'
SAB_REACH_EXPECT='1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                    (DeclineArg){ limit, 0, "NFA states" });'
SAB_AFTER='                    (DeclineArg){ limit, 0, "states" });   /* SABOTAGE S4411 */'
