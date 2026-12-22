#!/usr/bin/env bash
# S4770 ([K192], lane k192fix2; review r273 F2) -- NO GATE WHERE NO RUN IS TESTED.
# The split's admission keeps only the arm with a tested run, so where the
# landmark is a byte the further necessary bytes are rescanned at every
# landmark hit. Reached only under --memfn=no-fd-pres-pick (tests/litscan/
# gate_growth.py's no-run cell, arm memfnreach).
SAB_ID='S4770-gates-kept-only-beside-a-run'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='a pre-check with no tested run is never split, so its further bytes are rescanned at every landmark hit'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k192fix2_report.md, F2); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4770.'
SAB_REACH='"$PCREC" --features all --memfn=no-fd-pres-pick -p rx -o "$REACH_TMP/o.c" --pattern "a.{0,3}q" && grep -q "if (gate_97_position < scan_position)" "$REACH_TMP/o.c" && ! grep -q "rx_reqrun(" "$REACH_TMP/o.c" && echo REACH-NO-RUN-GATE'
SAB_REACH_EXPECT='REACH-NO-RUN-GATE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    bool beside = nrest > 0 || (nrun && gate >= 0);'
SAB_AFTER='    bool beside = nrun && (nrest > 0 || gate >= 0);   /* SABOTAGE S4770 */'
