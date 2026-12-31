#!/usr/bin/env bash
# S6058 (lane featmixfix, 2026-12-31) -- [FACT-PROOF] (r449 F1) a compiler that dies by signal is no refusal. Detector: a DIED line naming the pattern and the signal.
SAB_ID="S6058-compiler-dies-on-a-few-patterns"
SAB_FILE="cli/main.c"
SAB_SUITES="factproof"
SAB_DESC='a listing of a pattern that holds `foobar` ends by abort()'
SAB_DOC_FIGURE="Validated at landing (docs/dev/lanes/featmixfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6058."
SAB_REACH_POP='tests/factproof/fact_proof.py|^def run[(]exe|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            char *text = pcrec_emit_facts(pattern, &opt, NULL, &pin, encs,
'
SAB_AFTER='            if (strstr(pattern, "foobar")) abort();
            char *text = pcrec_emit_facts(pattern, &opt, NULL, &pin, encs,
'
