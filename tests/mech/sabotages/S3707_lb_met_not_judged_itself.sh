# S3707 — [VLOOKBEHIND] stage 2's sabotage SV16 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (a(?<=b(?<=\1)))x refused @2 (the outer's), (?<=\1b+)(c(?<=\1))x refused @0
# Detector: gate 7 (its rows pin @7 and @11)
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3707-lb-met-not-judged-itself"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="reject"
SAB_DESC='a met lookbehind is not judged as itself: its body is walked as part of the walking lookbehind, so its faults are charged to the outer (lane vlbfix5: re-anchored after vlbfix2 deleted the walk'\''s zero flag -- the body is pushed as an item-less ALT, so it adds no width to the outer'\''s sum)'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a(?<=b(?<=\1)))x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=\1b+)(c(?<=\1))x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='(pattern offset 7)
(pattern offset 11)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV16): (a(?<=b(?<=\1)))x refused @2 (the outer'\''s), (?<=\1b+)(c(?<=\1))x refused @0. Detector: gate 7 (its rows pin @7 and @11). HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): (a(?<=b(?<=\1)))x refused @2, (?<=\1b+)(c(?<=\1))x refused unbounded @0. Canonical figure owed from run_sabotage_matrix.sh S3707.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            } else if (pcrec_lookaround_width_pending(it)) {
                lj_push_look(j, (Ast *)it);
            }'
SAB_AFTER='            } else if (pcrec_lookaround_width_pending(it)) {   /* SABOTAGE S3707 */
                lj_push_alt(j, it->l, blame);
            }'
