# S3779 -- the owner's ruling 2026-12-02 "zero-count-accept: width" (lane
# vlbfix2). Order 1's predicate (lj_dupname) searches a plain {0} body again:
# a reference by a duplicated name inside the vanished section takes over the
# sentence of a lookbehind refused for another branch.
# Witness: (?J)(?<n>a)(?<n>b)?(?<=x(?:\k<n>){0}|c+)y moves from the unbounded
# sentence @19 to the duplicate-name sentence @19.
# Detector: tests/reject's sentence pin on that pattern.
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the compile and its LB, or the refusal and its offset), each LABELLED, so a
# witness that stops reaching its site is a REACH failure, not a silent
# UNDETECTED.
SAB_ID="S3779-lb-dupname-under-zero-count"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="reject"
SAB_DESC='the duplicate-name predicate enters a repeat of maximum 0: (?J)(?<n>a)(?<n>b)?(?<=x(?:\k<n>){0}|c+)y, refused for its c+ branch, is reported with the duplicate-name sentence instead of the unbounded one'
SAB_REACH='printf W1:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?J)(?<n>a)(?<n>b)?(?<=x(?:\k<n>){0}|c+)y'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='W1:pcrec: every alternative of a lookbehind must have a bounded length (this one is unbounded) (pattern offset 19)'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbfix2 2026-12-02 (tools/review/plant.sh S3779): (?J)(?<n>a)(?<n>b)?(?<=x(?:\k<n>){0}|c+)y refused with the duplicate-name sentence @19 instead of the unbounded one; every compiling {0} cell still compiles. Canonical figure owed from run_sabotage_matrix.sh S3779.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (a->u.rep.rmax == 0) continue;   /* width 0: off the path */'
SAB_AFTER='            if (a->u.rep.defonly) continue;   /* SABOTAGE S3779 */'
