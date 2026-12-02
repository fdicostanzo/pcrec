# S3778 -- the owner's ruling 2026-12-02 "zero-count-accept: width" (lane
# vlbfix2). The followed column's edge walk follows a repeat of maximum 0
# again (only a definition-only node stops it): a self-call under {0} closes a
# cycle in the condensation, and the saturation shortcut writes UNBOUNDED for
# a group whose true width is finite (callgraph.c's dependency: every cycle
# the column sees passes through a count of at least 1).
# Witness: (a(?1){0})(?<=\1)x and (a(?1){0})(?<=(?1))x move from a compile
# (LB 1) to the unbounded refusal.
# Detector: tests/lookaround/d27/vlb2_match.rxt P10, vlb_accept.py's zc pin.
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the compile and its LB, or the refusal and its offset), each LABELLED, so a
# witness that stops reaching its site is a REACH failure, not a silent
# UNDETECTED.
SAB_ID="S3778-lb-column-follows-zero-count"
SAB_FILE="src/opt/callgraph.c"
SAB_SUITES="lookaround"
SAB_DESC='the followed column follows an edge under a repeat of maximum 0: (a(?1){0}) becomes a one-row cycle, is saturated to UNBOUNDED, and (a(?1){0})(?<=\1)x is refused though group 1 has width 1'
SAB_REACH='printf W1:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a(?1){0})(?<=\1)x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"; printf W2:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a(?1){0})(?<=(?1))x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='W1:define rx_VALID_LB 1
W2:define rx_VALID_LB 1'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbfix2 2026-12-02 (tools/review/plant.sh S3778): (a(?1){0})(?<=\1)x and (a(?1){0})(?<=(?1))x refused unbounded @10 (the saturated one-row cycle); the reference-free {0} cells compile. Canonical figure owed from run_sabotage_matrix.sh S3778.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (a->u.rep.rmax == 0) return;'
SAB_AFTER='            if (a->u.rep.defonly) return;   /* SABOTAGE S3778 */'
