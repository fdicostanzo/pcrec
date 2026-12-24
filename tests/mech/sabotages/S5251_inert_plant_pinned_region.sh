# S5251 — [r314 F5] an INERT plant in the region tests/rxtsource hashes.
#
# S5181 is an inert plant for `codegen`. This is the one for `rxtsource`: that arm
# pins a sha256 of run.sh's marked region, so until 2026-12-23 ANY edit there, this
# comment word included, turned it red, and S194, S196 and S198 read DETECTED on it
# whatever they did. The pin stands aside in a sabotage-matrix tree. NOW DETECTED
# here means a check of the file's own text is back in that arm.
SAB_ID="S5251-inert-plant-pinned-region"
SAB_FILE="tests/harness/run.sh"
SAB_SUITES="rxtsource"
SAB_EXPECT=UNDETECTED
SAB_DESC="one word of a comment inside run.sh's pinned arm region changes; nothing parsed or run changes"
SAB_COUNT=1
SAB_BEFORE='            # [DD-13b.W1.1] the three new block-scoped directives reset with'
SAB_AFTER='            # [DD-13b.W1.1] the three new block-scoped directives restart with'
SAB_DOC_FIGURE="Expected UNDETECTED for good: a detection is a fault in the arm, never a reason to flip this row."
