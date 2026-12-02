# S3695 — [VLOOKBEHIND] stage 2's sabotage SV3 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: ((?:a+){0}b)(?<=\1)x, ((?:a+){0}b)(?<=(?1))x and (?<=(?:a+){0}x)y
# move from the unbounded refusal to the walk's no-rule INTERNAL-ERROR default
# ("a lookbehind's walk stopped with no rule to report"), at the same offset.
# Detector: gate 7 (tests/reject's sentence pin on (?<=(?:a+){0}x)y, LB2U @0).
# Gate 3 cannot see it: every witness is refused on both sides.
# RE-CUT 2026-12-02 (lane vlbfix, review r146 SAB-1): the old witnesses
# (a(?1){0})(?<=\1)x and (a(?1){0})(?<=(?1))x never reached the plant (group 1
# calls itself, so its row saturates before the {0} is read); replaced by the
# cycle-free reference and call above, each measured to move (tools/review/
# plant.sh S3695). SAB_REACH asserts each witness's clean refusal, LABELLED.
SAB_ID="S3695-lb-hs-arithmetic"
SAB_FILE="src/opt/mrl.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the lexical bound hs reads a repeat maximum of 0 arithmetically (counted as 0, not 1), so an unbounded body hidden under {0} reads as bounded and the refusal of (?<=(?:a+){0}x)y (libpcre2 err 125) falls to the no-rule internal-error default'
SAB_REACH='printf W1:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''((?:a+){0}b)(?<=\1)x'\'' 2>&1 | head -1 || true; rm -f "$REACH_TMP/o.c"; printf W2:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''((?:a+){0}b)(?<=(?1))x'\'' 2>&1 | head -1 || true; rm -f "$REACH_TMP/o.c"; printf W3:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=(?:a+){0}x)y'\'' 2>&1 | head -1 || true; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='W1:pcrec: every alternative of a lookbehind must have a bounded length (this one is unbounded) (pattern offset 12)
W2:pcrec: every alternative of a lookbehind must have a bounded length (this one is unbounded) (pattern offset 12)
W3:pcrec: every alternative of a lookbehind must have a bounded length (this one is unbounded) (pattern offset 0)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV3): (a(?1){0})(?<=\1)x, (a(?1){0})(?<=(?1))x and (?<=(?:a+){0}x)y compile. Detector: gate 3 (accept set), gate 7. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witnesses do NOT compile: (a(?1){0})(?<=\1)x stays refused unbounded @10 (group 1 is a cycle, so its row saturates whatever hs reads), and (?<=(?:a+){0}x)y turns into an internal error @0 (the walk'\''s own item check under the {0} still stops it; the width table then finds nothing to report). Design §6.2.7'\''s "compile" does not hold; the red is gate 7'\''s sentence pin. Canonical figure owed from run_sabotage_matrix.sh S3695. RE-MEASURED by lane vlbfix 2026-12-02 (plant.sh S3695): W1 @12, W2 @12, W3 @0 each give the internal error on the plant.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (reps == 0 && m->lexical && !a->u.rep.defonly) reps = 1;'
SAB_AFTER='            /* SABOTAGE S3695: a maximum of 0 counted as 0 in hs */'
