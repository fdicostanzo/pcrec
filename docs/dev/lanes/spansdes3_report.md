# spansdes3 — spans design rev 2 (from r260), lane report

Lane spansdes3 (opus), 2026-12-20. Branch lane/spansdes3, cut from lane/memfn-spans at 2d38d92f7. Subject:
docs/design/memfn/spans_design.md, revised from rev 1 to rev 2. Evidence: docs/dev/lanes/spansdes3_evidence/.

## Summary

Rev 2 fixes every r260 finding as ruled, in the order the brief set. The answer-level fixes come first: F28 (the bound
DECLINES at the finder row), F29 (PAIR narrowed, forward-only nofacts), F30 (routed-only arms in their own slot) and
F31 (U6b plants re-aimed). Then F32-F45, F48-F53, F56-F58 and F60, then the DOC findings F46, F54, F55 and F59.

A throwaway U3 PROTOTYPE was built from rev 2's text in a git-archive copy under scratch, on the Mac with gcc-16. Its
diff is committed at proto/u3_proto.diff. It proves four things:
- (F32) the VMSPAN site is decided by finder row D1 and rendered as memchr. The corpus has 116 movers, and all 116 are
  answer-identical to BASE.
- (F30) a site generic declines is REFUSED, as at BASE, and never walks into the new arm.
- (F47) `--memfn=no-fd-scope-vmspan` is byte-identical to BASE over the whole corpus, every stream.
- (F29) a reverse ADVANCE site with a two-byte stop and a stated kind is never decided PAIR. BASE does decide PAIR on
  that site.

Each plant fails its witness. The form texts were run against the D27 oracle: run_selftest.sh passes, rev 2's texts
have 0 failures, and all four negative controls FAIL.

Design-only: nothing under memfn/src, src, cli or lib was edited in the worktree.

## Premise test

Both premises reproduce, so r260's findings stand. Run on BASE, a git-archive copy of 2d38d92f7 built with
`make -j8 CC=gcc-16 build/pcrec`.

- F32 (premise/f32_premise.out). D1's contract always uses `site_kind`. `pcrec_memfn_advance_site` never states it,
  and an unstated used field declines (R1).
  - Run: the prototype with D1 put back on rev 1's `use_kind` (plant `PROTO_PLANT_D1_USE_KIND`).
  - Result: `[^\n]*x --engine=vm` renders the walk, with 0 memchr in the span loop.
  - With rev 2's `uses`, the same pattern renders memchr.
  - VERDICT: F32 REPRODUCES.
- F47 (premise/f47_premise.out).
  - Run: `build/pcrec -p rx -o a/t.c --pattern 'x[^\n]*y'`, once plain and once with `--memfn=no-fd-d1`.
  - Result: the outputs DIFFER in 29 diff lines. The start search changes from memchr to a `rx_can_begin_match` walk,
    and the stamp changes to `RX_MEMFN_LIBC "none"`.
  - So `fd-d1` is not today's bytes on an ADVANCE-free compile, and cannot be U3's arm A.

## Finding map F28-F60

| finding | fix in rev 2 (section) | proved by |
|---|---|---|
| F28 | The bound's absent class sits in the FINDER ROW's `uses`: D1 `use_kind_form` USES `s` and `n` on ADVANCE, and reverse rows use `floor`, with fields.def's floor doc amended at U6c. So an unstated bound WALKS instead of refusing. The `end_back` OBLIG meaning step is SCOPED to sites stating `n`. The no-op serves bullet is dropped. The stride-general invariant is `c + (W-1) + end_back < n` ("The bound"). | unit.out "F28 n UNSTATED": walk |
| F29 | New fact `SF_WINDOW_STOP` on PAIR (argued as not bit 15). Nofact `SF_REVERSE` on every forward-only row. Arm identity is carried to `find_pair_arm` (routed-only), and the window reply comparison is in U4's gate ("The FORM question"). | unit.out: BASE gives PAIR, proto gives NO_ROW, plant pairnorev gives PAIR |
| F30 | The arm table gains a `slot` column; the new arms are slot 1, routed only, and the walk asks slot 0. Rejected alternatives are named. | unit.out "F30": REFUSED (peek) on proto and BASE; plant armwalked renders memchr |
| F31 | U6b plants: (a) has ASAN with exact-size subjects as its only net; (c) is routed to `(?<=[0-9]{2}|[a-z]x)!`; (d) is "+1 forward, -1 reverse"; the floor plant moves to U6c (U6). | from r260 PLANTS (not re-run) |
| F32 | D1 reads `site_kind` on non-ADVANCE sites only, and the bound on ADVANCE. The walker is ADVANCE's consumer kind. A stated kind on ADVANCE is REFUSED at U1. No new kind value. | f32_witness.out |
| F33 | V1's `wf_support[]` row, its stream_support.tsv pin, and its basis source. | text |
| F34 | V1 is named a NEW one-shot text in V1's slot. ONE word-test writer is generalised from vrun.c `mfind_mask`, byte-identity gated under `--memfn-lever=mfind`. The verify-side sibling gets its own line. | forms_vs_oracle.out (the texts) |
| F35 | KS2 becomes a TABLE (`fd_scope_rows[]`) answering a SLOT SET; the table names which asker reads which bit. | prototype `fd_scope_rows[]` |
| F36 | Sibling hooks stated: the arm USES cursor, more, peek, step, s and n. `lo` is unread. G2 `fill_hooks` and mutation 6 are restated under the meaning. | unit.out "F36": REFUSED naming peek; plant nouses renders |
| F37 | The `adv-bound` lever with an ENTRY and EXIT test, `<stdlib.h>`, and its pcrec harness bit and wiring booked in U3's hunk. Each plant sits at the unit whose form reads it; "a forward n on a reverse site" is dropped. | text |
| F38 | D1w, PAIR and R7w decline ADVANCE by R1 on `site_kind` (existing mechanism). No dead `op == FIND` key. U3's plants are bound by named nets; the walker-term plant is labelled G2 only. | plants d1usekind, scopeoff, exitisstay (f32_witness.out) |
| F39 | Row counts 12 → 14 → 15 → 17. `pres_row`/`pres_led` readers by grep. `kit_pos_exit` callers include every ADVANCE renderer. The sign reader is `kit_pos_cube` (general). Totality is stated per slot. | P5 |
| F40 | `FD_SERVES_STAY` contract stated for the STAY rows. | text |
| F41 | Refusal homes: `site_check` after vocabulary/handoff/empty, plus `wf_old_fields`. Three counter facts. The VMSPAN stride tautology is dropped. | text |
| F42 | reach_equal `--born` option and its rows_check reader. | text |
| F43 | `PCREC_STAY_SKIP_CAP` becomes a `limits.def` row (exact row given) with a limits.md §3 hunk. | text |
| F44 | Every ADVANCE writer listed by grep (arm_fixtures, d27_frame case 14 MECHANICAL, g2_gen's five groups). | text |
| F45 | Ride-along: four sites. :604 is left with its reason; inline `pcrec_dstate_stays` takes a DState (signature change). | text |
| F46 (DOC) | Memory per ask 214-234 B measured, not ~30; one `mf_rows` per machine. | text |
| F47 (RULED) | Per-scope keys on the KS2 scope rows: `fd-scope-vmspan`, `-stay`, `-prime`. `fd-d1` keeps its meaning. G1 arm A is the per-scope key. | f47/sweep_deny.out: 0 movers |
| F48 | U4's cells per engine and site; "NO CELL REACHED" is its own outcome; U3 reach measured per cell. | f32/cells_u3.out |
| F49 | The job is a REWRITE, given as an additions table; card ver and formhash ADVANCE shape (register row 49 MET). | text |
| F50 | Reducer input checks (run count vs metric, empty runs, missing round-2 arm, answer log, no cell reached). | text |
| F51 | U2 and U4 plants re-bound with nets; rev 1's value-equal plant is dropped. | text |
| F52 (RULED) | Q-6: U3 and U5 cannot land without their pcrec hunks; main takes the exception to the owner. The statement-not-optimization argument is given; the PF comment hunk is named separately. | text |
| F53 | Each unit classes its own row at landing ([KIT-DENY-CLASS] fired at LC-1b); readers listed. | text |
| F54 (DOC) | [FLAG-DEMOTE] LANDED 2026-12-16; row 47 not carried; channel [ARV-10-ONE-DENY]. | text |
| F55 (DOC) | Quotations attributed correctly: the owner's words vs D212's lean (rulings R1); finder row D1 vs decisions D1. | text |
| F56 | The C12 row is tests/memfn/c12_ceilings.tsv; search_vocab.tsv is untouched. | text |
| F57 | UNLOCKS listed with their triggers; EDGE and VMSTRIDE are "not in this design" with a reason and a trigger; Departures entry. | text |
| F58 | Register rows 37, 33, 44, 49, 50, 51, 31/32, SP-1..3 dispositions; `fd_admit` as the one name; "second selection table" MET. | text |
| F59 (DOC) | Evidence text corrected: the spike per box, the crossover sources, forms.c coverage, the lossread share caveat. | text |
| F60 (RULED) | ADVANCE past the bound returns the cursor UNCHANGED; FIND keeps §14 (MISS returns n). | oracle stream; formsdrv plant 3 FAILs |

## U3 prototype

The tree was a git archive of 2d38d92f7 under $PCREC_TMPDIR/scratch/spansdes3/proto, edited from rev 2's text. The
diff is proto/u3_proto.diff: memfn.h, memfn_sites.{c,h}, emit_vm.c, finder.c, kit.h, kit_pos.c, window_ren.c,
compose.c, options.def and the new advfind.c. It built with `make CC=gcc-16` (rc 0). Mac numbers are directional;
these are identity and answer checks, not timings.

- F32, end to end (f32/f32_witness.out): VERDICT PASS.
  - `[^\n]*x --engine=vm` renders `memchr((subject) + (rx_span_cursor), 10, ...)` inside `if (cursor < lim_)`.
  - Answers match BASE (drv.c: every subject over {a,x,\n,y,0x80} up to length 8, every start; 4,272,461 calls).
    - Patterns at `--engine=vm`: 5.
    - Patterns at `--features all` (`subject_length` bound): 3.
    - Patterns at the default engine: 3.
  - Corpus sweep (emit_sweep, byte base, c-default/c-vm): 20 movers at the default engine and 96 at the VM engine.
    All 116 are answer-identical (movers_answers.out, length 6).
  - Spike cells (cells_u3.out): lar 1 site and pwd 5, both at the default engine; eq 2, at `--engine=vm` only. The
    others are not reached.
  - Plants d1usekind, scopeoff and exitisstay each return the walk.
- F30, F36, F28, F29 (f30_f29/unit.out): VERDICT PASS. Each row lists the proto result, then BASE, then the plant
  that breaks it.

| case | proto | BASE | plant |
|---|---|---|---|
| F30 (out of scope, no peek) | REFUSED | REFUSED | armwalked: RENDERED memchr |
| F36 (in scope, no peek) | REFUSED naming peek | REFUSED | nouses: RENDERED |
| F28 (n unstated) | walk | walk | — |
| F29 (reverse ADVANCE + kind) | NO_ROW | PAIR | pairnorev: PAIR |
| F29 control (FIND) | PAIR | PAIR | — |

- F47 (f47/sweep_deny.out): VERDICT PASS.
  - Run: `emit_sweep --ref-bin BASE --bin proto+--memfn=no-fd-scope-vmspan`, byte base, all streams.
  - Result: 0 movers and 0 asymmetric over 8,091 argv rows, and over 489 composition files.
  - The one dumps mover is the key's own `--list-axes` row. emit_sweep returns rc=1 for that row only.
  - The utf8 base was NOT run.
- Forms (forms/forms_vs_oracle.out): VERDICT PASS.
  - run_selftest.sh: SELFTEST OK.
  - formsdrv.c on the default-tier stream (3,748,687 cases): 1,568,641 form calls, 0 failures, 0 out-of-window reads.
  - Plants 1-4 FAIL: 35,850, 19,410, 142,038 and 194,392 failures.

## What changed in the design

- The bound is stated in `PcrecFind`'s spelling. It is used by the FINDER rows, not the arms, so an unstated bound
  walks. Its meaning is scoped to sites stating `n`. An ADVANCE skip past the bound returns the cursor unchanged.
- KS2 is a scope TABLE answering a slot set, with a per-scope OFF key on each widening row.
- D1 widened by `use_kind_form`. No new consumer kind; the walker is ADVANCE's kind, and a stated `site_kind` on
  ADVANCE is refused.
- PAIR narrowed by `SF_WINDOW_STOP`. Forward-only rows carry nofact `SF_REVERSE`.
- New arms are routed-only, in slot 1 of the arm table.
- V1 is a NEW one-shot text with ONE generalised word-test writer and its support row. `kit_pos_cube` replaces the
  sign special case.
- U1 fixes: `FD_SERVES_STAY`, the refusal homes, `--born`, the CAP as a limits.def row, the writer list, the
  ride-along at four sites.
- U3 now has its pcrec hunk, the prototype's results, and plants with nets.
- U4's cells per engine, plus "NO CELL REACHED".
- The job is a rewrite with reducer input checks.
- Register dispositions per row; UNLOCKS; EDGE/VMSTRIDE "not in this design"; Departures amended.
- Q-6 restated per R2. Q-8 is new: where the per-scope keys live, and their names.

## Questions for main and the owner

- Q-1 (owner): which rate a regime row may read. Leaning (B), `--analysis` only. Unchanged except the corrected
  crossover sources.
- Q-6 (main → owner, ruled F52): the U3/U5 pcrec hunks under D212 add. 1. They cannot land without the exception.
  The argument: they are statements, not structural optimizations.
- Q-8 (kit manager): whether the per-scope keys go on the KS2 scope rows (`fd-scope-vmspan`/`-stay`/`-prime`, my
  leaning) or are per-(row, scope) keys such as the ruling's example `fd-d1-adv`.
- Q-2 and Q-4 HELD (R2). Q-3 after U6a. Q-5 FYI on seam steps. Q-7: main's IDENT_MEMFN row.

## Charter-vs-committed checklist

- [x] Rev 2 written, every r260 finding F28-F60 addressed in the brief's order (finding map above). The header's
  revision line is updated.
- [x] U1 text and forms kept unless a finding moved them (F40-F46 text fixes only).
- [x] PROTOTYPE of U3 from rev 2's text, in a git-archive copy under scratch. Its DIFF is committed
  (proto/u3_proto.diff).
- [x] One VMSPAN witness end to end (F32): f32/f32_witness.out, VERDICT PASS.
- [x] The walk does not reach the new arms when generic declines (F30): f30_f29/unit.out.
- [x] The per-scope deny is byte-identical to BASE over the corpus with emit_sweep (F47): f47/sweep_deny.out, byte
  base. The utf8 base was not run.
- [x] A reverse site is never routed to PAIR (F29): f30_f29/unit.out.
- [x] D27 oracle re-run against the changed form text: forms/forms_vs_oracle.out.
- [x] Each output has a last-line VERDICT. Premise tests are reproduced (premise/).
- [x] No edit under memfn/src, src, cli or lib in the worktree.
- [x] docs/dev/lanes/CLAUDE.md report line added; docs/design/memfn/CLAUDE.md line updated.
- [x] Rulings file re-read before each commit. Entry R1 (the F55 attribution) is applied.
- [ ] NOT DONE: the `SF_WINDOW_STOP` fact is not in the prototype (only the nofact half of F29 is prototyped). The utf8
  base of the deny sweep was not run.

## STATE AT HANDOFF

STATE: done. Design rev 2 and evidence are committed on lane/spansdes3. The last rulings-file entry applied is R1 (kit
manager, 2026-12-20, the F55 attribution correction).

The scratch tree $PCREC_TMPDIR/scratch/spansdes3 (base, proto, ev) is kept for re-runs and is not committed. No
processes are running, and the Mac suite lock is released.

owed: none
