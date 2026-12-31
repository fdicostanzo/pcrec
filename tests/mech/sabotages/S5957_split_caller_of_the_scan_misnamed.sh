# S5957 ([ENG-TDFA] U4d-iv, lane capu4d5; docs/dev/reviews/2026-12-30-r423-u4d4-switch-code.md) -- under a plain entry shape the scan of a VM-free search is always called the byte search body's, so in utf8 a layout request is held for nothing.
# Detector: tests/partlayout/run_partlayout_tests.sh (the witness plain-ab-utf8).
SAB_ID="S5957-split-caller-of-the-scan-misnamed"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="partlayout"
SAB_DESC='under a plain entry shape the scan of a VM-free search is always called the byte search body'"'"'s, so in utf8 a layout request is held for nothing'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5957."
SAB_REACH='"$PCREC" --features all -p rx -e utf8 --vm-entry-shape=1 -o - --pattern "(a)b" | grep "^#define RX_VM_SEARCH \"dfa\"" >/dev/null && echo REACH-SPLIT'
SAB_REACH_EXPECT="REACH-SPLIT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='PCREC_ENTRY_BIT(sh.find ? PCREC_ENTRY_FIND : PCREC_ENTRY_SEARCH_RUN);'
SAB_AFTER='PCREC_ENTRY_BIT(PCREC_ENTRY_SEARCH_RUN);   /* SABOTAGE S5957 */'
