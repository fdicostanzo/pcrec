# tests/lookaround — notes (moved detail; not auto-injected)

## product_resolve.rxt: run_product_emit.sh's RESOLVE section

Moved verbatim from CLAUDE.md (lane u3ba, 2026-12-09, size limit): run_product_emit.sh's RESOLVE section (lane u2e2b4fix, r173) adds cells under ASan+UBSan that the answers cannot be: the dead-twin stop (S4170), the switch's floor move to 0 (text pin; the resolve floor was deleted by lane u2e2b5, S4171 retired), the twin table's INDEXED layout under `-fno-premul-table` (S4172).

## product_edge.rxt: the RESOLVE driver's plants

Moved verbatim from CLAUDE.md (lane u3ba, 2026-12-09, size limit): run_product_emit.sh's RESOLVE driver copies the subject into an exact-size heap block (S4230: the one-byte under-read; S4231 the edge table's indexed layout; S4232 the edge record's view state).


## product_edge.rxt block notes (moved from CLAUDE.md, lane u3bbfix 2026-12-10)

Two blocks (`[ab]+(?<=ab)$`, `[ab]+(?<!ab)$`) need nothing of (d), and the `\B` by-class block is the one that reaches the by-class RESOLVE-to-edge leg (r174 CHECKS-5).
