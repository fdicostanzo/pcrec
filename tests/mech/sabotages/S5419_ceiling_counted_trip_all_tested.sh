# S5419 (lane ceiling3, 2026-12-24) -- K236, r358: THE COUNTER RUNG CLAIMS A LENGTH TEST BEFORE EVERY ITERATION.
#
# A mandatory trip tests once; a linked call in the body eats what the test saw and
# the next iteration pushes with no byte left. Witness: `(?:<20>a(?1)){8}+z..` (tests/vm/ceiling_check.py).
SAB_ID="S5419-ceiling-counted-trip-all-tested"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the iteration under way of a counted trip is paid by a byte nobody tested for"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='.tested = vm_counter_tests_each(v, a->u.rep.rmin) };'
SAB_AFTER='.tested = vm_counter_tests_each(v, 0) };   /* SABOTAGE S5419 */'
