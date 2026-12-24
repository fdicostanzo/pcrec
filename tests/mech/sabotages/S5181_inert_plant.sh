# S5181 — [K225] an INERT plant: the control for "any plant at all turns this arm red".
#
# It edits one word of a comment, so no arm may detect it. NOW DETECTED here
# means the codegen arm is red because a tree carries a plant, whatever the
# plant does. That was so from 2026-08-26 (961277e98, [SABANCHOR] in the codegen
# suite) to 2026-12-23: a plant removes the text its own row is anchored on, the
# anchor check went red on every plant tree, and every codegen row read DETECTED.
# The clean-tree control cannot see that: the clean tree has no plant. S5251 is the same control for the
# `rxtsource` arm, which hashes a region of another file.
SAB_ID="S5181-inert-plant"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_EXPECT=UNDETECTED
SAB_DESC="one word of emit_dfa.c's header comment changes; nothing compiled changes"
SAB_COUNT=1
SAB_BEFORE=' * tables + a generic loop — because gcc'
SAB_AFTER=' * tables + a general loop — because gcc'
SAB_DOC_FIGURE="Expected UNDETECTED for good: a detection is a fault in the arm, never a reason to flip this row."
