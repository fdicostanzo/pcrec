# S5409 (lane ceiling2, 2026-12-24) -- K236, r350: THE SCANNED LOOP'S OWN SLOTS ARE NOT CHARGED.
#
# Entry, low-water and top slots, trailed at every entry.
# Witness: `ten (?:a|bc)*+` (tests/vm/ceiling_check.py).
SAB_ID="S5409-ceiling-scan-slots-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the reverse-deterministic loop's fixed trail writes are left out"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='.once = base, .tested = true });'
SAB_AFTER='.once = 0, .tested = true });   /* SABOTAGE S5409 */'
