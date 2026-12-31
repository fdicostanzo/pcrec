# S4610 ([FLIP-LOSSES] RM-5, design flipcand_design.md "Sabotage rows" [2a]
# `stay-primitive-neighbour`) -- THE PURE-STAY PRIMITIVE ANSWERS FOR THE
# WRONG STATE.
#
# `pcrec_dfa_stays` (src/core/internal.h; until 2026-12-31 `dfa_edge_stays` in
# src/gen/emit_dfa.c) is the one spelling of "does this state stay on this
# byte": `stay_set` (the stay tables and the STAY site's set), `pick_skip_states`'
# per-class count, `cand_from_escapes` (the start state's exit set, its
# complement), the scan-edge pass (src/opt/scanedge.c) and the loops of the walk
# that finds moving groups (src/opt/mark_regs.c) all read it. The plant makes it answer
# for the NEIGHBOUR state (`tr[cl] == st + 1`) where the start state is asked, and
# "no" for every other state, so every reader is wrong together. It said the
# neighbour for every state while emit_dfa.c alone read it; the scan-edge pass
# then takes a plain step for an endless loop, and the compiler runs out of
# memory on `abc` (2 GB in 1.5 s; two cloud runners died of it, 2026-12-31).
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
SAB_DESC="the pure-stay primitive pcrec_dfa_stays answers for the neighbour state at the start (tr[cl] == st + 1) and never elsewhere: pick_skip_states no longer chooses the stay states of '.*=.*' (no _stay table) and the start state's exit set is wrong, so '.*=.*' on \"x\\na=b\" answers no match against 2 5"
SAB_DOC_FIGURE="HAND-MEASURED by lane flipref 2026-12-18 (scratch tree + plant): '.*=.*' emits no rx_*_stay table (default and -fno-scan-edge); \"x\\na=b\", \"a=b\", \"xy\\nzz\\nk=v\\n\" answer nomatch against 2 5, 0 3, 6 9. MATRIX 2026-12-18 at 76a2771da (lane flipref): reach:ok(1/1),codegen:15fail/346pass,corpus:28fail/141pass DETECTED."
SAB_REACH='"$PCREC" -p rx -fno-scan-edge -o "$REACH_TMP/o.c" --pattern ".*=.*" && grep -qE "rx_(forward|reverse)_stay[0-9]+\[256\]" "$REACH_TMP/o.c" && echo REACH-STAY-TABLE-PRESENT; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT="REACH-STAY-TABLE-PRESENT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return d->st[s].tr[cell] == s;'
SAB_AFTER='    return d->st[s].tr[cell] == (s == d->s0 ? (s + 1) % d->n : -2);   /* SABOTAGE S4610 */'
