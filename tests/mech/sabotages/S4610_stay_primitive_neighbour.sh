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
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen harness"
SAB_HARNESS_TARGET="tests/base/eol_scan_avoidance.rxt"
SAB_DESC="the pure-stay primitive dfa_edge_stays answers for the neighbour state (tr[cl] == st + 1): pick_skip_states no longer chooses the stay states of '.*=.*' (no _stay table) and the start state's exit set is wrong, so '.*=.*' on \"x\\na=b\" answers no match against 2 5"
SAB_DOC_FIGURE="HAND-MEASURED by lane flipref 2026-12-18 (scratch tree + plant): '.*=.*' emits no rx_*_stay table (default and -fno-scan-edge); \"x\\na=b\", \"a=b\", \"xy\\nzz\\nk=v\\n\" answer nomatch against 2 5, 0 3, 6 9. MATRIX 2026-12-18 at 76a2771da (lane flipref): reach:ok(1/1),codegen:15fail/346pass,corpus:28fail/141pass DETECTED."
SAB_REACH='"$PCREC" -p rx -fno-scan-edge -o "$REACH_TMP/o.c" --pattern ".*=.*" && grep -qE "rx_(forward|reverse)_stay[0-9]+\[256\]" "$REACH_TMP/o.c" && echo REACH-STAY-TABLE-PRESENT; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT="REACH-STAY-TABLE-PRESENT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        set[b] = (uint8_t)!pcrec_dstate_stays(&d->st[st], st, d->clsmap[b]);'
SAB_AFTER='        set[b] = (uint8_t)!pcrec_dstate_stays(&d->st[st], (st + 1) % d->n, d->clsmap[b]);   /* SABOTAGE S4610 */'
SAB_FILE2="src/gen/emit_dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='        stay[b] = (uint8_t)pcrec_dstate_stays(&d->st[idx], idx, d->clsmap[b]);'
SAB_AFTER2='        stay[b] = (uint8_t)pcrec_dstate_stays(&d->st[idx], (idx + 1) % d->n, d->clsmap[b]);   /* SABOTAGE S4610 */'

# RE-ANCHORED 2026-12-20 by lane spansu1 (R-54 U1, spans_design rev 4.1): the ride-along (register row 52): dfa_edge_stays
# became the inline pcrec_dstate_stays(const DState *, int self, int cls) in src/core/internal.h, which src/opt/scanedge.c's
# three stay tests now also read. A plant AT the primitive (`== self + 1`) widens the row past its population into
# scanedge.c and HANGS the compiler (`abc` > 30 s, in known.c cc_width under pcrec_cover; measured on the Mac at U1): the
# matrix ran that shape 40 min into its codegen arm before it was stopped. So the row keeps its ORIGINAL population, the
# emit_dfa.c readers, with its original neighbour `(st + 1) % d->n`: cand_from_escapes (the start state's exit set,
# direction (ii)) and stay_set (the stay tables, direction (i)). The third emit_dfa reader, pick_skip_states' per-class
# count, is the one a two-edit row cannot also hold; the primitive itself is S4739's plant (`!=`, no hang). Intent
# re-verified on a scratch build: `abc` 0.11 s, `.*=.*` compiles; the matrix figure is owed to the run named in the lane report.
