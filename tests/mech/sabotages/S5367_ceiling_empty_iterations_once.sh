# S5367 (lane ceiling, 2026-12-24) -- K236: THE EMPTY ITERATIONS OF A REPEAT ARE NOT MULTIPLIED.
#
# A nullable body under a count leaves one frame an iteration with no byte
# consumed; counted once, `(?:(a)?){40}x` promises more than 24 frames hold.
SAB_ID="S5367-ceiling-empty-iterations-once"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="a repeat's empty iterations are charged as one, whatever its count"
SAB_DOC_FIGURE="OWED"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='whole || null ? m * b->hf.empty + opt * step : 0,'
SAB_AFTER='whole || null ? b->hf.empty + step : 0,   /* SABOTAGE S5367 */'
