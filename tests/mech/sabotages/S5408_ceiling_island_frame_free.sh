# S5408 (lane ceiling2, 2026-12-24) -- K236, r350: A LITERAL ALTERNATION'S FRAME IS NOT CHARGED.
#
# The trie leaves one frame for the longer alternatives.
# Witness: `eight lookaheads of three islands` (tests/vm/ceiling_check.py).
SAB_ID="S5408-ceiling-island-frame-free"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="an alternation island's frame is left out of what the frames hold"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        c->frames = c->hf.empty = isl_frames;'
SAB_AFTER='        c->frames = isl_frames;   /* SABOTAGE S5408 */'
