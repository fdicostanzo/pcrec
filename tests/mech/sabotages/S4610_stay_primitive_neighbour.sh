# S4610 ([FLIP-LOSSES] RM-5, design flipcand_design.md "Sabotage rows" [2a]
# `stay-primitive-neighbour`) -- THE PURE-STAY PRIMITIVE ANSWERS FOR THE
# WRONG STATE.
#
# `dfa_edge_stays` (src/gen/emit_dfa.c) is the one spelling of "is this edge a
# pure stay": `stay_set` (the stay tables and the STAY site's set),
# `pick_skip_states`' per-class count and `cand_from_escapes` (the start
# state's exit set, its complement) all read it. The plant makes it answer
# for the NEIGHBOUR state (`tr[cl] == st + 1`), so every reader is wrong
# together.
#
# WHAT THE PLANT SHOWS: direction (i) of the design's two (r242 READY-6):
# the real stay state is no longer chosen, so no table: test-codegen's
#     `.*=.*` presence fixture (`-fno-scan-edge`) reports NO skip table.
# Direction (ii), a wrong ANSWER (`.*=.*` on "x\na=b" answering no match
# against libpcre2's 2 5; tests/base/eol_scan_avoidance.rxt's no-`$` section,
# added with this row), is reached here only as a consequence of the wrong
# exit set. A stay_set-only wrongness (tables still emitted) is caught by the
# harness arm on that file (coordinator plant V1, r246: 15 cases red).
# HAND-MEASURED by lane flipref (scratch copy of the tree with the plant,
# build/pcrec --emit-main): default and -fno-scan-edge both emit no `_stay`
# table, and every `.*=.*` subject with a match answers nomatch.
SAB_ID="S4610-stay-primitive-neighbour"
SAB_FILE="src/core/internal.h"
SAB_SUITES="codegen harness"
SAB_HARNESS_TARGET="tests/base/eol_scan_avoidance.rxt"
SAB_DESC="the pure-stay primitive dfa_edge_stays answers for the neighbour state (tr[cl] == st + 1): pick_skip_states no longer chooses the stay states of '.*=.*' (no _stay table) and the start state's exit set is wrong, so '.*=.*' on \"x\\na=b\" answers no match against 2 5"
SAB_DOC_FIGURE="HAND-MEASURED by lane flipref 2026-12-18 (scratch tree + plant): '.*=.*' emits no rx_*_stay table (default and -fno-scan-edge); \"x\\na=b\", \"a=b\", \"xy\\nzz\\nk=v\\n\" answer nomatch against 2 5, 0 3, 6 9. MATRIX 2026-12-18 at 76a2771da (lane flipref): reach:ok(1/1),codegen:15fail/346pass,corpus:28fail/141pass DETECTED."
SAB_REACH='"$PCREC" -p rx -fno-scan-edge -o "$REACH_TMP/o.c" --pattern ".*=.*" && grep -qE "rx_(forward|reverse)_stay[0-9]+\[256\]" "$REACH_TMP/o.c" && echo REACH-STAY-TABLE-PRESENT; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT="REACH-STAY-TABLE-PRESENT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return d->tr[cls] == self;'
SAB_AFTER='    return d->tr[cls] == self + 1;   /* SABOTAGE S4610 */'

# RE-ANCHORED 2026-12-20 by lane spansu1 (R-54 U1, spans_design rev 4.1): the ride-along (register row 52): dfa_edge_stays became the inline pcrec_dstate_stays(const DState *, int self, int cls) in src/core/internal.h, which src/opt/scanedge.c's three stay tests now also read; the row has no `Dfa` there, so the neighbour is `self + 1` (no wrap: a last state's neighbour matches no edge). Intent re-verified: the primitive still answers for the neighbour state (the HAND-MEASURED figure above predates the move; the matrix figure is owed).
