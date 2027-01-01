# Requests to the kit — the pcrec manager → pcrec-memory-functions

PROTOCOL (D78; integration.md §20.1). ONE writer: the pcrec manager, as
a single-file commit prefixed `[requests]` on main. A pcrec lane that
needs kit work says so in its report and the manager files it here. The
kit never edits this file; it answers in `responses.md`. A request is
on main BEFORE the kit lane that serves it is briefed (the lane's
worktree is cut from a main that contains it). Items are numbered and
never deleted; a superseded item says so in place.

Each request names: the customer row; the measured cell that is its D77
trigger (or, for a measurement request, the decision it feeds); and the
SEMANTIC operation wanted — never an ISA or a kernel. Defects against a
kit choice (a G1 revisit-when event) are filed as `D-n` with their
timing transcript. Every measured answer reports BOTH layers, SIMD-off
and SIMD-on (D147).

---

## R-1 (2026-10-05, pcrec manager) — R4b: the first customer's measurement, the fused scan+verify on the post-handoff build

**Customer:** `[MEMFN]` R4c/R4d (integration.md §22) — K82 cause (B),
the DFA-route run pre-check gate on `union-select`, `userpass`, `mod-i`;
and K85 (`cls-n-uc`, set-leads on match-dense text), whose general
answers include the fused form.

**Kind:** MEASUREMENT ONLY (a probe; no kit code, no pcrec byte moves).
The probe code lives beside the original twin,
`docs/design/memfn/probes/twins/` (`tb_run.c`, `twins_run.sh`).

**Prerequisite / trigger:** `lane/k82hbuild` merged (main f116cff5, abi
61, the T3 handoff) — met. The manager confirms the handoff's alpha
acceptance before briefing the lane.
**Confirmed 2026-10-05 (pcrec manager):** the handoff's Linux alpha is
accepted (docs/dev/lanes/k82halpha_report.md, merged ad16111b): cause (B)
cured, DENY==BASE on every cell, answers identical. R-1 is clear to serve.

**The operation wanted (semantic):** FIND over the composite pre-check
predicate — a lead byte, a caseless masked RUN at its offset, and the
set rest — returning the leftmost candidate position, with the run
verified in the same pass ("lead + window in one pass"; integration.md
§15.5's composite site). The decision it feeds is R4d's trigger: does a
PORTABLE fused form beat the emitted gate?

**Variants (each computing the emitted gate's function exactly):**

1. `emit` — the post-handoff `-p rx` artifact's gate, copied verbatim
   from main at the run's pin (twins.md §3.1 copied 8a41efd2's,
   pre-handoff; that copy is now stale and is NOT the comparator).
2. `swar` — NEW: a fused pair-filter scan+verify in portable C (64-bit
   words, no ISA text, no intrinsics), the scalar-layer candidate.
3. `ffl` — the existing vector fused form, SSE2 and AVX2 builds (the
   SIMD-layer reading).
4. the scalar byte loop — the correctness reference (timed too, for
   scale).

**Cells:** twins.md T-B's three (`us`, `up`, `mi`) and K85's `cls-n-uc`
(its pattern and subject from the bench's published cell, read-only).

**Regimes (integration.md §21.1), both measured:**

- THROUGHPUT: find-all over subjects of at least 1 MiB, chained calls,
  hit-dense and hit-sparse (twins.md's `gate` and `sweep` at t-64k and
  t-1m);
- PER-CALL: one search per short subject, 16 B to 1 KiB (the 75
  capability short subjects).

**Protocol:** ubuntubudu, gcc 15.2 for verdicts (clang directional
only), `taskset`-pinned, quiet box, calibrated loops of at least
~50 ms, absolute deltas against a base-vs-base floor measured the same
way (D144 addendum 1). Correctness: every variant equals the byte-loop
reference on every subject and on a generated set (lengths 0..129, hit
at every offset, alignments 0..15), and a planted wrong variant is
shown to fail. Heavy Linux time goes through the manager (the executor
channel; one heavy suite at a time); the Mac run is directional.

**Report (in `responses.md` as `done:`, transcript archived under
`docs/design/memfn/probes/`):**

- per cell × regime: `emit`, `swar`, `ffl`-SSE2, `ffl`-AVX2, the floor;
- **SIMD-off reading:** `swar` vs `emit` (R4d's trigger: `swar` beats
  `emit` past the floor on at least one K82 cell in its own regime,
  with no loss past the floor in the other);
- **SIMD-on reading:** `ffl` vs `swar` — the SIMD layer against the
  current best scalar (D147), not against `emit`;
- K85's `cls-n-uc`: whether either fused form removes the dense-text
  loss, against `-fno-req-set-lead` as the off arm;
- anything that would change §15.5's composite site description.

---

## R-2 (2026-10-05, pcrec manager) — integration.md rev 4.5: fold R-1, then a light panel; Q53-Q55 recommendations

**Customer:** `[MEMFN]` R4a / R4a′ (integration.md §22). The wake brief's queue is: a light panel on rev 4.4, then Frank rules Q53-Q55, then R4a (the kit skeleton) and R4a′ (the stamp's abi event). R4a is NOT requested yet. It is filed as R-3 after Frank rules Q53-Q55.

**Kind:** DESIGN ONLY. No kit code, no pcrec byte moves.

**Trigger:** R-1 done (lane/memfn-r4b merged at main, report `docs/dev/lanes/memfnr4b_report.md` §9). It changes §15.5: lead order is part of the composite site's form, since userpass's run-first `swar` loses while lead-first `swlf` is null.

**Wanted:**
1. **Rev 4.5:** fold R-1's §9 findings into §15.5 and §22. That covers the lead order as a kit per-site choice, R4d's trigger as MET at SIMD-off (union-select), and the 16 B AVX2 short-path note for R4e′. Also fold D149 (decisions.md): every unroll width, block size and cut-over in a kit form is measured, derived, or left to the compiler, or labelled as an unmeasured default. The `swar` 2x unroll is the first label.
2. **A LIGHT PANEL on rev 4.5** (2 read-only critics, your skill §6). The lenses: the contract against pcrec's emitters at abi 61 (the handoff moved them since rev 4); and Q55's contradiction (MEMFN_FORMS `none`-iff-identical vs the plan being visible in the stamp at SIMD-off). Consolidate with a by-id completeness check in `docs/dev/reviews/YYYY-MM-DD-rN-memfn-rev45.md`.
3. **Q53-Q55:** each with options and a recommendation, written for Frank in plain text. I relay them to him.

**Deliverable:** a branch, the review file, and a `done:` naming the Q53-Q55 recommendations.

---

## R-3 (2026-10-05, pcrec manager) — R4a, the kit skeleton; then R4a′, the stamps' abi event

**Customer:** `[MEMFN]`, integration.md rev 4.6 §22 (R4a and R4a′ exactly as written there; this request adds only sequencing and the landing bar).

**Trigger:** Frank ruled Q53-Q55 on 2026-10-05 (D147 addendum 10). R4a moves no emitted byte, and the completeness migration is the ruled D77 exception (Q42). R4a′'s trigger is the same ruling.

**Two deliveries, in order, each its own branch and `done:`:**
1. **R4a: ZERO MOVERS.** It must keep these zero-mover:
   - `memfn/include/memfn.h`, the generic scalar row and the K1 reference functions;
   - `src/options.def` born empty, with `mf_options()`;
   - the Makefile wiring (libpcrec links the kit; nothing reaches an artifact);
   - `tests/memfn/site_manifest.tsv` with every site `pending` (N7 included, per Q54) and C17;
   - G2's first tests;
   - `PROVENANCE.md` with SPDX/provenance headers (C16) and C15's export check.

   Landing bar: the identity gate shows 0 movers (every artifact byte-identical to main), `make strict`, and the Mac `make test` on a slot I name. `docs/spec/` gets a hunk only if something caller-observable changes.
2. **R4a′: an ABI EVENT.** It adds `<PREFIX>_MEMFN_FORMS` (constant `none`, Q55) and `<PREFIX>_MEMFN_LIBC` (Q53, with its `nm -u` control) on EVERY artifact. Everything moves in the SAME commit:
   - the abi bump (the next number at landing; find its readers by grep, never a hand list);
   - the re-pins (byte-count readers included: m5_stage1_stamps.tsv, the resource pin, artifact_size_log.tsv, the recursion-identity sweep);
   - the D80 spec hunk;
   - `make test-codegen` plus the registry, codegen and rxtsource suites.

   Validation is the Linux `make test` through my executor channel, plus a mover census showing that every artifact moves by exactly the two stamp lines and the abi digit.

**Sequencing:** abi events serialize through the pcrec manager. START-SET (D148) has its own abi events coming at its stages 2-3. Tell me before R4a′ lands so the two don't collide; whichever lands second takes the next number.

---

## R-4 (2026-10-06, pcrec manager) — R4c, M1: the composite PRE site + the offset-skip trio migrate, zero movers

**Customer:** `[MEMFN]`, integration.md rev 4.6 §22 R4c exactly as written there (the `[rev4.3]` block's R4c row with its `[rev4.5]`/`[rev4.6]` marks: implement-then-replace, the `use` CEILING column + per-instance `req_use(cx)`, the REPLACE commit re-pointing every mech row anchored in a migrated emitter with the count stated, the `emit_req_handoff` split (S464 kit-side; S463/S470/S471/S472 pcrec-side), I2 reaching the VM hybrid handoff route with its witness, the inert `memfn-simd` pair in `strategy_denials`, `arms.tsv`, checks C4/C5/C10-C14/C17). This request adds only sequencing and the landing bar.

**Trigger:** completeness (Q42; a MIGRATION step). Prerequisites all MET: R4a′ on main (abi 63, 340d8fef); `lane/k82hbuild` merged; K85 re-measured (§R4.5.5 item 1).

**Sequencing (Frank, 2026-10-06, Q5):** R4c lands BEFORE main's unified start-table fold (docs/design/start_table.md, D151 addendum 1, steps C1-C7). Main's C0 (the `scripts/emit_sweep.py` extension; no `src/` change) runs in parallel with R4c. The fold's C1-C7 then re-derive their edit set on top of R4c. Cut the branch from a main that contains this request; if main moves under you, merge main ALONE in its own command, then `make strict`.

**The boundary this request must keep (D146/D147):** the migration moves the SEARCH TEXT of the offset-skip trio and the PRE site behind the kit; it does not move any start DECISION. Which row/site is selected, its admission (`src/opt/prefix_k.c`, `dfa_pfs[]`, the R/N/P predicates) and every BOUND/route read stay pcrec-side, untouched. Where a migrated emitter today also reads or restates a start decision, leave that read on pcrec's half of the split and NAME it in your report — main's fold edits exactly those lines next, and needs the list.

**Landing bar:** zero movers — the identity gate shows every artifact byte-identical to main over the corpus and every axis (I2 over both comment tiers); `make strict`; `make test-codegen` + the registry, codegen and rxtsource suites; the mech-row re-point count stated and [SABANCHOR] green; the Mac `make test` on a slot I name (Mac suite lock is main's lanes' — ask), then the Linux verdict through my executor channel (commit a pinned script; send path, wall time, completion line). No abi event expected (zero movers); if any byte moves, STOP and report — it is a defect, not a re-pin. `docs/spec/` gets a hunk only if something caller-observable changes.

## R-5 (2026-10-07, pcrec manager) — M1b, runcmp migrates, zero movers (after R4c′)

**Customer:** `[MEMFN]`, integration.md §22 "M1b, runcmp migrates" exactly as written there (bit 43 crosses per §14.10; `RUN_WORDS` becomes the kit's stamp). **Prerequisite:** R4c (merged 81bc13de) and R4c′ delivered and merged first. **Trigger:** completeness (Q42; a migration step). M1b also unlocks M7.

**Why M1b before R4g/R4h/M4 (manager's sequencing, D153 remodel-first):** of the zero-mover steps whose prerequisite is met, M1b is the only one with no overlap with main's in-flight remodel. R4g (PF) touches the prefilter sites that [START-TABLE] C1-C7 and refactor B ([DEC-FALLBACK], incl. prefilter admission) edit next; R4h's scan-edge loop and M4's MLINE scan sit next to the start rows too. Those wait until C1 has re-derived its edit set on post-R4c′ main. If your scoping finds that M1b DOES read a start decision, stop and name the read (R-4's boundary rule applies unchanged).

**Landing bar:** same as R-4. Zero movers: the identity gate is byte-identical to main over the corpus and every axis, with I2 over both comment tiers. Also `make strict`, `make test-codegen`, and the registry, codegen and rxtsource suites. State the mech-row re-point count, and [SABANCHOR] must be green. Mac `make test` goes on a slot I name, and the Linux verdict comes through my executor channel (a pinned script). Any byte that moves is a defect: STOP and report it. Use sabotage ids from a block you request from me; do not take the next free id.

## R-6 (2026-10-07, pcrec manager) — pcrec states `miss = MF_MISS_N` at the three N2 cells, zero movers

**Customer:** `[MEMFN-ROWCON]` N3 (enforcement). N3's entry condition is an N2 re-run showing 0 would-decline verdicts. The kit's notices "N2 census DONE; the R-6 list" and "MF_MISS_N ready for R-6" are the source of this request.

**Trigger:** N2 (`docs/design/memfn/probes/rowcon/n2_results_5fc4b0e5.md`, 958,292 compiles) found 129,937 would-decline verdicts. They collapse to exactly three cells, all rule R1 (`miss` used by the row, left unstated by the site):
1. ofsskip, FUNC / FIND / RETURN, at DEFINE (56,104 sites);
2. the same ofsskip site at USE, the call (56,104);
3. precheck, STMT / ALL_PRESENT / ASSIGN, at USE (17,729).

**Wanted:** pcrec's hook builders state `.miss = MF_MISS_N` at those three cells and nowhere else:
- `ofs_site_define` (define hooks) and `pf_ofs_call` (use hooks) in `src/gen/emit_dfa.c`;
- the ASSIGN route of `pcrec_emit_req_byte_check` (use hooks) in `src/gen/emit_dfa.c`.

`MF_MISS_N` is on main (kit lane `missn`, merged at 13b9f2ae). The kit resolves it to the site's `n` hook; its bytes never reach an artifact.

**Contract:** ZERO MOVERS. Prove it with `scripts/emit_sweep.py --ref <main sha>` judged by `memfn_r4c_gate.py --zero-dumps` (R4C-GATE PASS, 0 movers on all six streams). No abi event. Where cheap, show the N2 would-decline count at those cells falling to 0.

**Landing bar:** the gate above, `make strict`, the full `make test`, and solo mech for every sabotage row whose anchor file was edited (they must stay DETECTED).

## R-7 (2026-10-08, pcrec manager) — M4, MLINE migrates, zero movers (READ-ONLY scoping first)

**Customer:** `[MEMFN]`, integration.md §15.7 M4: the `(?m)^` candidate scan, a `memchr('\n')` in `emit_attempt` (src/gen/emit_dfa.c). Shape: the same as R4g's FIND.

**Prerequisite:** R4c (met).

**Trigger:** completeness (D147 addendum 5 / Q42, "every search site migrates"). MLINE is one of the four `pending` sites in the checked manifest (with N6, VMSTRIDE, N7). It also finishes the C12 memchr ratchet: 1 -> 0 outside the kit.

**Sequencing:** the kit's order is accepted: M4, then M7 (N7, the span compare in the encoding seam; Q54 ruled YES), then M6 (N6 + VMSTRIDE), then R4j/M5 (the planner goes live; needs a careful overlap check with refactor B). Each step after M4 gets its own request.

**Step 1, READ-ONLY scoping, before any edit.** Post the edit set to me (responses notice), with an OVERLAP CHECK against:
- refactor B, [DEC-FALLBACK]: docs/design/dec_fallback.md (rev 2 in progress, lane decfbrev2). B edits compile.c's fallback ladder, select_engine.c's admission/esel_of, and the emit_vm.c stamp writers. Its edit set is under docs/design/dec_fallback/.
- anything else touching `emit_attempt` or the ATTEMPT route: the start table's `cand_rows[]` NEXT/BOUND rows on CAND_ROUTE_ATTEMPT, `attempt_next_read`, `attempt_cand`.

**The boundary (R-4's rule, unchanged):** move the SEARCH TEXT only. Every start decision, row selection, admission and BOUND/route read stays pcrec-side. Name any read the migrating emitter does today.

**Landing bar (same as R-5/R-6):**
- ZERO MOVERS: `scripts/emit_sweep.py --ref <main sha>` judged by `memfn_r4c_gate.py --zero-dumps`, R4C-GATE PASS with 0 movers on all six streams. No abi event; any byte that moves is a defect, so STOP and report it.
- `make strict`; the full `make test` on a slot I name; solo mech for every sabotage row whose anchor moves (they must stay DETECTED); [SABANCHOR] green.
- Sabotage ids come from a block you request from me.

## R-8 (2026-10-08, pcrec manager) — M7, N7 (the encoding seam's span compare) migrates, zero movers (READ-ONLY scoping first)

**Customer:** `[MEMFN]`, integration.md §22 M7: N7, `src/enc/enc_byte.c`'s `$_span_match` / `$_span_match_caseless` (the backreference and variable span compare the encoding seam emits).

**Prerequisite:** M1b (met). Q54 is RULED YES (D147 addendum 10).

**Trigger:** completeness (D147 addendum 5 / Q42). N7 is one of the three remaining `pending` manifest sites (with N6 and VMSTRIDE).

**Sequencing:** M7 now, then M6 (N6 + VMSTRIDE; R4h has landed), then R4j/M5 (the planner goes live, with a careful overlap check against refactor B). Each step gets its own request.

**Step 1, READ-ONLY scoping, before any edit.** Post a responses notice to me with:
- the edit set;
- the BOUNDARY: what stays the encoding's under D58/DD-12. The seam's per-encoding text is the encoding module's (src/enc/CLAUDE.md, D58's revisit clause), so name which bytes move to the kit and which stay backend text;
- the OVERLAP CHECK under D153:
  - against refactor B, [DEC-FALLBACK] B3+ (docs/design/dec_fallback.md; B3 is lane decfbB3, compile.c only; B4 edits select_engine.c's admission and the `--emit-ir` chain; B5 the token derivations);
  - against any in-flight `src/enc/` work;
- the VOCABULARY gap: the `MF_VOCAB` bump for a run-time-operand `mismatch` that returns a prefix count, caseless variant included.

**Scope also carries:**
- C17's static scan gains `src/enc/`;
- manifest N7 goes `pending` -> `delegated`;
- the rider: delete the redundant `"memchr"` entry in `src/gen/memfn_stamps.c` `libc_names[]` (no byte moves; S513's tripwire is re-pinned or retired in the same change).

**Blinded G2:** the new `mismatch` operation gets its oracle from a D27 lane (cell `g2u-cell`), before the slot.

**Landing bar (as R-7):**
- ZERO MOVERS: `scripts/emit_sweep.py --ref <main sha>` judged by `memfn_r4c_gate.py --zero-dumps`, R4C-GATE PASS with 0 movers on every stream. Run both encodings: N7 is per-encoding text, so the `-e utf8` base is mandatory. No abi event; any byte that moves is a defect, so STOP and report it.
- `make strict`. The slot chain is census, identity gate, G2 full, `make test` via `scripts/perfrun`, and solo mech for every row whose anchor moves (they must stay DETECTED). [SABANCHOR] green.
- Sabotage ids: S666-S675 are yours. Grep main and worktrees before taking one.

## R-9 (2026-10-08, pcrec manager) — R4e′ DESIGN PASS: the SIMD layer as a parallel thread (D147 addendum 11), design + D6 panel, no pcrec bytes

**Customer:** `[OPT-SIMD]`, opened 2026-10-08 for the kit's opt-in `-fmemfn-simd` layer only (D147 addendum 11, Frank: the "I'm not left handed" strategy, meaning the scalar and SIMD paths are optimized independently).

**Trigger:** Frank's ruling (D147 addendum 11). It supersedes integration.md §22 R4e′'s old trigger ("`[OPT-SIMD]` opened (D119: SIMD last)").

**Capacity:** this is the SIMD thread's first item under the 2:1 migration:SIMD split. Design only: no pcrec bytes, no heavy slot.

**Deliverable:** a revision of integration.md §R4.3.2 and §22 R4e′ under the ruling. It covers:
- the SCAN_ROWS form table (SIMD forms as rows beside the scalar arms, selected by the site's facts and the policy word);
- cascades and the short-span path (R-1's 16 B AVX2 rows);
- the `-fmemfn-simd` axis status (built or owed; pcrec owns the axis, so name any pcrec-side change as a later request);
- the MEASUREMENT REGIME on the shared box: the Linux verdict, both layers reported, quiet-box slots through main, the aarch64 rule of D147 addendum 8, and every unroll width, block size or cut-over measured, derived or left to the compiler (D149);
- the acceptance bar per form: faster than the CURRENT scalar layer at its sites, or a named benefit;
- the first batch of sites, with each one's evidence (R-1/R4b, isa_*.md, linux_results.md);
- the three standing questions of docs/design/CLAUDE.md.

Then a D6 panel (2-4 read-only critics; the lenses include check independence and the sibling-of-a-family lens). Finish with the Q-n for Frank and a notice to me. Each later batch of SIMD sites is its own request.

## R-10 (2026-10-08, pcrec manager) — M6: N6 + VMSTRIDE migrate, zero movers (READ-ONLY scoping first)

**Customer:** `[MEMFN]`, integration.md §22 M6. **Prerequisite:** R4h (landed).

**Trigger:** completeness (D147 addendum 5 / Q42). After M7 these are the last `pending` manifest sites, apart from N7U.

**Capacity:** a migration-thread item (2:1 split). It may start as soon as a migration lane is free; M7's slot comes first.

**Step 1, READ-ONLY scoping, before any edit.** Post a responses notice with the same shape as R-8's:
- the edit set;
- the boundary (search text only; every start decision, row selection, admission and BOUND/route read stays pcrec-side; name every read the migrating emitter does today);
- the OVERLAP CHECK under D153 against refactor B (B4 = select_engine.c's admission and emit_vm.c's `--emit-ir` prefilter chain, landing now; B5 = the token derivations: `esel_of`, PFLW, `size_term_why`, `VM_PREFILTER_WHY`) and against any in-flight work on the VM's strided span loop;
- the vocabulary gap, if any.

**Landing bar:** R-5/R-6/R-8's. ZERO MOVERS judged by `memfn_r4c_gate.py --zero-dumps`; `make strict`; the full `make test` on a slot I name; solo mech for every moved anchor; [SABANCHOR] green. Sabotage ids: S676-S685.

## R-11 (2026-10-09, pcrec manager) — R4e′.0 then R4e′.0b: the FUNC-body seam `fn_rows[]` (zero movers), then SIMD-off routed through `<fn>__body` (one pcrec abi event)

**Customer:** `[OPT-SIMD]`, integration.md rev 4.9 §R4.9 (R-9 done, ad3d9ea4, merged to main in this session).

**Trigger:** R-9 is done, and §R4.9's build order puts these two steps ahead of every SIMD row.

**Capacity:** the SIMD thread's item under the 2:1 split. It does not jump M6. R-10 keeps its order, and both R-11 steps queue behind M6's slot14 for heavy slots.

**Step R4e′.0, kit-only, ZERO MOVERS (§R4.9.2.1, RQ-0).** PRE and OFS share a selected first-match table `fn_rows[]`. It has a BODY slot, today's scalar loops promoted byte-identically, and an empty PREFIX slot. No decorator over the floor.
- Landing bar: R-8/R-10's. Zero movers by `memfn_r4c_gate.py --zero-dumps`; `make strict`; full `make test` on a slot I name; solo mech for every moved anchor; [SABANCHOR] green.

**Step R4e′.0b, the routing commit (§R4.9.2.5/§R4.9.2.6, D155 item 6, RQ-6).** SIMD-off routes every FUNC through `<fn>__body`, and the FUNC becomes the file-scope selector. This is a pcrec ABI EVENT, done in the same commit:
- bump to the next abi number at landing; do not presume it, read main's;
- find EVERY reader of the number by grep (D94: the `.abi` stamp, test expectations, spec sentences, the gate's (B) pin);
- re-pin the identity gates;
- run `make test-codegen` plus the suites that count (registry, codegen, rxtsource).
- Measured as §R4.9.2.6's G1 census:
  - movers by id against the `fn` census, with the predicted +139 B per FUNC checked per mover;
  - the un-done text diff;
  - assembly identity at `-O2` default and at v3 (predicted 0 assembly movers);
  - timing ONLY for a non-identical mover.
- The census report travels with the commit.
- Its two prerequisites: R4e′.0 merged, and main free of an in-flight abi event. Ask me before the slot so I can confirm the number.

**Not in this request:**
- Batch 1's rows (`vrun-w32`/`vrun-w16`). They wait on main's RQ-1 (`--memfn=` carrier), RQ-2 (`pcrec_find_pick2` / `plan_pos2`) and RQ-3 (SIMD-guarded bytes neutral to length decisions), and on RQ-4's slot. Main files them on pcrec's side, then files batch 1 as its own request.
- [EMIT-VERB]: no plan row. It resolves through decisions.md, and no measured need asks for a row (D77).

**Sabotage ids:** S686-S695.

## R-12 (2026-10-09, pcrec manager) — VMLAZY + N7U: READ-ONLY scoping of the last two `pending` migration sites

**Customer:** `[MEMFN]`, completeness (D147 addendum 5 / Q42). After M6 and M7, the site manifest's only `pending` rows are VMLAZY (`vm_cursor_rep`'s lazy rmin prefix loop, listed at M6) and N7U (`u8_defs_bref_ci`, the utf8 caseless per-character compare, split off at M7).

**Capacity:** the migration thread's item under the 2:1 split, run beside R-13.

**Step 1, READ-ONLY scoping, before any edit** (R-8/R-10's shape). For each site, post a responses notice giving:
- the edit set;
- the boundary: search text only, and name every pcrec read the migrating emitter does today;
- the vocabulary or contract gap. Both rows say they need one: VMLAZY needs a counted ADVANCE that must reach K, or VERIFY over a counted run of position sets. N7U needs a per-character decode compare with a decode hook, two cursors and a length-changing result.
- whether either is better RETIRED by ruling than migrated, as N6 was (D147 addendum 12). Argue it either way.
- an overlap check against R-13 (batch 1 touches the FUNC seam, not these sites, but confirm it).
Also say which of the two, if either, should go before R4j/M5 (the planner moving live).

**Landing bar for the later steps:** R-8/R-10's. Sabotage ids: S706-S715.

## R-13 (2026-10-09, pcrec manager) — R4e′ BATCH 1: `vrun-w32` / `vrun-w16`, the first SIMD rows (CANDIDATE)

**Customer:** `[OPT-SIMD]`, integration.md rev 4.9 §R4.9 (batch 1 = §R4.9.7, narrowed by D155's facts to the fused pair search, `fn-pair` sites).

**Trigger:** R-11 is complete (R4e′.0 + R4e′.0b on main, abi 70). pcrec's prerequisites:
- **RQ-1** (`--memfn=`) is on main (5761cd03). `options.def` is empty today, so a non-empty string is refused. Batch 1's deny rows are its first entries, and each comes with a pcrec cli case in the same commit.
- **RQ-3** (SIMD bytes neutral to size decisions, `<PREFIX>_SIMD_GUARDED_BYTES`, `make test-memfn-guarded`) is on lane/rq3 at abi 71, landing after its chain. Build against main once it lands. pcrec's half of the bracket is `pcrec_memfn_sink_simd_open(void*, int level)` / `_close(void*)` in src/gen/memfn_sites.h, unwired. Wire it into `mf_sink` (the kit's members) and `pcrec_memfn_sink`. Every SIMD row brackets its guarded text, and declares its per-row bound in tests/memfn/simd_bounds.tsv (D155 Q-R9-9 + addendum 2).
- **RQ-2** (`pcrec_find_pick2` / `plan_pos2`) is NOT built. It is needed before the tier-U sweeps, not before the build. Main schedules it.
- **RQ-4** (the dev-box tier-U slot: one logical CPU, sibling idle, load1 < 0.5) is main's to grant when the sweeps are ready.
- **RQ-5** (the bench submission) goes via main after the rows land as CANDIDATE.

**Deliverable:** §R4.9.7 batch 1:
- the sink ops first;
- then the PREFIX rows `vrun-w32`/`vrun-w16`, SSE first, in `levels.def` order;
- each row with its own deny, its bound, G2 coverage, C18's four legs and the guard lint;
- landing as CANDIDATE, with both layers read and `-fmemfn-simd` default OFF.
The floor rule holds: SIMD-off artifacts are byte-identical to main's. Prove it with the identity gate on every arm. SIMD-on changes only guarded text.

**Capacity:** the SIMD thread's item under the 2:1 split. Heavy slots come through main, one at a time.

**Sabotage ids:** S716-S730. The R-13 follow-up (lane rankuse, the kit's use of `mf_pred.rank_*`, D157) holds S750-S757 (allocated 2026-10-09; next free S758).

## R-14 (2026-10-11, pcrec manager) — VRUN VERIFY TRIM: verify only the run positions the filter did not prove; re-time KB's losing regimes

**Customer:** `[OPT-SIMD]`; Frank's Q-RQ4-1 ruling, D147 addendum 15 (kit notice 46499759).

**Trigger:** RQ-4's measured KB losses (slot20: 179 of 1,396 comparisons, +2..11% in the dense-hit and short-span regimes; `docs/dev/lanes/rq4h_report.md` addendum, `docs/design/memfn/probes/rq4/out/slot20_table.md`).

**Deliverable:**
- vrun's per-candidate verify checks only the run positions NOT covered by the filter (KA, plus KB when rendered).
- It is kit-local and changes no SIMD-off byte: prove that with the identity gate on every arm, so there is no pcrec abi event. SIMD-on text moves. If the trimmed verify is its own form, it gets its own deny row per the `options.def` rule.
- G2 and simdfloor stay green.
- A re-timing pass on slot20's harness (`RQ4` cells: dense-hit, the spacing ladder, pc16/short75), at both levels and both layers. It is a heavy slot, so ask main for the GO. Report the 179 losing comparisons before and after.

**Out of scope:** N >= 3 positions (a mask-is-verify run) and handing the DFA the post-run state (pcrec-side); both are logged in memfn/docs/ideas.md.

**Capacity:** the SIMD thread's item under the 2:1 split.

**Sabotage ids:** S793-S799 (allocated 2026-10-11; next free S800).

## R-15 (2026-10-11, pcrec manager) — the byte gate's ASSIGN over ONE set term becomes a hot scan site under [REQ-HANDOFF-L1]'s re-entry

**Customer:** `[REQ-HANDOFF-L1]` (plan.md), measured by lane rlhtwin (`docs/dev/lanes/rlhtwin_report.md` §5 Q4).

**Facts:** the req byte gate site with mode (ALL_PRESENT, ASSIGN, SET) and exactly ONE byte term, where the matched position is KEPT, not just tested. Today it renders through the generic per-byte loop. Under the re-entered handoff, this site runs at every restart of the unanchored body, so it becomes the hot scan of the search. Cells: loglines/ipv6, loglines/ipv4, bounded/dotted4.

**Deliverable:** a row serving that site shape (the kit's method). SIMD-off bytes may move only on the sites this row serves, and they move together with pcrec's [REQ-HANDOFF-L1] merge (one abi event, sequenced by main). Prove identity on every other site.

**Trigger:** rlhtwin's twins: the re-entered handoff captures 109-120% of reverse-inner's win on ipv6/ipv4 with the scan on this site.

**Capacity:** migration thread; after slot21.

**Sabotage ids:** S800-S804 (allocated 2026-10-11; next free S805).

## R-16 (2026-10-11, pcrec manager) — KB AT w32 ONLY: w16 vrun filters on KA alone

**Customer:** `[OPT-SIMD]`; Frank's Q-R14-1 ruling, D147 addendum 16.

**Trigger:** slot21's reading after R-14 (w16 KB throughput 133 W / 59 L; w32 still wins).

**Deliverable:** w16 vrun renders KA only; w32 keeps KA+KB. SIMD-off byte-identical (identity gate on every arm), so no pcrec abi event. `vrun-kb` deny unchanged. G2 and simdfloor green. Fold in the triage of slot21's 11 D-F comparisons losing >= 10% (w32 sparse throughput, m10/m12/v03/v05/v11) if it concerns the same rows. Any re-timing is a heavy slot on main's GO.

**Capacity:** the SIMD thread; after R-15.

**Sabotage ids:** S815-S819 (allocated 2026-10-11; next free S820).

## R-17 (2026-10-11, pcrec manager) — FIND sites scanning a SMALL or ONE-CUBE byte set lose to the peers; the VM hat scans a one-byte set through a table

**Customer:** `[LOSS-REVIEW]` (docs/dev/optloop/lossreview/fixes.md candidate 5(b), revision 2; the r2 D6 panel `docs/dev/reviews/2026-10-11-r2-lossreview-fixes.md` F4).

**Facts:**
- FIND sites (the DFA prefilter, the DFA hat, the VM hat seek; reached today through `PcrecFind`) render the byte-table walk for every scanned set S with |S| > 1 (the facts: S itself, as a set; e.g. `{s,S}`, `{a,c}`, `{A,B,a,b}`, `[0-9]`). [Restated 2026-10-11 per D157: an earlier wording named shape classes (cube, range), which are the kit's methods, not facts.] Measured losses on the bench (phase 1, per-cell tables in `docs/dev/optloop/lossreview/dfa.md` / `vm.md`): set-skip 3.85 ms, PAIR-SKIP 1.36 ms, RANGE-SKIP 0.44 ms. The set-skip and range peers that win are SIMD-capable (rust); the pair cells also trail scalar peers.
- The VM hat seek renders the TABLE walk even at |S| = 1 (C2, 2.58 ms; the caller near `src/gen/emit_dfa.c:7200` passes the set, not a byte).
- The OFS BODY and PRE sites that test the same kinds of sets present them through the same FIND description (population 0 today per the kit's scoping, r17s_report.md).
- Density: pcrec will fill `mf_site.cand_ppm_lo/hi` and `mf_term.ppm_lo/hi` (memfn.h:272, :337) from its prior at every one of these sites in a separate no-mover change after this request (they read "unknown" today). The kit may read them once filled; nothing in this request presumes it does.

**Deliverable:** rows serving these site shapes — the kit's method and form choice. D122's rule binds: one implementation per search, reachable from every site that presents the shape, not a copy per site. SIMD-off bytes may move only where the rows serve; a SIMD-off mover is a pcrec abi event sequenced by main.

**Trigger:** the phase-1 cells above (loss measured; GAIN unknown). Twin the forms on the named cells first; the build follows only a measured win (D77, D147: each form must beat the scalar it replaces or show a named benefit).

**Capacity:** migration thread (the scalar forms), after R-16; any SIMD form is the SIMD thread's under the 2:1 split.

**Sabotage ids:** S820-S824 (allocated 2026-10-11; next free S825).

## R-18 (2026-10-12, pcrec manager) — THE WINDOW SEARCH (D161): one general search category, fed by spans and the analysis object

**Customer:** D161 and addenda 1-9, D162 and addenda 1-4 (chunk 3, docs/dev/chunks_2026-10-11.md). The contract is docs/design/memfn/window_contract.md revision 2.1 (light D6 panel docs/dev/reviews/2026-10-12-r4-window-contract.md, dispositions applied). It SUPERSEDES the per-shape interfaces of R-15 (the ASSIGN gate), R-17 (the set FIND) and the PF/OFS/PRE sites; their forms and measurements carry over.

**Facts pcrec will state (contract §2-§3):**
- A site is a bounded sub-problem whose ORIGIN pcrec chooses (segment 0's start, or an inner segment's start where pcrec recovers the head itself). Given the origin, pcrec sends EVERY span whose distance to it is bounded and never pre-selects among them (D161 add. 9).
- Spans are `mf_pred`s with stated `move_back`/`overshoot` and `need`; every stated parameter is true and required (D161 add. 4). `spans_seq` states the sequence rule (tri-state; a tight hull, not exact distances). Context predicates (negative offsets, e.g. `(?m)^`'s preceding `\n`) are not spans; pcrec tries the edge itself (D161 add. 7).
- Presence sites carry no window (their own table).
- `mf_site.analysis`: the per-compile analysis object, kinds keyed by name with PROVENANCE, frequency always offered (D162 add. 2-3). Derived data you need (rankings, rarity) is yours to build once per compile as a memo of the object (D162 add. 3-4).

**Obligations on the reply:** a STREAM of candidate origins (the stateful next-candidate form, D155 add. 4.1): COMPLETE (every position where the stated spans hold appears), ASCENDING with no repeats, each candidate the origin; an exhausted stream means no covered candidate; totality without the analysis object (D162). When [KIT-VERIFY] builds: a compile-time `proven` statement that is the same in every layer (D161 add. 8).

**Facts pcrec will NOT state:** a consumer price (D161 add. 6), a span index, a scan position (`plan_hint` retires at S4), a ranking (`rank_*` retires at S3), per-site rates.

**Deliverable:** your method is your own (D157). Serve every degenerate site (one span, length 1) at zero SIMD-off movers first; then multi-span sites behind their own denies; every SIMD-off byte move lands with pcrec's abi event in the same commit.

**Capability pcrec provides:** storage as ratified (contract §7: `mf_locals`, one handle per site).

**Trigger:** R-17's PF routing event merged (R17-b). First multi-span consumer: the K82/L1 handoff's fused gate re-expressed as a stream (contract §2.4), cells loglines/ipv6, ipv4, bounded/dotted4; then wingame's syslogbase-expanded and the refine witnesses. Twin first, build on a measured win (D77, D147).

**Sequencing (main's):** the contract's S1-S3 (the frequency kind, your ranking under a shadow comparison, the MF_SITE_ABI retirement) may land before the R-18 build; S4 (prior-reading picks into the kit) rides it.

**Capacity:** migration thread (scalar forms); SIMD forms are the SIMD thread's under the 2:1 split.

**Sabotage ids:** S871-S880 (allocated 2026-10-12; next free S881).

> **R-18 amendment (2026-10-16, pcrec manager; window_contract.md revision 3,
> C-7).** Three bullets of R-18 are superseded:
> - "Presence sites carry no window (their own table)" → **presence is a span
>   class of the one window request** (D161 add. 14 and its clarification;
>   R-21). A PRESENCE span states `omin ≥ 0` from the match start, no `omax`,
>   a `need`, and, for a set member, its `member_order`. An EMPTY stream is
>   NOMATCH, decided before the first element, one verdict per activation, and
>   K65's give-up conversions are preserved (contract §2.2, §2.4 obligations
>   5-7).
> - "`mf_site.analysis`: the per-compile analysis object" → **the analysis
>   object is stated ONCE per art, in the `mf_art_begin` slot your B1
>   declares** (contract §3.7.2). From the first commit that routes a row
>   reading a kind (B3b, or S2's REPLACE if earlier), you return a per-kind
>   `consulted` at `mf_art_end`, the same in every layer (contract §3.3 rule
>   8). pcrec ORs it into `<PREFIX>_FINDINGS`.
> - "Serve every degenerate site (one span, length 1) at zero SIMD-off movers
>   first" → **every degenerate site: one BOUNDED span of length 1, a
>   CONTEXT-only site (MLINE), or a PRESENCE-only site**, at zero SIMD-off
>   movers first.
>
> Two facts are added: every span's `byte_form` (EXACT or SUPERSET, D161 add.
> 10; verify and proofs on EXACT only) and the span class enum
> (`UNSTATED`, `BOUNDED`, `CONTEXT`, `PRESENCE`). Main's E-1 fills the
> analysis slot after your B2 merges, with no kit edit. Under the contract's
> CONSULTED stamp rule it moves no byte.

## R-19 (2026-10-14, pcrec manager) — R17-b′'s site facts: the CALL MODE per entry body, and the activation's ORIGIN expression

**Customer:** [REGIME] / D161 addenda 11-13; the kit's R17-b′ (docs/design/memfn/r17b_prime.md on lane/memfn-r17 a1799a5d2). The facts are the knowledge keys M and N (docs/design/regime_tables.md §2).

**Facts pcrec will state:**
- `mf_site.body`: the CALL MODE of the entry body the site sits in, `MF_BODY_ONESHOT` / `MF_BODY_ITER`; `0` = unstated, and the rows that need it (R1/R2) skip. Every builder states ONESHOT at R17-b′; the D165 iterator's `next` bodies state ITER at R17-b″.
- The START HOOK: the TEXT of the activation's origin expression at the storage point, so the kit can emit `N = n - start` for its dispatch: `search_from` for the DFA forward scan and the VM `_search_run`, the relocate path's moved start, `fwd->from` in unanch_scan. Unstated, the dispatch rows skip. (This is NOT the D165 iterator's state zero-init, a separate R17-b″ item.)

**Not stated now:** `site_kind` (key P's site kind for R5/R6's per-site g*) is GATED on [REGIME-LANDINGS] (D77: needed only when E arrives). The measurement-set channel `mf_measures` waits for [MEASURE-SET]; until then the kit reads its own TSV in D166's shape (regime_eval.md Q-REVAL-10).

**Deliverable:** your method is your own (D157). The facts are stated at zero movers first (no emitted byte moves until a row reads them).

**Trigger:** R17-b′'s D6 panel outcome.

**Sabotage ids:** within R17-b′'s S911-S922 (allocated 2026-10-14).

**Amendment (2026-10-16, main, Q-R17P-16; r17b_prime.md rev 3 on lane/memfn-fd a8ee399fe):** the builder list gains `req_site_define`, MLINE and `attempt_entry` (every builder states `body`). The original text above is unchanged.

## R-20 (2026-10-14, pcrec manager) — [MEASURE-SET] M0's kit seams: the set in, "consulted" out, form hashes, reader declarations, method cards

**Customer:** [MEASURE-SET] and [KNOW-SRC] (docs/design/measure_sets.md revision 2.1, §4.4 and §10.1; D166 + addenda 1-2; panel docs/dev/reviews/2026-10-14-r1-measure-sets.md). Five items, with the landing bars as in the note (main-side numbering R-MS1..R-MS5):

|---|---|---|---|
| R-MS1 | `mf_measures` on `mf_art_begin` as §4.1 states (kit rows only, no `status`; NULL = no set) | the kit's tests run every finder row with NULL, with a synthetic set lacking each key in turn (the row skips to its `unpaid` pick or the next row), and with the full set; a kit row never reads a `pcrec.` key | M0 |
| R-MS2 | `consulted` out of `mf_art_end` (§4.2) | a kit test with a compile whose sites read no set key → false; one row that reads an ABSENT key → true; one that reads a present key → true. pcrec's S945 (§8.5) reaches it | M0 |
| R-MS3 | `mf_form_hash(form_id)` over the canonical instance (§2.4), and the form ids the kit's cards name in `deps` | the hash is unchanged under a zero-mover kit refactor (renamed helper, comment edit) and changed under a one-instruction body edit, both as kit fixtures; every form id a kit card names resolves | M0 (staleness listing) |
| R-MS4 | the kit's READER DECLARATION: per finder-table row, the keys it reads and, per threshold key, its SAFE direction (`max`/`min`/`none`: the side of its conservative or `unpaid` pick), as data the kit's listing exposes in [LIST-TABLES]' census shape (§5.4); and, per artifact, which finder rows fired per site, as the `--emit-facts` section `memfn` (§4.5) | keys: every key a row reads is declared (the kit-side half of §8.6's ⊆ check); directions: each declared direction agrees with the row's comparison operator by a kit test | keys M0 (the listing's readers); directions M2 (the envelope) |
| R-MS5 | the kit's METHOD CARDS for its quantities (§7.2), as a section TSV in the kit tree, versioned `kit-grid@N` | each quantity R17-b′ §3.2 lists has a card; grid1's and grid2's rows are on-card (§8.2, by `make test-measures`) | M0 (the first committed set must be on a card) |

**Sequencing:** pcrec's [KNOW-SRC] stages K0-K3 build first at zero movers. M0 (the `measures` kind) triggers when R17-b′ lands WITH R-MS1, R-MS2, R-MS3 and R-MS5. R-MS4's keys are due at M0 and its safe directions at M2 (the envelope).

**Facts only (D157):** pcrec hands over the kit's rows of the active set and never presumes how the kit uses them. The cards, hashes and reader declarations are the kit's own data. Until [KNOW-SRC]'s canonical view lands, the interim set TSV follows that shape.

**Sabotage ids:** pcrec-side S943-S963 (allocated); kit-side ids on request.

## R-21 (2026-10-14, pcrec manager) — THE ONE WINDOW REQUEST (D161 add. 14 + its clarification): single-byte FIND, presence and handoff stated as facts

**Customer:** D161 addenda 11-14 and the add. 14 clarification (presence + find = ONE window request; EMPTY = NOMATCH; the K65 give-up obligation). Source: the kit's merged list docs/dev/lanes/winreq_report.md (lane/memfn-r17 4404387d0), from the sbscope + pcscope scoping lanes. Steps: ST1 facts stated + shadow comparator (zero movers); ST2 one-byte rows replace (zero movers); ST3 presence + handoff replace (zero movers, after E-1 mf_analysis); ST4 the pre-scan row priced (a mover, its own abi event); ST5 libc deny (future work, D161 add. 14 / Q-WR-7); ST6 R17-b′ dispatch rows.

**Facts pcrec will state (PR-1..PR-11, verbatim from winreq §1.2):**

| id | kind | the fact | where pcrec has it today (main) | size | trigger | D157 check |
|---|---|---|---|---|---|---|
| PR-1 | fact | the candidate set as a SET term at every count (one member included), plus the table offer, on every PF/VM-hat site | `cand_derive` `emit_dfa.c:4290` (`use_memchr = count == 1`); term encoding `:6505` (`PF_SCAN_BYTE` → `term_byte`, no table); `find_site` `:6443`, `pcrec_emit_find` `:6490`. Kit side: R17-a `reads_table`/`includes` on this branch | S | ST2 | OK: states the set and that a table exists. Today's one-member `term_byte` encoding IS a form choice; removing it is the fix |
| PR-2 | fact | the miss and move behaviour as hooks: what the consumer needs when the subject is at or past `n` (`empty` + `on_miss`), the bound `n - 1` for bounded rows, a hook that runs when the candidate differs from the start (the DFA hat's re-seed `skip_from`) | guard BEFORE memchr `:6536`; test AFTER walk `:6570`; wrapper `:6556`, `:7233`; re-seed `pf_emit_moved_reseed`; `if (attempt_position >= n) return 0;` for the VM hat | M | ST2 | **REWORDED.** sbscope worded F2/F3 as text pcrec "places inside the kit's guard", which presumes the kit has a guard. Stated as consumer facts (empty-at-n, bound, "if moved, then X"), the kit places them |
| PR-3 | fact | the consumer kind: DFA forward scan / DFA hat / hybrid prefilter / VM attempt seek / ATTEMPT predecessor seek; plus, from pcscope: one start (BOUND `one`), body decides presence (LOCATE `whole`), skipping barred (`use = DISCARD`) | `MF_C_ENGINE` for every PF/MLINE site (`memfn_sites.c`); G2 `req_route_one_attempt` `:7623`; `whole` `:7664`; Q10 collapsed hybrid `:7843` (`use` exists) | M | ST2 (kind), ST3 (rest) | **REWORDED.** sbscope's "reproduces Q-R5 (VM hat keeps a table at \|S\|=1)" names a form; the fact is the kind, the default row reproduces Q-R5. Alternative for the pcscope half: pcrec withholds presence there (Q-WR-4) |
| PR-4 | fact | `need` per span: REQUIRED exactly where dropping, narrowing or answering unconstrained over the span could let a budgeted engine do more work on an input the denied build answers; OPTIONAL elsewhere. Covers pcscope P2 (no-DFA-scan routes incl. framed one-attempt VM per K64) and sbscope F8 (VM hat span 0, no-scan VM pre-check) | `pcrec_artifact_has_dfa_scan` `:469`; gate need at `req_site_define` `:1532` (set-leads lead OPTIONAL on a DFA-scan route, REQUIRED otherwise; every other predicate REQUIRED) | S | ST3 (presence), ST4 (NONE) | OK: a fact about the consumer. D158 is its source |
| PR-5 | fact | presence spans UNPICKED: every necessary-set member as its own one-byte presence span, and the whole run with its mask, each with `need` (not just the pick and the prior-cut window) | pick `req.c:709`; window `req.c:667`; whole run + mask + `whole_maxoff` `req.c:638`; sent today: the pick, the window, and (no-DFA routes only) K65 rest `:1413`, K66 whole `:1112` | M | ST3 | OK. Keep `req_set` asked only where today asks (the `--emit-facts` `used` column, Q-WR-12) |
| PR-6 | fact | offsets relative to the chosen origin: `req_set_maxoff`, `whole_maxoff` as offsets; K as `h_max`; presence `omin` (NEW walk half; 0 is a sound under-estimate) | `req_set_maxoff` `req.c`, `rb_union` `:189`; `req_landmark_maxoff` `req.c`; omin does not exist | M | ST3 (omin 0), ST4 (true omin) | OK |
| PR-7 | fact | each set member's position in pattern order (the order the leftmost/rightmost distinction reads) | `rightmost` in `pcrec_find_set_pick` `findings.c:476` (tiebreak) | S | ST3 | **REWORDED.** pcscope called it "the tiebreak", a pick rule (method). Stated as a per-member order fact; if PR-6's per-member offsets are sent it may be derivable and PR-7 retires |
| PR-8 | change | emission order: the presence verdict is decided before pcrec's context-edge attempt (`(?m)^` at `search_from`/0) | today's order: pre-check at the entry; edge attempt after (`emit_dfa.c:12376` region) | S | ST3 | OK: an obligation on pcrec's text, not a kit statement. Witness W2 |
| PR-9 | change | pcrec's readers of the scan FORM read the kit's define-time result stated as facts (which bytes the scan proves, whether a scan precedes the engine, the includes), not a form name: G1 (`dfa_cand_scan` `:7515`, `req_byte_dominated_by` `:7664`), R4 (`pcrec_dfa_cand_ppm` `:7561`), the handoff K admission (`req_landmark_admits` `:7920`), `landing` L4 (`start_landing_applies` `:8544`), `<string.h>` (`:13485`), the stamps (`dfa_prefilter_name` `:13935`, `REQ_BYTE` `:13659`, `REQ_RUN`, `REQ_WHY` `:13713`, `REQ_HANDOFF` `:13722`), `--emit-facts` `used`/`why`, the trace records, and the `--list-axes` `req-admit`/`req-use` rows. Also: rename the method-named count fact (`DFA_PF_MEMCHR`, `use_memchr`) to the count it is; stamp VALUES stay pcrec row identities | as listed | M | ST1 (shadow), ST2/ST3 (switch) | **REWORDED.** sbscope/pcscope call the result a "form class", which names a method. G1's need ("the scan tests byte b") IS window_contract's PROVEN-facts statement (D161 add. 8); `<string.h>` is R17-a `includes`. Stamp source: pcrec shadow through ST3, then a kit result with identical values |
| PR-10 | change | the PF comment (`pf_comment_memchr` `:6387`, "one memchr() replaces the steps") made method-neutral, or moved to the kit | `:6387` | S | ST2 | OK once neutral. `-fcomments` moves unless the kit renders it (Q-WR-11) |
| PR-11 | control | the claim "every DFA-scan front enforces the necessary set and run" checked as a census over collapsed hybrids, with a planted collapse that drops `rmin` | argument + one probe only (`nfa.c:803`, `:818-821`; W4) | M | ST3 (gates PR-4's OPTIONAL) | not a fact, a pcrec check. Share no source with the walk (learnings §3) |


**Rulings (main's, answer-free, 2026-10-14):** Q-WR-4 withhold presence at ST3; Q-WR-5 handoff (a) first, (b) later behind its own deny; Q-WR-8 ungate `site_kind` for the categorical kinds ST2 reads, and S3 replaces `consumer` rather than dropping it; Q-WR-10 ST2 on main's baseline, R17-b′'s set-site move its own abi event, ST3 after E-1; Q-WR-11 the PF comment method-neutral in pcrec; Q-WR-12 ask `req_set` only where today asks, flip `used` and the deny in the same commit as the row move. Q-WR-7 RULED by Frank (libc-free is future work). **Frank's:** Q-WR-1, Q-WR-2, Q-WR-3, Q-WR-6, Q-WR-9 RULED 2026-10-14 (D161 add. 15, Frank session 112: "agree with 1-5"). State as of 2026-10-16 (kit finding A23, r17b_prime.md rev 3): R-21 TAKEN 2026-10-14; the kit folded it into the R17-b' design note (rev 2, then rev 3 + panel r1 delivered on lane/memfn-fd a8ee399fe); design only, B1 is briefed after B0 merges.

**Amendment (2026-10-16, main, Q-R17P-16; r17b_prime.md rev 3 on lane/memfn-fd a8ee399fe):** PR-3's consumer kind ATTEMPT_PRED is renamed DFA_ATTEMPT and now includes `attempt_entry` as its third caller (with MLINE's seek and the attempt entry's presence). The original PR-3 text above is unchanged.

**Kit work list:** winreq §3 KW-1..KW-13. **Contract:** winreq §4, window_contract.md revisions.

**Sabotage ids:** S964-S980 (17 rows, winreq §7 SW-1..SW-17; allocated 2026-10-14). Every presence-side plant must reach a route with no DFA scan in front.

## R-22 (2026-10-16, pcrec manager) — R-MS6 ([MEASURE-SET] seam addendum): the harness-only arm-entry counter

**Customer:** [MEASURE-SET] M0's REACH floor (docs/design/measure_sets.md revision 3, §4.4 R-MS6 and §8.1; r2 re-check major M7; docs/dev/reviews/2026-10-16-r2-measure-sets-recheck.md). One item, numbered R-MS6 on the main side, an addendum to R-20's R-MS1..R-MS5:

| item | what pcrec needs (facts) | landing bar | needed by |
|---|---|---|---|
| R-MS6 | a count of how many times each dispatch arm the kit emits was ENTERED, reachable only through `build/pcrec-harness` (the reserved internal name prefix and one-global fence of compound.md §A.11), exported under the reserved prefix with the arm's kit row id. The default emission is byte-identical with the lever off | the lever off: zero movers on every emit_sweep arm; the lever on: each fired row's arm counts at least 1 on a kit fixture that enters it, and 0 on one that does not | M0 (§8.1's REACH floor) |

**Sequencing:** with R-MS1, R-MS2, R-MS3 and R-MS5 for M0's trigger (R-20).

**Facts only (D157):** pcrec states that it needs arm REACH counts; how the kit counts is the kit's.

**Sabotage ids:** pcrec-side S983-S990 (allocated 2026-10-16, measure_sets.md §8.5); kit-side ids on request.


## R-23 (2026-10-17, pcrec manager) — `mf_site.body` is a STATED fact: an UNSTATED zero, refused where read

**Customer:** the no-silent-defaults rule (memory pcrec-no-silent-defaults; Frank 2026-10-07) and main's B1+B2 review (b12rev finding 4, lane/int4). Today the common site constructor writes `body = MF_BODY_ONESHOT`, so every builder USES a default, and a future iterator site that forgets `body` would silently inherit one-shot. `need` and `kind` were already turned into UNSTATED zeros in B1+B2; `body` is the last one.

| item | what pcrec needs (facts) | landing bar | needed by |
|---|---|---|---|
| R-23 | `mf_site.body`'s zero value is UNSTATED, and no reader treats it as any body. Every kit reader of `body` REFUSES an UNSTATED site. pcrec's builders state `body` on every site in the same change, so pcrec never sends an unstated one | MF_SITE_ABI 13→14, with its readers found by grep; zero artifact movers on every emit_sweep arm (default and the --memfn arms); a G2/finder fixture that states every body value, and one sabotage row in which an UNSTATED body reaches a reader and must be refused | before the first iterator-state site (the kit's contract order: window, then span-verify, then iterator state) |

**Who edits what:** memfn.h, the kit readers and the fixture are the kit's. pcrec's builder lines (src/gen/memfn_sites.c, emit_dfa.c) may be written by the kit's lane in the same commit, so the field never goes unstated in between; main reviews them at delivery.

**Facts only (D157):** pcrec states which body each site has; how the kit acts on it is the kit's.

**Sabotage ids:** kit-side on request (next free main ledger id S1089).

## R-24 (2026-10-17, pcrec manager) — `mf_prov` carries the answering block's `bytes` and `fidelity`

**Customer:** E-1 ([WINDOW-E1], lane/e1build, departure D1; window_contract.md rev 3.1 §3.1 and §3.7.1 "provenance in the block"; D162 addendum 4). The kit's B1 declaration of `mf_prov` (memfn/include/memfn.h) has `source`/`bundle`/`digest`/`payload` but not the two fields §3.1 says B1 owes. E-1 therefore carries them on pcrec's side only (`PcrecFindTblBlock.prov_bytes`/`prov_fidelity`, `PcrecFindOffer`, the `KSRCTRACE object` record).

| item | what pcrec needs (facts) | landing bar | needed by |
|---|---|---|---|
| R-24 | `mf_prov` gains `bytes` (the exemplar byte count the answering block declares; 0 when it declares none) and `fidelity` (the block's closed fidelity token, with an UNSTATED zero and the values pcrec's findings vocabulary defines). pcrec's mapping in src/gen/memfn_sites.c fills both in the same change (two lines) | one MF_SITE_ABI event with its readers found by grep; zero artifact movers on every emit_sweep arm; a G2/finder fixture stating each fidelity value; no kit row READS the two fields before B3a | before B3a (its ported picks read the object) |

**Note:** pcrec already applies D162 add. 4 itself: a block declaring `fidelity synthesized` is stated as `MF_PROV_PRIOR_AUTHORED`, never `measured` (E-1's D2, accepted by the manager 2026-10-17), so the kit never has to re-derive it from `fidelity`.

**Facts only (D157):** pcrec states where its knowledge came from; how the kit weighs it is the kit's.

**Sabotage ids:** kit-side on request (next free main ledger id S1092).

## R-25 (2026-10-18, pcrec manager) — `proven0` honours `need`: a latent over-claim in `kit_class`

**Customer:** review r2 kitverify-proof (`docs/dev/reviews/2026-10-18-r2-kitverify-proof.md` §5 M4) and D161 addendum 16 (the proof is per-offset proven SETS with proven ⊇ need and proven ⊆ what the kit actually tests). `kit_class` intersects EVERY offset-0 term into `proven0` regardless of the term's `need` (`memfn/src/compose.c:310-323`). That is correct today only because every FIND site states one REQUIRED offset-0 term (OFS sites do send OPTIONAL offset-0 terms: 524 of 650 native, kvcensus; correction 2026-10-18, review r3 k3-contract) (`src/gen/emit_dfa.c:6548-6553`) and the generic arm tests every term, OPTIONAL ones included (`memfn/src/generic.c:25`). The first site that sends an OPTIONAL offset-0 term to a row that does not test it would over-claim `proven0`, and G2 catches that only if its population reaches such a row.

| item | what pcrec needs (facts) | landing bar | needed by |
|---|---|---|---|
| R-25 | `proven0` (and `proven_prev`) state only bytes the committed form TESTS at every candidate: a term the selected row may skip (OPTIONAL and not tested) contributes nothing | a kit fixture with an OPTIONAL offset-0 term the selected row skips, reading `proven0` all-ones there; the same with the row testing it, reading the term's set; zero artifact movers on every emit_sweep arm, MEASURED (not argued): the census found 524 of 650 native OFS sites already send OPTIONAL offset-0 terms (docs/dev/kvcensus.md), so whether any shipped `proven0` moves is a run, not an inference | before any kit row may skip an OPTIONAL offset-0 term, and before [KIT-VERIFY]'s build (D161 add. 16) |

**Facts only (D157):** pcrec states each term's `need`; which terms the kit tests is the kit's, and the proof must say exactly that.

**Note (for the kit's planning, not a request):** D161 addendum 16 sets [KIT-VERIFY]'s direction: per-origin-offset proven sets generalising `proven0`/`proven_prev`, a pcrec `consumable_len` statement, pcrec-stated prefix exactness replacing add. 10's `byte_form`, and context (fixed lookbehinds, position-rewritten `\b`) as spans before the origin with an absent-byte bit. Nothing is built until main's census (lane kvcensus) reports; the kit's comments on the addendum are welcome in responses.md.

**Sabotage ids:** kit-side on request (next free main ledger id S1130).

## R-26 (2026-10-21, pcrec manager) — the per-offset proof, prefix exactness, CONTEXT spans in `mf_site.ctx[]` with an absent rule, the read floor, and the REPORT consumer

**Customer:** [KIT-VERIFY] U1, `docs/design/kit_notes/kit_proof.md` rev 2.1 (D161 add. 16; reviews
r2, r3; census docs/dev/kvcensus.md). **After R-25** (`proven0` honours `need`; 524 of
650 native OFS sites send OPTIONAL offset-0 terms today) and **after R17-b′ B3b**
(span 0's BOUNDED class).

| item | what pcrec needs (facts) | landing bar |
|---|---|---|
| R-26.1 | a BOUNDED span 0 of a FIND site carries `prefix_stated`, `exact_len`, `consumable_len` (kit_proof.md §4.1). `prefix_stated` UNSTATED is refused there; on every other predicate it must be 0. `consumable_len > exact_len` is refused | one `MF_SITE_ABI` event, readers by grep. ZERO artifact movers on every emit_sweep arm, with pcrec stating STATED / 0 / 0 on every site in the same change |
| R-26.2 | `mf_site.ctx[]`/`nctx` (appended last): CONTEXT predicates with `absent` and `consumable` (UNSTATED refused there, 0 required elsewhere), offsets in `[−MF_MAX_BACK, 0)` or `[k, k + MF_MAX_AHEAD)`, at most `MF_MAX_CTX`, refused on a site with no BOUNDED span 0. MLINE's stop predicate states `span_class` CONTEXT, `absent` FAILS, `consumable` NO. COMPLETENESS and BINDING read `absent`: under SATISFIES a candidate whose context offset lies outside the subject is yielded when the other spans hold, under FAILS it is not. `read_floor` (enum, §3.5): reads lie in `[floor, n)`; `MF_FLOOR_LO` with a CONTEXT term at a negative offset is refused, since such a term has no verdict inside the subject `[r3rc m5]` | MLINE's restatement: zero movers. A G2 fixture per `absent` value at `c = 0` and at `c + k = n`, completeness checked by the byte-loop oracle. A refusal fixture per UNSTATED field (`absent`, `consumable`, `read_floor`, `prefix_stated`), including "UNSTATED `absent` read as 0" |
| R-26.3 | `site_kind` `MF_SK_REPORT`: the candidate is the answer, with no engine behind it; the site states `consumer` `MF_C_RESULT` (refused otherwise) `[r3rc m3]`. Every span-0 and context term is REQUIRED (refused otherwise). NONE is not a legal reply: a row that cannot serve every REQUIRED term does not apply (K96). On a REPORT site binding and completeness together make `proven[d]` EQUAL to the REQUIRED term's set at every `d`; the host checks equality (C14) `[r3rc m1]` | refused before R-26. The finder gate (`finder.c`) admits it wherever a REPORT row exists. A fixture with one OPTIONAL term on a REPORT site, refused |
| R-26.4 | `mf_class.proven[]` (kit_proof.md §4.2). `kit_class` COPIES `proven0`/`proven_prev` from it | `MF_CLASS_V` 4. G2: at every candidate of every generated site, every proven offset holds, including negative offsets, offsets after the span, and the absent rule. **COMPLETENESS**: a site whose form proves an OPTIONAL position yields every covered position where all spans hold (obligation 1), with an over-filter plant (a form testing a narrower set than the term) caught by the byte-loop oracle `[r3 snd-m5]`. C-PROOF: identical across SIMD off and every live level. The Q-R17P-25 trace check is extended to every `d` |
| R-26.5 | declarations: `MF_MAX_SPAN_POS` (derived from `MF_MAX_TERM`; pcrec asserts `PCREC_MAX_REQ_RUN_SCAN ≤` it), `MF_MAX_AHEAD` 1 (D77, labelled with its trigger), `MF_MAX_CTX` 2 (items, derived from stage 1's source: one before, one after; trigger UL-8) `[r4 B1]`, `MF_PROOF_LO`, `MF_MAX_FWD` | declarations only |
| R-26.6 | the kit's REPORT row lands UNROUTED (`fd_rows[].routed` false, `finder.c:964`). The host states, through `mf_preview(art, "R-26.6")` (kit_proof.md §7, `[r3rc M-B]`), that an art is a harness PREVIEW of that routing step and is never shipped; on such an art the kit decides as it will once the step routes | zero movers on every arm; `mf_preview` refused after the first define, twice, or for a step the kit does not name; no `options.def` row for it, so `mf_opts_check` refuses any `--memfn=` spelling of it; the row's G2 fixtures run in the kit's suite |

**Grain and exactness** `[r4 B1]`: one `ctx[]` entry per context ITEM (§4.1); pcrec
sends EXACT items only in R-26, so no entry carries an exactness field and the kit
treats every `ctx[]` entry as an equivalence.

**R-26.7, FILED (not in R-26's landing; trigger UL-b or UL-g)** `[r4 B1]`: a per-item
exactness fact, `EXACT` / `SUPERSET` with an UNSTATED zero refused on a CONTEXT
predicate, where a SUPERSET item is a necessary condition only (a filter, never a
proof: a REPORT site refuses it). Its customers are a wider lookbehind sent as a filter
on seeded DFA sites (`ctx_span.md` UL-b, kit_proof U4) and the producer as a
prefilter's context oracle (UL-g). Neither exists today, so the field is not asked for
(D77); the first customer files it as its own request.

**Readers the kit updates (K96, per field: class and `serves`/`uses`)**: `fields.def`
(one `MF_FIELD` row per new field, with `cl_*` classify functions in `gate.c`), every
arm's `[FLD_x] =` contract table (`ofsskip.c:753`, `pffind.c:364`, `precheck.c:362`,
`runcmp.c:553`, `vrun.c:470`, `generic.c:814`, `mismatch.c:247`, and `finder.c`'s
`[FLD_site_kind]` gate at `:205`), and `memfn/tests/g2/g2_gen.c`/`g2.h` (generation of the new
fields and the REPORT kind).

**Not asked:** any method. Which row serves REPORT and with which form is the kit's
(D157, D161 add. 6).

**Sequencing:** R-25 → R17-b′ B3b → R-26.1-R-26.5 at zero movers (Z1) → R-26.6 (Zk) →
pcrec's Z2 → B1, which routes the REPORT row together with pcrec's abi event (a kit byte
move is a pcrec abi event in the same commit).

**Sabotage ids:** pcrec-side S1130-S1150 PROPOSED (kit_proof.md §6.3; S1149 `[r4 B9]`, S1150 `[r4rc R2]`). Kit-side ids
on request: a form claiming an untested offset; an absent-SATISFIES candidate dropped;
an absent-FAILS candidate yielded; a proof bit set only by a SIMD row (C-PROOF); an
over-filter on an OPTIONAL position; an UNSTATED field accepted.

**Build go:** Frank, 2026-10-21 ("both you and kit please proceed"): this is the build go for [DD-11.5] part 1 / [KIT-VERIFY] U1 on both sides. Text is kit_proof.md rev 2.1 §4.3, filed verbatim. Staging per kit_proof.md §7: Z1 (R-26.1-R-26.5, zero movers) then Zk (R-26.6, REPORT row UNROUTED); main runs X0 meanwhile and builds Z2 on top of Zk; B1 (the one byte-moving event) waits for R17-b′ B4.

**Sabotage ids:** kit-side on request (main ledger next free S1221).

## R-27 (2026-10-21, pcrec manager) — the REPORT site's yield cost on sparse subjects: B1 is NO-GO until it is not slower than the default build

**Customer:** [KIT-VERIFY] U1 B1 (routing the REPORT row by default). **Evidence:** main's
`cover` timing, `docs/dev/lanes/covertime_report.md` RESULT (job `650-covertime-slot`, merge
735b91865): 8 cells x match/search_short/throughput x real/none/dense, 5 launches, answer gate
216/216, A/A max 0.017.

**Facts (COV/DEF, real / none / dense):**

| cell | throughput | search_short |
|---|---|---|
| lit-l8 | 9.91 / 10.46 / 0.289 | 3.86 / 6.26 / 0.332 |
| foobar | 7.49 / 7.81 / 0.319 | 3.98 / 5.21 / 0.318 |
| file-ext-order | 3.73 / 4.13 / 0.953 | 2.84 / 5.05 / 0.372 |
| cat-bounded | 1.35 / 1.21 / 0.407 | 2.03 / 2.49 / 0.342 |
| done-eol | 1.27 / 1.33 / 0.468 | 1.21 / 1.97 / 0.355 |
| year4 | 1.21 / 1.33 / 0.740 | 1.42 / 1.74 / 0.508 |
| hex8-bounded | 0.908 / 0.925 / 1.317 | 1.56 / 1.31 / 1.172 |
| word-digit | 0.681 / 0.679 / 0.709 | 0.818 / 0.735 / 0.580 |

`match` is NULL or within 7% everywhere. On lit-l8 throughput (none) the REPORT site spends about
0.62 ns/byte against the default build's about 0.06 ns/byte. The losses are largest where the
default build's site has a literal it searches for, and on the `none` class (no candidates at
all). The dense wins are real and wanted.

| item | what pcrec needs (facts) | landing bar |
|---|---|---|
| R-27.1 | on a REPORT site, the cost of scanning a subject region that holds NO candidate is not above the default build's cost on the same pattern and subject (the default build's site for these 8 cells is today's routed row) | main re-runs the 650 harness (`docs/design/kit_notes/kit_proof/measure/`) on the kit's delivery: no `real`/`none` throughput or search_short cell SLOWER beyond its floor, and the `dense` class not slower than today's COV numbers above. Zero answer changes (the harness's gate) |

**Not asked:** any method (D157). Which row or form serves the region with no candidate is the kit's.

**Sequencing:** B1 waits for R-27 and R17-b′ B4. pcrec's side (Z2) is merged and needs no change
for the re-run.

**Sabotage ids:** kit-side on request (main ledger next free S1331).

## R-28 (2026-10-22, pcrec manager) — the kit's compile-time stack frames: two ~36 KB frames are pcrec_compile's whole stack floor

**Facts (lane dd10, [DD-10], lane/dd10 1a7823bee, `docs/dev/lanes/dd10_report.md` §5; measured with a painted-stack probe, x86_64 gcc -O2):** `pcrec_compile` on the pattern `a` needs about 62 KB of C stack. Of that, `memfn/src/formhash.c` `pcrec_mf_form_hash` has a 36,368 B frame and `memfn/src/terms.c` `pcrec_mf_set_terms` a 36,256 B frame. After dd10, chains of 20k-40k elements sit at this ~62 KB floor. pcrec's stack budget on lane/dd10 (unmerged; its new limits section) is 768 KB at nesting depth 250. A 128 KB thread (musl's default) reaches 47 nested lookarounds or 123 plain groups, so the floor is about half of a small thread's stack before any pattern-dependent use.

| item | what pcrec needs (facts) | landing bar |
|---|---|---|
| R-28.1 | the kit's compile-time C stack use per call is bounded and small compared with a 128 KB thread (target: no single kit frame above 4 KB; the kit states its peak) | dd10's `tests/thread/run_compile_stack.sh` (in `test-stackdepth` once lane/dd10 merges) stays green; the `a` baseline drops by the frames removed; zero emitted-byte movers |

**Not asked:** any method (D157). **Sequencing:** none; any time. **Sabotage ids:** S1430-S1439 allocated to the kit (main ledger; S1400-S1429 went to D172 S2).

**Correction, revised (main, 2026-10-22):** the kit's delivery (lane/memfn-r28 @ 8b48b8ceb) reported that the two frames have no caller from src/, cli/ or lib/ and are off the live path. Lane dd10b's gdb trace on lane/dd10 shows `pcrec_mf_set_terms` IS live, reached transitively through kit code: emit_dfa -> cand_ask -> mf_ask -> find_facts -> set_terms. The painted cost depends on the pattern and the tree: `a` reads 61,616 B on lane/dd10 and `abc` 24,120 B; main's build reads 31,668 B on `a`. The compile stack is the MAX of this path and the nesting cost, not their sum. R-28's landing bar stands: no kit frame above 4 KB, and the live baseline should drop.

## R-29 (2026-10-22, pcrec manager) — the window site stated as spans, alternatives and frequencies; the decision and its text are the kit's


**Customer:** D172 (Frank, 2026-10-21: "pcrec states spans; the find-window and REPORT are the same
request; choices are table-driven"), and integration.md §14.9 items 2-3 / Q40 (RULED YES: the kit
decides adoption).

**Facts pcrec will state, for every FIND site of the family (PF, PF bounded, MLINE at both callers,
the VM hat seek, the offset-skip block, the pre-check's FUNC parts, Z2's cover site):**

| fact | meaning |
|---|---|
| spans | per span: a signed start offset from the candidate, one byte set per position, a contiguous required core (possibly empty), verify YES (every yielded candidate satisfies it) or NO (a true filter) |
| the core rule | at candidate c, a position d off the subject PASSES outside the core and FAILS inside it; on the subject the byte must be in the set |
| table offers | per position, where pcrec already emits a membership table for that set, its name |
| floor | SUBJECT, or an expression F; per non-core position the guard is three-way: off the subject passes, inside `[0, F)` is pcrec's edge (the candidate is not covered), else membership |
| alternatives | an UNORDERED set of one or two span lists, each a sound candidate definition alone, each with its ENTRY: PARKED (candidates where the parked machine leaves its start state) or RESEED (candidates from the walk; the machine is re-seeded at each) |
| frame (phase 2 only) | form/op/handoff/empty/use/body/decl_point/hooks, span range, whether it is the VM attempt's seek |
| frequencies | the analysis object's byte-rate and the measure set, as already passed on `mf_art_begin` |

**Producer obligations pcrec asserts:** a verify-NO core is a subset of the positions where absence
truly fails; each alternative is sound alone under its entry; R on a PARKED alternative holds only if
the matcher is re-seeded at the candidate; each walked offset is its own one-position span, the walked
spans listed in walk-index (ascending offset) order; the run R is stated as its positions (exact or
cube) and offsets, never a chosen member or stretch; the pinned run R (verify NO) is stated in the RESEED alternative, and in the
PARKED one only where an exact position of R is at offset 0, the filter is one byte and k0 = F0 =
{R's byte there} (a parked candidate is otherwise not a match start). Under the deny bits
`PCREC_NO_OFFSET_SKIP` or `PCREC_NO_RUN_PREFILTER`, pcrec does not state R at all.

pcrec stops stating `plan_hint`, `plan_pos`, `rank_*`, `ctx[]`, `absent`, `consumable`,
`consumable_len`, `exact_len`, `prefix_stated`, `span_class` BOUNDED/CONTEXT, `read_floor`, W0-W2,
`end_back`, per-term `need`, `consumer` and REPORT's kind meaning.

**What pcrec needs back:** (phase 1, no text) the chosen alternative, the stop (offset and set), the
positions the plan tests, whether the pinned run is compared whole, the run's member and stretch where
R is stated, and a RE-SEED bit (whether the plan needs the matcher re-seeded at each candidate);
(phase 2) the C text in the stated frame and the proof class as today. pcrec's NEXT rows and the
`DFA_PREFILTER`, `_OFFSETS` and `REQ_RUN` `@idx` stamps read the phase-1 reply (window_site.md §3.4's
table); the reply is the only owner of the pinned run member and its stretch.

**The kit retires `[rev3 rR7]`:** RPT, `kit_report_exact`, `SF_PROOF_EXACT`, `FF_PROOF`, D2, ofsskip
and pffind as arms (folded), and every reader of the fields above in ofsskip.c, precheck.c and vrun.c.

**Landing bar** (window_site.md §5): one branch of six commits, one landing; zero movers on every
emit_sweep arm, stamps included; the findings mover manifests unchanged; reach floors met; every deny
keeps its identity, the `memfn` floor stays 12; one `MF_SITE_ABI` (and `MF_CLASS_V`) event, numbered at
landing; the derived sabotage list green.

**Not asked:** any method. How the kit picks, plans, finds or resumes is the kit's (D157).

**Sequencing:** after B4′; S3 (REPORT routed, D-hors) follows as its own byte-moving event, judged on
the scalar layer against the default build with every slower cell named and capped (window_site.md §6),
the SIMD-on layer reported beside it. Users WILL see about 1.53x slower on all-hex dense bulk input
(D-hors routes hex8 to HRS), accepted for the 2-6x wins on real and no-hit text.

**Sabotage ids:** kit-side S1400-S1429 (30 ids, ALLOCATED by main to D172 S2; dd10 holds S1336-S1345,
S1386-S1393 are taken, R-28 holds S1430-S1439); pcrec-side
from main's ledger above the highest id on main and in worktrees at filing. The Z2 cover rows that exist are S1130-S1141, S1144,
S1148 and S1149; S1257-S1290 does not exist.

**Filing note (main, 2026-10-22):** text verbatim from window_site.md rev 3.2, Appendix A (lane/memfn-ws @ b5603b3c0). Main agreed with rev 3.1 plus seven notes, which are folded into 3.2. Frank's build go is conditional on that agreement (D172 addendum). **Ruling on §9's new question (the readers of `ReqRun.idx`):** AGREE with the kit's leaning. Where a family site states R, `REQ_BYTE` via `pcrec_req_pick`, the `[OPT-REQPOS]` comment, `req_set_leads_own` and the pick shadow take the reply's member at commit 6. The truncation window, and artifacts where no site states R, keep pcrec's index. CONDITIONS: (a) ONE pcrec function resolves the member (reply if stated, else pcrec's index), and every reader calls it, with no per-reader branch; (b) commit 6's zero-mover sweep covers these readers' stamps.

## R-30 (2026-10-29, pcrec manager) — the required-run ask at a VM re-find site: the window and the whole run are asked together, and the window answer is not needed when the whole run is the landmark

**Customer:** [REQRUN-VM] (lane reqvm1m, landed 2026-10-29; docs/dev/lanes/reqvm1_report.md, Deviations item 2).

**Facts (what pcrec's site asks).** On a VM-only artifact whose landmark is the necessary run's whole occurrence (bench case 7, `url-tld-fix`), each re-find in the attempt loop calls both `rx_reqrun` (the window ask) and `rx_reqrun_whole` (the whole-run ask). pcrec's site uses only the whole-run answer as the landmark; the window answer is not read in that case. pcrec does not choose between the two asks: which ask the site makes is the kit's PRES decision.

**Measured.** Case 7 on the acc-main build, instructions:u: main 3,295,070,119, lane 1,304,903,257 (x2.53); the subtri twin 7a is 922.7M. The report attributes most of the 1,304.9M vs 922.7M gap to the second ask (not separately measured).

**What pcrec needs.** At a re-find site whose landmark is the whole run, a single ask of the run, with the cost of the unused window ask gone.

**Not asked:** any method (D157).

**Sabotage ids:** none requested.

## R-31 (2026-11-02, pcrec manager) — a pre-registered cell for the vrun SIMD bench run: the two-byte window of `[\xc2-\xdf](?![\x80-\xbf])`

**Customer:** [COVER-PRICE-WITNESS] (filed 2026-11-02 from bench O-117), and the official SIMD verdict run (docs/design/memfn/vrun_bench_request.md).

**Facts (what pcrec's site states).** Bench pattern `utf8-lead-no-cont`, `[\xc2-\xdf](?![\x80-\xbf])`: a two-byte window, first byte in
the set C2-DF, second byte NOT in the set 80-BF. Since abi 92 (S3) this site is routed to `cover`.

**Measured (bench O-117, ryzen7700x, scalar default layer, cb32eda28 vs 614d45eb3).** x1.95 slower on 19 of 19 large subjects
(0.192 -> 0.375 ns/B), x1.20 slower on short subjects, against the earlier byte-class-bounded scan. On valid non-ASCII text nearly
every lead byte is followed by a continuation byte, so candidates on the first byte are frequent and almost all are rejected.

**What pcrec needs.** (1) This site as a pre-registered cell in the vrun SIMD verdict run, on both layers (scalar default and SIMD-on), so the
priced choice for this window shape is known per layer. The owner's framing (2026-11-02): the choice is not "cover or not"; it depends on
whether SIMD is in use. (2) If the kit has no SIMD form for a two-byte window of two sets, say so in the pre-registration; the cell then
records the gap.

**Not asked:** any method (D157); whether this window shape gets a SIMD form at all is the kit's.

**Sabotage ids:** none requested.

## R-32 (2026-11-02, pcrec manager) — re-aim sabotage row S526: its catch is a compile failure that the mech scorer now counts as ANOMALY

**Customer:** the mech sabotage battery (D177 full suite); 780-kit-r30b2-mech-b, 2026-11-02.

**Facts.** S526's designed catch is a static-assert compile failure. Since main's 7047b69e4 the mech scorer scores a
compile failure as ANOMALY, not DETECTED, so S526 reads ANOMALY on every run (pre-existing, not R-30's).

**What pcrec needs.** S526 reads DETECTED again under the current scorer: its sabotage caught by a check that observes
behaviour, or by whatever detection the kit judges right for that row. One queued mech row proves it.

**Not asked:** which check (D157).

**Sabotage ids:** none new; S526 keeps its id.

## R-33 (2026-11-02, pcrec manager) — a cheap simulation of the inner-first "find the span" pick over the corpus, as an example for discussion

**Customer:** the owner (2026-11-02): "I want to mechanically test this somehow ... Build the process on the cheap in script or something and have it return the answers. Not a prescription but an example for discussion." Context: D186 (TRIAL), units_inventory.md, the kit's inner-first ordering (facts, candidate positions, per-candidate method/verify/resume by local rows, the position picked LAST on a fact-derived key: mass x streams + verify per hit).

**What pcrec needs.** A throwaway script (a study, not product code; nothing under src/ or memfn/src/ changes) that, for every search site the kit decides over the corpus (the .rxt corpus plus the bench pattern set and job 588's sample), returns:
1. TODAY's answer as compiled: the site, its stop position and set, the method rendered, the row that decided it.
2. The SIMULATED answer: the candidate positions with their score inputs, and the winner.
3. A summary: how many sites agree and how many differ, by site kind, with every differing site listed (pattern, today vs simulated, the score gap).
4. A cross-check against timings ALREADY ON FILE, with no new timing: job 588's cells, the rule-list pilot's per-site arms, and the bench ledgers where they cover a site. Do the simulation's disagreements line up with the measured losses (smp20 first)? Does it pick something measured slower anywhere?

**Constraints.** Facts come from the compiler's existing outputs or trace builds; where a fact is not observable without code, say so and approximate it, labelled. A sweep of more than 50 compiles goes through the box queue (light, not timing). Findings only; no build go is implied.

**Not asked:** the design itself (it follows, then a critic round), any re-pin, any choice of method (D157).

## R-34 (2026-11-03, pcrec manager) — the G2 reach-control generator `gen_plain_lib` segfaulted on CI under the fixed seed

**Customer:** CI on main (`test-memfn-g2`, every push); run 41672319112, job test (1/3), at 76ce9d02a (a journal-only
commit whose parent 761521515, identical code, was green).

**Facts.** In `memfn/tests/run_g2.sh` section 4 (reach-control), `"$ctl/gen_plain_lib" "$ctl/out" --seed "$seed"` died
with SIGSEGV and check (d) failed: "control program did not build or run". The seed was the fixed default (20261005),
so the crash is not seed-dependent: an intermittent fault in the same input. Every earlier G2 family passed in that run.
Log excerpt: /var/tmp/pcrec-pcrec/scratch/ci76tri/j.log around L2560-2582. The failed job was re-run 12:20.

**What pcrec needs.** `test-memfn-g2` does not crash intermittently: the control generator runs to completion on every
run, with the cause named. Not a unit-1f gate.

**Not asked:** the fix's shape (D157).

**Sabotage ids:** none.

## R-35 (2026-11-06, pcrec manager) — span_pick stages 2-3: Frank's GO, the noise channel, unit 3.0, row 1

**Customer:** the span_pick plan ([MEASURE-SET]; docs/design/memfn/span_pick.md §Staging and §Cost cards). Frank gave the
GO for stages 2-3 on 2026-11-06 (plan 80341284e). span_pick.md §Cost cards says stage 2 owes "a kit request (main's)"
for the noise channel (rev3 C4); this is that request.

**What pcrec needs.**
1. **Stage 2:**
   - the zen4-grid3 cost cards for the find/scan units span_pick prices (memchr, memchr-back, PAIR, walk, verify,
     enter; each form the kit offers, scalar and SIMD; further methods later);
   - each measured value carries its noise, readable by pcrec through `mf_measure` (an MF abi event, with the
     measure_sets §4.1 and match_api spec hunks in the same change), derived noise by quadrature, noise inside
     `values_digest` (a digest-version event), the coverage factor, and the step-0 gate.
   - Stage 2 adds no reader, moves no emitted byte, and leaves DEFAULTS unchanged.
2. **Unit 3.0:** byte-identical; the plan takes the frame.
3. **Row 1:** the first priced departure. It flips DEFAULTS to zen4-grid3 and is judged against the 0.981 pilot baseline
   (memory pcrec-pilot-is-pricing-baseline). Its flip needs its own landing verdict from main.

**Ruled (main, 2026-11-06):**
- (a) The pcrec-side facts unit 3.0 needs (form, handoff and site_kind stated per frame at phase 1) travel in the kit's
  same-commit package. They state FACTS only, never the kit's method (D157). Main reviews those pcrec hunks, and the
  unit's code round covers both sides.
- (b) The card timing runs are quiet-gated: each needs a box window main clears with Frank, never in 20:00-01:00 and
  never beside another timing run. Ask main for a window when the cards are ready to run.

**Concurrency:** two pcrec build lanes run alongside on main: variable lookbehind stage 1, then the alternation normal
form, stages 1/2p/2b. Both move emitted bytes, so whoever lands later re-baselines identity against the new main.
Heavy runs go through boxqueue.

**Ruled later (main, 2026-11-06):**
- (c) DEFAULTS at stage 2 is (B): it flips to zen4-grid3 when the set lands (unit S2e). This moves zero bytes, because no row reads a set until row 1. It amends item 1's "DEFAULTS unchanged"; the kit's C6 and the measure_sets §3.6 hunk travel with S2e. D166 add. 2 ("the latest committed set is the default") stands.
- (d) EMBED: the libpcrec embed OMITS the per-launch `cells` section. The committed set.tsv keeps the cells for the recompute and --measures=FILE. The set's identity (values_digest) and --list-measurements must say the embed is cell-less, and nothing that reads the embed may need them.
- (e) POLICY: z, the gate default and MATERIAL are POLICY, not measured costs, so they live in one kit policy table outside the sets. Main reads D176 Q3's migration as being about measured COSTS only. HORS_MIN is deleted (Q2) and MAX_SET is pcrec's own fact, so both leave [KIT-POLICY-TABLE]. Each policy constant is labelled as policy with its reason (memory pcrec-suspect-tuning-constants).

**Not asked:** the method or shape of any card, gate or noise derivation (D157).

**Sabotage ids:** the kit takes its own from the top of the free range and records them in its first commit (three lanes
are allocating).

## R-36 (2026-11-07, pcrec manager) — target seam unit K0: the target table in the kit (Frank's [XARCH-DEV] build GO)

- GO: Frank 2026-11-07, "this should be next (at least in parallel) to unblock kit". Design: docs/design/memfn/target_seam.md rev 1 + docs/design/memfn/target_seam_units.md rev 1 (§6 = manager rulings at merge).
- Frank's direction (R3/R4): pcrec carries NO CPU knowledge; targets are OPAQUE TOKENS to pcrec. The kit owns the target table and answers per token; pcrec asks the kit to parse each target/family token AT OPTION PARSE (valid + canonical, or the kit's named refusal; the diagnostic text is the kit's).
- Ask: build unit K0 as units.md's K0 row states (tokens, families + default lists + host default, per-token facts and text, the parse/default/portable/region/guard entries; the CPU predicate text may land later for U4). Your choices of method are yours (D157); the table check's control is a LANE CHOICE for you to adopt or refuse (units.md §5). `sahf` belongs in x86-64-v3's features (R2). Reference evidence: commit 171bdb343 (rev 0's withdrawn U1, pcrec-side, green before revert).
- Not in K0: the dispatch step (x86-64-v3 into the default list) waits for a bench speed verdict. Kit edits are emitter-shaped and ride [IR-FORM] member (4); no kit split.
- Deliver: a kit branch for merge review; the replacement D146 addendum (drafted in units.md) is filed by main with K0's landing. pcrec's P1 starts against K0's entries.

## R-37 (2026-11-08, pcrec manager) — target seam unit U2: the kit's levels admitted by target facts (lands WITH pcrec's U3, one abi event)

- GO: Frank 2026-11-07 ([XARCH-DEV] build GO, as R-36). Design: docs/design/memfn/target_seam_units.md rev 1 §2 row U2 (and §6 rulings). K0 landed d9df92c0d; pcrec's P1 landed bfecd6143 (the art's token is now parsed and held; `-fmemfn-simd[=TOKEN,..]`, one member per list).
- Ask: build unit U2 as the U2 row states (levels admitted by `family && needs ⊆ features` against the art's token; level blocks lose their CPU `#if`s; the selector is one call to the top admitted rung or the body; the portable-only policy readers retire on the kit side). Method is yours (D157).
- Landing: U2 moves bytes only under `-fmemfn-simd` and must land in ONE merge with pcrec's U3 (pcrec passes the art's token across the seam, places your family guard and region text, `<PREFIX>_TARGETS` on every artifact). Deliver U2 as a kit branch; tell main what U3 must read from you (entry names, the token field on the site/art) so main's U3 lane builds against it; main runs the joint landing and the abi re-pin.
- Not in U2: multi-member lists (U4), the dispatch step (x86-64-v3 into the default list; waits for a bench verdict).

## R-38 (2026-11-09, pcrec manager) — span_arms L2/L3: the necessary run reaches outside the match

- GO: Frank 2026-11-09 ("Go on build", span arms E1/R1/E2/L1/L3; L2 after this delivery plus one readiness critic). Design: docs/design/span_arms.md rev 2.2, §5.2 TOP, §5.4 A1-A3/A13, §8.2, AS AMENDED by the owner's rulings §12a (2026-11-08) and §12b (2026-11-09). Where §8.2's text and §12a differ, §12a wins; the points below already apply it. Method, field names and the number of `MF_SITE_ABI` events are yours (D157).
- Part A (gates L2 and L3): the run as ONE uncut span, positions outside the match included.
  - FACT. pcrec's necessary run may now include positions that every SUCCESSFUL ATTEMPT holds but the match does not consume: after the consumed end (a positive lookahead's bytes, L2: `bar(?=baz)` -> `barbaz`) or before the attempt start (a positive lookbehind's, L3: `(?<=foo)bar` -> `foobar`).
  - FACT. The seam stays D172's LIST of span statements (other spans, e.g. window and presence spans, are unchanged and still listed). The necessary run is ONE entry of that list: pcrec states the WHOLE run ONCE, as one contiguous span: per position its byte set, at signed offsets from the attempt start (`omin`/`maxoff`, `head_max`, the verify flag as today, D172/D187). pcrec never cuts it to a window and never splits it into several spans; any length limit is your own priced choice (`PCREC_MAX_REQ_RUN_EMIT` stops shaping what you see).
  - FACT. Nothing about consumption crosses the seam (Frank 2026-11-08: "why does kit need the byte consumed?"). Which positions the match consumes is pcrec's own fact, read only by pcrec's readers (`<PREFIX>_REQ_BYTE`, the reported bounds).
  - OWNERSHIP. The scan position and the verify extent are ONE decision, yours, over any run position (Frank 2026-11-08: "the scan bytes should come from any span position"). pcrec stops computing its own pick and reads your reply wherever it shows the run (`--emit-facts`, `<PREFIX>_REQ_RUN`'s `@idx`); today's agreement check between the two picks (`req_run_member`, and the presence-side `pres_layout_check`) retires. pcrec needs the reply at fact-derivation time, before a site exists; which entry serves that is yours.
  - WHAT pcrec DOES WITH THE REPLY (use, not method). When the run is exact over the whole attempt and your reply says you verified all of it, pcrec reports the hit as the match without its own finish (D187 add. 1's earned skip), turning the attempt position into the match bounds from offsets it already holds. So pcrec needs to read, as a fact back, HOW FAR you verified. (This is also the fact [MATCH-KNOWN]'s prefix-skip member would read later; no build of that here.)
- Part B (gates L3): a negative presence `omin` and a signed `head_max`.
  - FACT. On a lookbehind run the smallest occurrence offset is NEGATIVE: an occurrence may begin up to `-omin` bytes before the attempt start (`memfn.h` refuses this today). The origin of `omin` and `head_max` is the ATTEMPT start (`search_from` at entry, the scan or attempt position at re-entry). pcrec relies on the reply's occurrence being the least at or after `max(0, origin + omin)`, at entry and at re-entry (offset 0 of the subject is the clamp).
  - FACT. `head_max` (K) may be negative or zero with `omin < 0`: the landmark then begins up to `-K` bytes before the match start; a landmark at or before the match start costs no step back, so pcrec's margin reads `max(K, 0)`, and your twin admission (which reads `head_max` unsigned today) is compared with it by `req_pick_shadow`'s `landmark` record. `head_max`'s none state stays yours; pcrec adds a stated/none bit for K on its side only.
  - BOUND. pcrec caps the step back at the pattern's declared lookbehind length in bytes (owner-agreed 2026-11-09). If you bound a negative `omin` yourself, say the bound; pcrec reads the smaller.
- Deliver: a kit branch for merge review, plus what pcrec must read from the reply (fields, entry) so L2/L3 build against it. Parts A and B may land together or A first; say which.

### R-38 Part C (2026-11-09, pcrec manager; owner-ruled 2026-11-09; UNSCHEDULED, rides with whichever unit builds the earned skip, plan row [EARNED-SKIP])
- FACT. Per necessary run, pcrec states a LIST OF PROOF RANGES [lo, hi): spans of run positions whose byte sets, TAKEN TOGETHER, admit exactly the bytes a successful attempt has there and no others (exactness is a property of a range, never of one position: `ab|cd` gives `[ac][bd]`, each set exact alone, the pair admitting `ad`). A list, because a later exact range can follow a gap (utf8 `abc[α-ω]defg`: `abc` and `defg`); one range is the common case; an empty list means no proof is asked. FORMAT is the sheet's choice (owner 2026-11-09: a proof bit per position carries the same information): ranges or a per-position bit, where each maximal run of marked positions is exact as a whole. pcrec marks only positions whose proof it uses, so `ab|cd` (hull `[ac][bd]`, not exact as a pair, and no single position's proof skips anything) marks none.
- RULE (owner). pcrec sends a range ONLY if it will use that range's proof to skip engine work. A range in the list is a promise pcrec relies on: the kit must report, per sent range, whether it verified that range completely. Positions outside every range are filters only: verify them as much as you like (more verification in the loop beats failing in the engine), but you are never obliged to prove them and pcrec reads nothing from them.
- WHY (use, not method): a completely verified set of ranges, plus pcrec's own handling of the gaps, lets pcrec report the match without its engine (review r2 r38s F1 preconditions: outputs determined, no capture inside, no \K). Sending ranges pcrec does not use would cost the kit proof work that buys nothing.
- Not part of K38-1/K38-2; no sheet change now. File your answer when the skip's unit is scheduled.

### R-38 Part D (2026-11-09, pcrec manager; UNSCHEDULED, rides with [RUN-POS-SET] stage 3)
- FACT. pcrec will state run positions WIDER than two members (today it cuts the run there), each as its byte set. Example: utf8 `[α-ω]foo` gives a run of `[\xCE\xCF]`, a 64-member continuation-byte set, then `foo`, where today the run is cut at the continuation byte.
- No per-position exact/superset mark: which positions prove anything is said only by Part C's ranges.
- What to scan and how wide a set you can scan is yours (owner, 2026-11-09: the kit can have techniques for classes wider than two); pcrec no longer limits positions to what it believes is scannable.
- Not part of K38-1/K38-2; no sheet change now. File your answer when [RUN-POS-SET] stage 3 is scheduled.

### R-38 Part D, SCHEDULED (2026-11-12, pcrec manager; set S2; GO Frank 2026-11-11)
- FACT. pcrec's necessary run (the run presence span, and R inside the
  window site's PARKED/RESEED statements) will carry positions of ANY
  byte set of 1 to 128 members (today: one member or a two-member
  cube). A position with more than 128 members ends the run on pcrec's
  side. Correction to the filed example: utf8 `[α-ω]foo` states
  `{CE,CF}`, then the 25-member set `{80-89, B1-BF}` (its cube hull
  has 64 members), then `foo`.
- FACT. A position may be a SUPERSET of what the matches hold there,
  jointly with its neighbours: every successful attempt's byte at
  offset j lies in set j, but not every combination of members occurs
  (`cat|dog` states `{c,d}{a,o}{t,g}`). No per-position exactness mark
  (Part C's ranges, when scheduled).
- FACT. The new runs reach patterns in every encoding, not only utf8
  folds: `\d{3}-\d{4}` (eight positions, ten-member digit sets, byte
  encoding), `[0-9a-f]{8}-[0-9a-f]{4}`, `[a-z]{8}` (a run where none
  was stated before), `\w+@example\.com` (a 63-member position joins).
  Witness list: docs/design/run_pos_set_stage3_readiness.md §3.
- FACT. pcrec reads your run reply (`mf_class.run`) at every reader, as
  since K38-2, for every run it states; pcrec states such runs on every
  site where it states a run today and needs a reply (or your stated
  decline) for each; a refused site fails the compile.
- Read on your K38-2 tip, for you to confirm (your text, not a method):
  the derived run part renders through one RUN term `(T, K)` and is
  refused otherwise (window.c `wf_parts_prepare`); R is recognized by
  its shape, one member or a cube per position (window.c `run_shaped`);
  runcmp reads `(T, K)`. Which of these move, and whether that is an
  `MF_SITE_ABI` event, is yours.
- Deliver: a kit branch built on main after K38-2, for one landing with
  pcrec's stage 3 (one pcrec abi event). Say what pcrec must read from
  any new reply field.

## R-39 (2026-11-11, pcrec manager) — a shard selector for the g2 test run ([CLOUD-SUITE])
- GO: Frank 2026-11-11 ("Have kit split it."), under [CLOUD-SUITE] (cloud-sharded `make test`, target ~10 min wall per run).
- FACT. `make test-memfn-g2` (`memfn/tests/run_g2.sh --quick`, G2_ROW_FLOORS=tests/memfn/row_floors.tsv) is the longest single section of `make test` on a 4-core runner: 1,212 s, measured over 3 green CI runs (lane cloudb, `tests/ci/cloud_plan.py`). Every other section is at or under ~10 min (`test-corpus` 609 s). One section cannot be split across runners, so it sets the floor: a 16-shard cloud run ends at ~21 min instead of ~10.
- ASK. Give `run_g2.sh` a selector that runs part K of N of its work (any unit you choose: rows, patterns, cells), with three properties: (1) the N parts together run EXACTLY the work the unsplit run does, each unit once (a check that says so, the population counted); (2) every per-part verdict is the same shape the unsplit run prints, and the floors in `row_floors.tsv` still hold over the whole (if a floor is a COUNT over the population, say how a split run proves it: per part, or summed by pcrec's gather); (3) parts are roughly equal in runner time.
- pcrec's side (ours, not yours): a `make test-memfn-g2` spelling that passes the selector, and its rows in `tests/ci/cloud_kinds.tsv` / the shard plan. Say the selector's spelling and how a part reports.
- Deliver: a kit branch for merge review. Not timing-sensitive; your non-timing gates queue as usual.

## R-41 (2026-11-12, pcrec manager) — a declared "unbounded" head_max (TH-5), in S2
- GO: rides S2 (R-38 Part D, Frank's go 2026-11-11) as a Part D unit; kit agreed 2026-11-12 ("(c) NOW, (b) in S2").
- FACT. [REQ-PAST-LAST] (lane/rpfix) states sites whose handoff K is unbounded as ASSIGN with head_max = PCREC_W_UNBOUNDED = 2^40 (1099511627776); main declined them (ON_MISS, head_max 0). memfn.h declares head_max as "the handoff's K where the site ASSIGNs, else 0": 2^40 is undeclared on the seam (review 2026-11-12-r2-reqpast TH-5).
- INTERIM (in reqpast's landing, kit OK 2026-11-12): C10 `(a+)+zq` re-pins to 1099511627776; safe because presence.c's admission computes k*h in u64 (no overflow, h <= 1e6) and declines it as far, except h == 0 (a never-hit landmark, harmless).
- ASK. Declare a named head_max value meaning "unbounded" (equal to PCREC_W_UNBOUNDED), an explicit admission branch that declines it (h == 0 included), and a G2 case; an MF_SITE_ABI meaning event in S2's single landing. pcrec's side: state that name (no number) where it states head_max.

## R-42 (2026-11-14, pcrec manager) — size of the wide run verify (post-S2, unscheduled)
- GO: none needed to record; NOT scheduled (post-S2 owed list; close-before-start). Size only: no answer or speed claim.
- FACT (reported by s2tri's helper h3 on lane/s2land 692e5f431, not re-measured by main): with set-form runs (PCREC_MAX_REQ_RUN_POS_SET 128), the run verify your `run-verify-wide` row renders (`rx_reqrun__body`) spells each set position as a chain of byte comparisons of about 350 characters; on test-island's 24-word island witness (W_ISLSIZE) it added about 2.8 KB of emitted C. Size feeds the limits.md §8.4 size ladder, which now drops the handoff on that witness before the islands ([FIT-RUNG-ORDER], filed).
- ASK: (1) confirm or correct the fact on main 4ed2d6d92+ (pattern, bytes); (2) say whether a smaller rendering is available to you for wide positions, and its cost to run time (your choice of form; facts only from us). Trigger to build: a measured size-ladder loss caused by this text (a [FIT-RUNG-ORDER] census), or your own judgement that it is free.
- Deliver: a reply in responses.md; any build is a later kit branch for merge review.

## R-43 (2026-11-14, pcrec manager) — D3's pcrec-artifact floor and the run-verify-wide reach re-measure (S2 close)
- GO: S2 owed item (part_d §9 item 9, §5.1 D3); rides the S2-close set.
- FACT. The arms sweep on main 370aab9fe (`emit_sweep.py --arms start`, box batch b202611140752593761835, GREEN) measured the `--memfn=no-run-verify-wide` DIFFER cells: byte c-default 58, byte c-vm 117, utf8 c-default 99, utf8 c-vm 181 (stamp 16/43/26/48). pcrec re-pins its provisional floors (1) to these values on lane/s2arms (74103cf53, merging after its cloud axes). The full per-arm table: /var/tmp/pcrec-pcrec/scratch/s2arms/arms_370aab9fe.tsv. No pcrec-artifact D3 literal exists on either branch today (only `memfn/tests/run_g2_pres.sh` `FLOOR_D3`, the G2-fed one).
- ASK. (1) The D3 pcrec-artifact floor: a census over the corpus artifacts that must reach at least the run-verify-wide DIFFER cell, raised from 0 to a measured value (your collector, your form). (2) Your OWED run-verify-wide reach re-measure, against the table above.
- Deliver: a kit branch for merge review; non-timing gates queue as usual.

## R-40 (2026-11-15, pcrec manager) — the minimum useful bytes after a search site's candidate (S1 leftover; build on trigger)
- GO: filing only; the kit-side BUILD waits on its trigger (D77): short subjects where the minimum match width W is a sizeable share of the subject, or a find-all whose final failing search dominates. Drafted in docs/dev/lanes/minw_report.md part B (lane minw, S1).
- FACT. Per FIND and pre-check site pcrec can state `k`: no candidate c with n - c < k can lead to a match (the consumer treats it as a miss); a PROVEN lower bound, k >= the bytes the site's own terms read, 0 = states nothing more. k per site kind (W = the owning route's proven minimum match width): PF k = max(W, 1 + holdback); OFS k = W; MLINE k = W; LMHIT k = 1 + the suffix's minimum width after the landmark; PRE/SETREST k = max(len(R), W - maxoff(R)) (len(R) where maxoff is unbounded); cover = its own width (nothing new). In-match ADVANCE sites, N7 and VMRUN are not part of this request.
- WHERE (proposal, your call on form): a new frame fact on the window site and on the pre-check's FUNC parts, appended last (an MF_SITE_ABI event), 64-bit wide (pcrec's width ceiling 2^40), an unstated value refused where read; stated on every FIND and pre-check site, 0 included. Not `end_back`, not a span position. D11's holdback stays as stated; where both apply the larger bound holds. How the kit honours it is the kit's; a site that ignores it stays correct.
- WHY. Frank 2026-11-10: the kit's find window does not get the minimum required bytes (e.g. `abc[0-9]+xyz`'s skip searches to n - pos - 1). pcrec's own loops stop at W since lane minw (tuning.md §2.55).
- ASK now: (1) a reply in responses.md: is the fact usable as stated, and in what form you would take it; (2) no build until the trigger fires.

## R-44 (2026-11-15, pcrec manager) — the D3 floor script has no caller (review FLOORS-4)
- GO: the kit may take it as lane/memfn-d3wire after its mfind/slotx landing. Not timing-sensitive; non-timing gates queue as usual.
- FACT. The D3 floor script (docs/dev/lanes/r33_sim/runpart_floor.py; the kit was its author, R-43) has no caller in the Makefile, tests/, scripts/ or CI (review docs/dev/reviews/2026-11-15-r1-posts2.md, FLOORS-4). Its CENSUS_FLOOR and MOVERS values are hand literals, so a census regression stays green until someone runs it by hand. part_d.md D3 says "ARMED at the joint landing".
- ASK. Either the floor is read by a gate, or the script is retired (recorded as a manual census tool if kept that way). Which of the two, and how, is the kit's call.
- Deliver: a kit branch for merge review.

## R-45 (2026-11-15, pcrec manager) — window spans of up to 4095 positions ([COVER-CAP] stage 2)
- GO: the owner's build go covers stage 2 ("Go on all stages", Frank 2026-11-15). pcrec's stage-2 design (docs/design/kit_notes/cover_cap.md §11, rev 5.2) passed its critic round (r13) and a readiness re-check (r15, docs/dev/reviews/2026-11-15-r15-covs2e.md); the owner ruled the reading of the width limit (D198 addendum 1, "route-or-stretch: agree"). Your reply's form comes before any build; one joint landing with pcrec's stage 2.
- FACT (statement). pcrec states one REPORT window site per cover: span 0 of `k` exact positions, `1 <= k <= 4095` (4095 = pcrec's anchored-machine ceiling, 4096 states, less one), with a context position at -1 and at `k` where they constrain. Today the statement stops at 32 positions. Nothing about repeats, runs or forms is stated: repeated sets are visible in the sets passed.
- FACT (the three bounds pcrec relies on). Today pcrec admits a cover only where all three of your bounds hold: `k <= MF_WSPAN_POS` (positions per span), `k + 1 <= MF_WREACH` (the after-context span sits at offset `k`), `k < MF_MAX_FWD` (offset `k` is inside the proof range). For `k` = 4095 that is: positions per span >= 4095, reach >= 4096, proof range forward >= 4096. pcrec will assert its ceiling against all three at its build time (a `_Static_assert`). pcrec checks every window statement against your bounds BY NAME in one function with no site kind (`window_bounds_check`, `src/gen/memfn_sites.c`, two callers: the site path and the part path); every non-cover window site states at most 32 positions and reach 64 today.
- FACT (how pcrec reads the proof). pcrec compares the reply's WHOLE counted proof range with its statement: the stated set at each of offsets 0..k-1, the stated context at -1 and `k`, and "nothing proven" (all 256 bytes) at every other offset, every offset past `k` included. A reply whose range ends before offset `k` is a pcrec internal error. The comparison reads membership only (`mf_class.proven`'s own definition): a text that needs a byte to exist past `k` without testing its value is invisible to it, and pcrec's answer checks against libpcre2 (subjects ending exactly at the match end) are what see it.
- FACT (how pcrec holds the reply). `sizeof(mf_class)` is 2,932 B today, of which `proven[]` is 41 offsets x 32 B = 1,312 B; `sizeof(mf_result)` is 3,000 B (gcc 15.2 x86-64). At 4,104 offsets (4096 - (-8)) `proven[]` alone would be 131,328 B (the class about 132,948 B). pcrec holds `mf_class` BY VALUE in its cover record, in `mf_result`, and on the C stack in 8 places (one local and 7 `CandScan` locals in `src/gen/emit_dfa.c`; a ninth holder, `CandAsked`, exists only in pcrec's trace build); and in its compile ARENA, one class (or one `mf_result` holding one) per class ask or define at 16 allocation sites, per compile attempt. pcrec's compile C stack budget is 442,368 B (`PCREC_COMPILE_STACK_BUDGET`).
- FACT (coupling). `MF_MAX_SPAN_POS` and `MF_WMAX_SPAN` are both defined as `MF_MAX_TERM`. pcrec reads `MF_MAX_TERM` at three sites of its own (the VM stride assertion, the term-count bound, the ADVANCE stride bound) and `MF_WMAX_SPAN` at one (spans per alternative, in `window_bounds_check`); `mf_walt.nspan` and `mf_pred.nterm` are `uint8_t`. pcrec's own checks pin the coupling and the proof range: `tests/memfn/proof_meta.h` (`PM_NPROOF 41`, asserted equal to `MF_MAX_FWD - MF_PROOF_LO`), `tests/memfn/form_checks.py` (parses `#define MF_MAX_TERM <number>`), and mech row S526 (lowers `MF_MAX_TERM` 32 -> 31 and expects the build refused through `MF_WSPAN_POS`).
- FACT (population, census of 11,738 compiles, both encodings, before pcrec's stage 1). 1,852 compiles took the cover; almost all are short. Beyond 32 today: `k` = 36 (two uuid shapes), 40, 49, 60, 500, 1000, mostly runs of one byte class; the bench's are `lit-l40` and two uuid shapes. pcrec states no span longer than its width limit (ruled by the owner as a limit on the route, with a cliff: such a pattern runs pcrec's engine route). The limit has a built-in default (32 until pcrec's stage-2 timing sets it, before the joint landing) and a per-compile option up to 4095 (`--window-search-width=N`, `pcrec_options.window_search_width`).
- FACT (cost). Stage 1: `[0-9a-f]{24}` -> `{32}` cover, `.text` 1,752 -> 1,960 B (+208, about 26 per position; gcc 15.2 `-O2 -std=gnu11 -c` on `pcrec -p rx --features all` output, `size -A`), emitted C 17,710 -> 18,918 B (about 151 per position; linear, about 630 KB at 4095, UNMEASURED). pcrec refuses an artifact above 1,000,000 emitted C bytes (`PCREC_MAX_EMIT_BYTES`; a warning at 250,000); on a DFA artifact a size-cap refusal does not fail the compile: pcrec's size-cap ladder drops the anchored machine the cover reads and emits the engine route (`<PREFIX>_ENGINE_SEL "size-cap-retry"`), so a cover whose text exceeds the cap is lost silently. pcrec's stage-2 build records, per legal width, whether the cover survives the cap, and reports a width that does not to you. Review r9 EMITTED-2: `dig-exact-32` on (31 digits + `g`) repeated, instructions:u 230.7 M (engine route) vs 1,534.8 M (cover), x6.65; +14 % on `z`*n. The statement gives every position's set.
- OWNER DIRECTION (Frank 2026-11-15 14:35, verbatim; HIS direction to the kit, amending D198 (e) for this request, D198 addendum 1 (3)): "we have a performance dial for pcrec. it could include some options for the kit. Also, I would default to sub span loops (excepting the measured head inline ) then measure if inline was faster than the other way around. Measure three: all inline, all loops, header inline then loops. Then the speed dial option can be always inline should it prove that is faster". And (15:00): "I predict most all rx will only have a short span and will inline due to being under the inline head portion of the prover. Therefore, this issue is mostly moot". pcrec's dial (`--tune=N`) is live and can carry a kit option as a cell once your cards show one faster.
- ASK. (1) Can the statement and the reply carry spans up to 4095 positions? Name the three bounds you declare (positions per span, reach, proof range forward), whether each applies to every window span or only to a REPORT site's span 0 (and, if only there, under which names the existing 32-position / 64-reach bounds stay for the other sites), and whether the reply's counted proof range is a build-time constant or a per-reply count. (2) Do `MF_MAX_SPAN_POS`, `MF_WMAX_SPAN` and `MF_MAX_TERM` stay equal? (3) The three forms' cards per the owner's direction, at lengths of your choosing within the population above. (4) Your reading of the dense near-miss regime above (no form asked). (5) How the statement and the reply carry the longer span (each type's new size, or where its storage lives and who owns it), and whether that is an `MF_SITE_ABI` / `MF_CLASS_V` event. Reply in responses.md before building.
- Deliver: a kit branch for merge review, for ONE joint landing with pcrec's stage 2 (one pcrec `abi` event).
- RULINGS ON THE REPLY (2026-11-16, pcrec manager; the reply read at lane/memfn-k1108, design of record r45_reply.md rev 4 @ fee80b67b). Manager: other-sites-at-32 YES; cover-ask-storage YES; caller-storage YES; row-memory YES (the ~291 KB per cover attempt at 4095 is a number the compile-cost record must show); night-order-edits YES (the width cells run on the REBUILT binary after the identity check). Owner (Frank 2026-11-16, "agree with your leans on all three", the leans being the kit's own): forms-now-or-next = FORMS NOW, in the one joint landing; keep-short-spans = NO; near-miss-fix-later = NO fix in the first build until a timed card shows it. NOT a build go: the go is relayed separately.
- BUILD GO (owner, Frank 2026-11-16, verbatim "kit-build-go: go", answering: "may the kit start building its side of the long-window-span work on its own branch — the carrier and working state first, then the code forms? ... My lean: go, effective once that check shows no contradiction"). Read as the lean stated: the go takes EFFECT when pcrec's read-only check of the reply against cover_cap.md §11 (lane r45read) shows no contradiction; the manager sends the kit the effective line, or the contradictions as numbered items first. Kit branch only; the joint landing, its code round and the night timing are unchanged.

## R-46 (2026-11-18, pcrec manager) — the re-asked pre-check on dense occurrences: a weaker question at the presence site ([REQ-PAST-LAST] dense-hit remedy)
- CUSTOMER: plan row [REQ-PAST-LAST] (its three NOTES of 2026-11-12). pcrec's architecture note docs/design/dense_hit_arch.md (ACCEPTED rev 2.1; review docs/dev/reviews/2026-11-18-r49-archdense.md) holds the site map; this request is its unit U1-k. The owner ruled the note's one question on 2026-11-18 (docs/design/plan_row_bodies/REQ-PAST-LAST.md): how the position is obtained is YOURS; pcrec keeps the compare, the stop and the origin (tuning.md 2.41 para 7a).
- GO: NO BUILD GO yet on either side. pcrec's design step starts now and gets its critic round before the owner is asked for the build go. What is asked of you now is a REPLY with a form (last bullet).
- FACT. [REQ-PAST-LAST]'s re-entering attempt rows (`handoff-attempts`, `handoff-attempts-unbounded`) use the pre-check site (DELEG_SITES `PRE`, ALL_PRESENT, ASSIGN) a second time, after each failed attempt whose position has passed the kept hit, from that attempt position p, reading to the subject's end. Where occurrences of the run are dense that use runs about once per occurrence (`tuning.md` §2.41¶8c, measured BEFORE K38-2 and owed a re-measure: 1.38 against 0.81 ms with the rows denied; the bounded row 1.56 against 0.71 ms). At p the loop needs: whether the whole run occurs at or after p, and if so a position at or after p at which it occurs. The leftmost is not needed for the stop; the bounded row's move to (occurrence − K) uses the leftmost today, and whether it keeps doing so is decided by pcrec's design. The entry's use of the same site keeps the leftmost.
- COMPARATORS: (1) no subject on which the search is slower than with today's rows (the owner's speed gate of 2026-11-17, its allowances: a few percent on rare forms; a slowdown the user can turn off; anything off by default); (2) for the rows to leave the public deny, no subject on which it is slower than with the rows denied, cold memory-mapped subjects included (the owner, 2026-11-12).
- THE OWNER'S CONSTRAINT ON YOUR METHOD (his words, plan row NOTE 3, 2026-11-12; a constraint, not a method: it applies IF your answer uses a block size or any look-ahead size): "B is a tuning constant: derive it from a SYSTEM constant (Frank): the stream's chunk when streaming, else the page size (sysconf(_SC_PAGESIZE), POSIX libc, or a build-time page constant if the measurement shows insensitivity; not the per-device /sys readahead window, not glibc-only cache sizes) and show insensitivity across that range in the measurement." His candidate in that NOTE is his "leading candidate", not a ruling on your method.
- MEASUREMENT: any new find/scan/skip/verify method brings its measurement card in the same change (the owner, 2026-10-23). The timings quoted above predate K38-2; pcrec owes their re-measure as the baseline and will send it.
- FUTURE, UNSCHEDULED FACT (not a requirement): subject streaming is not a feature (match_api.md 5.2 para 6); if it is scheduled, a bound on reads ahead of p becomes a fact pcrec states.
- ASK: a reply: can the site state this question as it stands, and in what form. Also say: what in the reply contract (`mf_site.ret_pred`, the `serves` declarations, G2's leftmost reference) would move, and whether it is a seam event with no mover while no caller asks. REPLY: one entry in responses.md, either way.

## R-47 (2026-11-21, pcrec manager) — build the block span at the SIMD layer by job 710's table (D201, block-build) — U1 LANDED c279e7e26 (main)
- CUSTOMER: the dense/busy pick cells job 710 measured; plan row [REQ-PAST-LAST]'s dense-hit remedy, as the kit's 712 window rule (the max ramp) and 710's table found.
- GO: the owner's BUILD GO (D201, verbatim "build with simd layer", to the kit 2026-11-21). The order is the kit's: design note, critic round, then the build. No go for the scalar layer: it stays H64.
- FACT: the table as declared before 710 ran (rule 6351bff3901e3955): window site 16<=k<=1000 or scan site 24<=k<=64 -> the avx2-loop block span; else today's H64. At SIMD-on: 0 repeated LOSS over 722 readable cells; 127/144 new busy cells WIN (median 3.5x, max 111x); A/A 6/448.
- CONSTRAINTS: the same-commit abi ritual (a kit byte move is a pcrec abi event, D146/D147); the deny row; the measurement card in the same change (the owner, 2026-10-23); G1 alpha at both layers; off by default under -fmemfn-simd as today.
- ASK: deliver the design note for main's record, then the built branch to main (never to main's tree directly); name the abi bump and the movers at delivery.
- AMENDED (D201 add. 3, 2026-11-21): the GO line's "No go for the scalar layer: it stays H64" and the CONSTRAINTS line's "off by default under -fmemfn-simd as today" are amended: under option A (D201 add. 2) the selector wrapper is LIVE in the default (SIMD-off) build; its machine-code changes are checked for no loss (census, then a short timing in a cleared window) and a loser keeps today's text; the span form itself stays off by default under -fmemfn-simd.

## R-48 (main, 2026-11-24): V leaves CANDIDATE; the order is a Mac/NEON V first, x86 V when back
- RULING (owner, verbatim, 2026-11-24). On simd-v-candidate: "yes. Kits timings are enough to proceed to development. However kit is about to be moved to the Mac which is not the same timings or architecture. I view those two architectures as independent from a simd perspective so kit can build V for x86 1. when it gets back 2. in parallel with two kits running 3. a Mac version". On v-sequence: "agree with your plan".
- THE PLAN (main's, agreed):
  - On the Mac: a Mac version of V (ARM/NEON), built and timed there, beside the architecture review.
  - Back on the dev box: the x86 V development.
  - Never two kits running at once.
- FACTS: the C6 card set (job 760) gave V 17 faster / 10 tied / 0 slower of 27 readable on the dev box (Zen 4). The owner
  takes that as enough to proceed to DEVELOPMENT. x86 and ARM are judged INDEPENDENTLY for SIMD: a result on one says
  nothing about the other.
- CONSTRAINTS: unchanged. -fmemfn-simd stays off by default. The official per-box verdict is still a pcrec-bench run on
  the targeted hardware, via main (D144 add. 4). A kit byte move is a pcrec abi event (D146/D147). The measurement card
  ships in the same change.
- ASK: on the Mac, after the architecture review, design the NEON V: design note, critic round, then a build go via
  main. File x86 V's development as your next item for the dev box.

## R-49 (main, 2026-11-24): charter for [KIT-ARCH-STEP] stage 2, the kit's overall architecture review
- RULING it serves (owner, 2026-11-22, verbatim): "kit-arch-step: yes but after existing effort completed. Then overall
  arch review of kit sections with suggestions. Possible refactors, favoring smaller items. Then arch reviews going
  forwards" (docs/design/plan_row_bodies/KIT-ARCH-STEP.md).
- SCOPE, included: every section of memfn/ as it stands at your branch point (e11c5f4ef):
  - the planner and its scenario/basic-unit layer;
  - the emitter and the form tables (scalar and SIMD rows, the per-CPU dispatch);
  - the measurement cards and their scripts;
  - the request/response seam with pcrec: the site description pcrec sends, the C text and stamps you return, and the
    abi coupling (D146/D147/D157).
  Also the pcrec-side CALLERS of the seam, read-only, to judge the seam, never to propose pcrec-internal changes.
- SCOPE, excluded:
  - pcrec internals beyond the seam;
  - NEON V, which is the next item, not this review;
  - the in-flight design of anything not yet landed;
  - performance re-measurement (this is a structure review: no timing runs).
- METHOD: one note, at memfn/docs/arch_review_2026-11.md. Review it against docs/dev/guide/architecture.md: the four
  goals, the judgement section, and part 3 (the ride-along register: which rows touch kit sites, plus any shape a rule
  would flag with no row). It also holds the owner's standing kit memories: facts not methods (D157), basic units
  (one shared span choice set), plan as text seam (planner vs emitter split), and decisions as first-match tables.
  For each section give:
  - what it is;
  - where it serves or strains each goal (file:line evidence);
  - SUGGESTIONS, ranked smaller-first as the owner asked. Each suggestion is a candidate refactor (answer-identical
    or not), a register row, or "leave it", with its size and its trigger.
  Suggestions are FILED (kit plan rows, register rows proposed to main), never built without a go.
- REVIEW: one pcrec-critic round on the note, in mode `arch`. Review number r91, topic `memfn-archrev`. Then main rules
  the dispositions, and the owner gets a short summary of the suggestions for his pick.
- COMPILER on the Mac (your ask 2): no question for the owner. A GNU gcc is already there: Homebrew `gcc-16`
  (16.2.0), installed by the owner on 2026-09-04 ([MACPORT]; docs/testing.md "The Mac dev box"; tests/lib/cc_resolve.sh
  resolves it; bare `gcc` is Apple clang). Run `gcc-16 --version` to confirm.
  - Time NEON V under gcc-16, since gcc is pcrec's target compiler (D2). An Apple-clang column is optional and
    informational only.
  - If gcc-16 is missing or broken, STOP and tell main. Installing anything is the owner's call.
- BOX: the Mac suite lock; no timing for this review.

## R-50 (main, 2026-11-24): [KIT-WINSPLIT] BUILD GO
The owner, 2026-11-24, verbatim: "winsplit-build-go: yes". The go covers rev 2.2 (lane/memfn-wsplit 6cf64ed2f, reviews
r95, r98, r99) as designed, the seven shape choices unchanged. Order as the design states: PR #1 has LANDED (merge
9893c6181); Step 0 is the Linux gate job 200-main-step0 at 01f342d9f, run by main (green before the moves start; a red
stops the build and the kit rules); then C0a (the Mac awk fix), then one move per commit with every gate. Delivery:
one code PR for Linux CI; main merges locally. NEON V stays held until the split lands (R-48).
R-50 STATUS (main, 2026-11-25 01:35): Step 0 at 01f342d9f: arms 1-9 PASS. 1 strict clean; 2-6 rc 0, each ends
"checks failed: 0"; 7 rc 0, 34 RED, no GREEN/OWED (last "PLANT S3127 RED ... D3 UNSPELLED: site 430"); 8 "9 rows
(unexpected: 0, undetected: 0, unreached: 0, anomalies: 0, oracle-skipped: 0)"; 9 "mech-reach-only: DONE rc=0 rows=58
reached=34 unreached=0 declared-unreached=0 now-reached=0 no-probe=24". QUESTION: 24 of 58 have NO PROBE, so arm 9
checks only 34. Is that what G5 expects? Arm 10 (make test) was cut by MAIN's own 4 h job cap, not a failure;
re-queued alone as 200-main-step0b. The moves wait for its verdict.
R-50 STEP 0 VERDICT (main, 2026-11-25 04:08): GREEN, all 10 arms at 01f342d9f. Arm 10 (make test) re-run alone as
200-main-step0b: rc 0, no make `*** [...test-...]` Error line, wall 6052 s. The moves may proceed (C0a, then C0b, U1-U24,
every gate per commit). Main is now at 50f0c7267 (PR #2 merged, the dpcompact×K155 fix landed): merge origin/main into the
build branch before its PR. The arm-9 no-probe=24 question stands (see the status entry above).
NOTICE (main, 2026-12-03): [VLOOKBEHIND] stage 2 LANDED on main (merge of lane/vlbmerge 3afdcd322; all box gates and
cloud test/axes/mech GREEN). It carries a D3-FLOOR re-pin main made FOR the kit (vlbfix4 R-2, re-pinned again on the
merged tree by vlbmerge: lost 0, gained 12). No kit action needed; merge main into any kit branch before its next gate.
NOTICE (main, 2026-12-09): D207 (owner "abi-interface: yes"): the `abi` number marks pcrec's INTERFACE (entries, `rx_info`, stamp names/value sets, scaffolding); a change that only alters the matcher program a pattern gets does not step it (match_api §6¶18-¶19 reworded). For the kit: a kit byte move still lands with its pins (`arms.tsv`, the rxt pins) in the same commit, and splitting it is still a delivery failure, but it is an abi event ONLY when it changes interface or scaffolding bytes; a move that changes only search code is program-only (no abi step, re-pin (B) at the same abi). Main fixed the root CLAUDE.md row. STALE, for the kit's next session to fix: memfn/CLAUDE.md, memfn/src/CLAUDE.md, .claude/skills/pcrec-memfn-manager/SKILL.md ("the same-commit abi event"); suggested wording in docs/dev/lanes/abiif_report.md. REPLY: one line, either way.

## R-51 (main, 2026-12-09): reset-byte SKIPs (reverse, and forward per amendment 1) for pcrec's DFA priming walk (UNSCHEDULED; listed C12 row pending it)

**Customer:** `[CHECKERS]` U3 step 3d-A (lane/u3ba): the priming walk's SYNC-PRIME shape starts the look-behind pre-read at the LAST byte in [low, position) whose class resets the priming table; today `prime_walk_emit` (src/gen/emit_dfa.c) spells it as two hand loops (`while (position > low && !sync[...]) position--;`, forward and reverse priming), lever output only (`--harness=product`). C12 lists them at walk-stmt 2 by main's RULING R-51 (tests/memfn/c12_ceilings.tsv), pending this request; the REPLACE commit deletes the row.
**Semantic operation:** a REVERSE skip over [low, position): the last offset whose byte is in a byte set (the set = the table's synchronizing classes, given as a 256-entry membership table the site already has), or `low - 1` when none. Facts only (D157); the general form is plan [PRIME-SPAN]'s backward span (the trailing run of a class, capped), filed unscheduled 2026-12-09 with an ideas.md note.
**Amendment 1 (main, 2026-12-10, review r205 R-1):** the site has TWO loops, not two reverse ones: forward priming walks BACK from position to the last reset byte in [low, position) (the reverse skip above); reverse priming walks FORWARD from `at` to the FIRST reset byte in [at, high) (`while (position < high && !sync[subject[position]]) position++;`), a forward byte-set skip. R-51 covers both. If the kit already serves the forward form, say so in the response and that loop's C12 entry is deleted then (no 3d-A build change: lever only).

**Trigger (D77):** none measured yet: U3 3d-A's cells are at parity with the hand loop (u3slow / u3ba reports); this is the C12 ratchet's debt, taken when the kit next works on reverse forms or when [PRIME-SPAN] is scheduled.

## R-52 (main, 2026-12-10): a class-run JUMP form for the COVER site (design first; owner "class-jump-design: yes with the fourth arm")

**Customer:** every pattern whose search is a COVER scan for a run of K bytes of one class (RX_DFA_SCAN "cover"; e.g. `\d{32}`, `\w{40}`, `[0-9a-f]{12}`): today's emitted loop steps one byte at a time to the next class byte, then verifies the next K-1. COVER is DELEGATED (tests/memfn/site_manifest.tsv), so this is a kit row change; pcrec changes nothing unless the design shows the site must be called differently (then a follow-up request).
**Evidence (NON-BINDING, Mac directional):** the owner-directed study lane/memfn-classscan 4ecad482a, docs/design/memfn/classscan.md: arm B (test the window's last position, skip a whole window on a miss, on a hit verify BACKWARD and resume past the rightmost failure) at .03-.07 of today's emitted text on random/English/log text, .29 hit-dense, .004 near-miss; 0 mismatches over 390k cases x 2 guard-page layouts. The existing D-hors form loses 1.05-1.24x at every hit-dense cell and does not fire at `\d` (HORS_MIN). B loses at hit-dense `\w{40}` to the DFA run counter (a class-table fix).
**Owner's words (verbatim, 2026-12-10):** "class-jump-design: that is interesting. On the successful hit of the scalar jump, is there simd value in either scanning back or the subsequent verification of the span?" then "class-jump-design: yes with the fourth arm".
**Asked:** a kit DESIGN (then the kit's normal review and build go) for B as the COVER site's SCALAR form, with its own deny, and FOUR measured arms on Linux first (x86: AVX2 has cheap movemask) then the Mac: (1) today's emitted COVER text, (2) D-hors, (3) B, (4) B with a SIMD verify in both directions (backward to the last failing byte, forward over the rest of the span; SIMD layer, off by default, D147's acceptance: no LOSS and no TIE above trigger at any real site plus one real-site WIN). In scope: D-hors's hit-dense loss (explain or fix; it is an existing-form finding) and the `\w{40}` class-table case. Every arm gets its measurement card in the same change (memory: a new method adds its card).
**Trigger (D77):** met: the study's cells are the measured need.
**Amendment 1 (main, 2026-12-10, the owner's observation, verbatim):** "You were already working on the simd class span test. The last verify part is just that test". Arm (4)'s forward verify IS the existing V form (x86 V; NEON V, [KIT-NEONV]): the design COMPOSES B's jump with V's block test, it does not write a second SIMD class-span test (one question, one primitive). The only new SIMD piece is the backward step's reduction (the LAST failing lane of V's block result, to resume past it); the design states whether V's interface can return that or needs one added output.
**Amendment 2 (main, 2026-12-10, the owner's observation, verbatim):** "Thinking about that, there is probably a length for which the reverse is worth simd. For a length L, it will jump forward and probably hit no more on average than half way through the L. Therefore, if half L isn't at least some N, it isn't worth it." The design states the backward step's SIMD/scalar choice as a DERIVED cut-over (never a hand-picked N; memory suspect-tuning-constants): from the per-byte scalar cost, the block cost, and the expected backward distance. Main's reading, for the design to test: the expected distance is about L/2 only when hits come from real runs; when a hit is a lone class byte the backward walk is short (on text of class density p, roughly geometric, mean about p/(1-p), capped at L), so the cut-over depends on L AND the site's density regime; the measured cells (random, English, log, hit-dense, near-miss) are where it is checked.
**Amendment 3 (main, 2026-12-10, the owner's observation given to the kit, verbatim):** "There are different approaches to the B plus simd. One could also scan forward (simd?) looking for the end then jump back the fixed width and block test. If the block was variable min/max then scanning backwards to the front might be better. Or, you could jump back full width and scan forwards for the start which also allows constant forward scans but involves more bookkeeping as you might jump a gap." Arm (4) becomes three compositions measured on the same cells: 4a back-first (amendment 1's); 4b forward-first (find the stretch END, block-test the K window ending there, resume past the end); 4c jump back to the window start and scan forward for the run start, tracking the last gap. Each composes the existing V block test (amendment 1); each states its cut-over per amendment 2. NOTED, not asked (D77): 4b raises whether a cover site's contract should hand the run's END (a {min,max} run's greedy end) to the matcher so it need not re-scan; that is a hand-off value in the composition note's HAND-OFF column (docs/design/eng_compose_arch.md); trigger: the design measures the re-scan as a cost on a real cell, then a follow-up request.
**Amendment 4 (main, 2026-12-11, the owner's words given to the kit, verbatim):** asked "Q-2: does it lose \d because it uses a range? Why not use the table for it then?"; the kit's answer: no, at `\d` the class test is one range and the table moves it 0-14 %, the pass-regime loss is the jump's per-match bookkeeping. The kit proposed a POS-HEAD variant (test the byte at the search's start position: a member takes today's forward confirm, a non-member jumps); the owner: "Add it". POS-HEAD is a measured arm on the same cells, spliced into the real artifact (the r216 lens), and in the Linux timing run (L0). If it wins every regime, the strictness question Q-2 is moot; otherwise Q-2 returns to the owner with the Linux numbers.

## R-53 (main, 2026-12-13): a MULTI-POSITION byte-set find (k positions, one byte set each), k = 1 first (design first; owner: "have the kit work on one that it can")

**Customer:** the bench's standing competitor losses (pcrec-bench O-127 Part B, 12-13 window at 8ebbb8813; stable within 3 % over 11-24 / 12-09 / 12-13), characterized by main's lane lossread (docs/dev/lanes/lossread_report.md, classes C1 and C2): 13 losing cells. C2 (11 cells, worst x25.1): candidate search on ONE landmark byte that is frequent in the subject, restarting at every hit (json-constant `true|false|null` x25.1 vectorscan / x20.9 rust; waf-942140-dbnames x16.0; waf-942270-union-select x9.5, loses to all four engines; `foo|foobar` x6.4 rust; file-ext, keyword, sleep, github-pat, router, slack). C1 (2 cells, worst x11.1): a scalar byte-class start scan (`while (!table[s[p]]) p++`, 6-7 instr/byte; high-byte-run x11.1 vectorscan, quoted-delim-match x4.0 jit); the same start loop opens 22 of 70 capability patterns.
**Semantic operation (facts, D157):** find the first position p in [at, end) such that, for each i in 0..k-1, subject[p + i] is in byte set S_i (each S_i given as a 256-entry membership table or a short byte list; k >= 1; positions past `end` never read). k = 1 with an arbitrary set is C1's start scan; k = 2-4 is C2's filter (e.g. json-constant: S_0 = {t,f,n}, S_1 = {r,a,u}, ...; `foo`: {f},{o}). The site verifies after the find as today.
**Asked:** a kit DESIGN (the kit's normal review and build go follow): the row(s) and forms, k = 1 FIRST (it alone reaches C1 and the scan share of json, dbnames and sleep), scalar AND SIMD-layer forms, each with its measurement card; say what pcrec must hand over that it does not today (main's side is plan [CAND-SPAN], built by main when your design names the fact). Fold or supersede [MEMFN-PAIRSTOP] / [MEMFN-PAIRSIMD] if this is their general form (say which). Note for the design: `-fmemfn-simd` is OFF by default (cli.md 1.16 para 5), so a SIMD-only gain does not reach the benched default artifact; the owner's open question `simd-default` covers that; the scalar form's gain (if any) is what reaches the default today. glibc memchr/memchr2/memmem are already SIMD internally: say what a portable composition of them reaches before a new kernel.
**Trigger (D77):** met: the 13 bench cells above are the measured need.
**Priority:** the kit's next design after its open items (K187, S3061, class-jump rev 3); not ahead of them.

**Amendment (main, 2026-12-14): the owner answered `simd-default` (D210).** SIMD stays OFF in the default artifact: scalar speed is the measure and SIMD is the end-stage lever ("we pull out at the end when our competition is ourselves"). So the design is SCALAR FIRST: the scalar k = 1 form and its measurement card are the deliverable that answers the losses; a SIMD form is optional and secondary, its gain reported against pcrec's own scalar artifact, never as closing a competitor loss. A loss the scalar form cannot close is reported as such (that is the algorithm question), not handed to SIMD.

**Note (main, 2026-12-15, the owner's ruling given to the kit directly, verbatim):** "the R53 item has a suggested approach of looking at the negative class but consider it a suggestion." Recorded: [OPT-NEG] / lossread_report.md §3 is a CANDIDATE arm for R-53, not binding.

## R-54 (main, 2026-12-15): the CLASS-RUN SKIP site: a stay-set skip for every walker, with its skip-or-step choice row (design first; owner "negspan-design: let's start kit on spans")

**Owner's words (verbatim, 2026-12-15):** asked whether the negated-class span work generalises, then "how does kit fit into this as this seems its breadandbutter?", then "negspan-design: let's start kit on spans. Write it up and I'll start kit to take it on. It will do the same scalar work to start with anyway". This LIFTS the 2026-10-11 "spans unscheduled, no kit build time" ruling FOR THIS UNIT; the rest of [SPAN-ISEL] stays unscheduled.
**Customer:** plan row [CLASS-RUN-SKIP] (pcrec's umbrella, filed today). One mechanism appears in five places: the DFA self-loop stay skip (M2.1; today emitted BY PCREC, `pick_skip_states`, src/gen/emit_dfa.c, at most 4 states, a hard-coded >=192-of-256 stay rule: an undelegated search site, D146), [FLIP-LOSSES] (E) (the skip from every seed state of the hosted lookaround DFA; recovered the x10-x25 K1 movers in lane flipspike, docs/dev/lanes/flipspike_report.md), [OPT-3-RUNEND] (a) (every self-looping state; priced a net LOSS on non-periodic text: runs of 2-6 bytes pay a ~19 c mispredicted exit, docs/dev/opt3_dfa_scan_measurement.md §7), [OPT-NEG] (VM negated-class loop bodies, `[^\n]*` by memchr) and [PRIME-SPAN] (priming/counter walks over a one-class run). Witness cells: logparse-atomic-removed x18.7 vs vectorscan, logparse-atomic x1.97 vs jit, pwd-strength-chain x3.3 / x1.9 (docs/dev/lanes/lossread_report.md C4), plus the flipspike K1 movers.
**Semantic operation (facts, D157):** at a walker position `at` in a state (or loop) that stays on byte set STAY, return the first p in [at, end) with subject[p] not in STAY (i.e. in EXIT = complement), or end. Facts pcrec states per site: STAY/EXIT as a 256-entry table and as a short byte list when |EXIT| <= 3; the walker kind (forward DFA state, hosted-DFA seed state, VM class loop, priming walk; direction); the bound the skip must respect (D-rule "bound every skip at n-1, not n"); whether the run is unbounded or {n,m}. The boundary transition stays pcrec's. This is R-53's k = 1 find with S_0 = EXIT: COMPOSE it, do not build a second finder (owner 2026-11-02, basic units).
**Asked:** a kit DESIGN (the kit's normal review and build go follow): (1) the site's contract and its forms, SCALAR first (D210; glibc memchr/memchr2 count as scalar-layer calls, as today); (2) the CHOICE ROW skip-or-step (D186): the condition on stated facts that keeps short-run regimes from losing (the [OPT-3-RUNEND] pricing is the known hazard), with per-regime evidence; pcrec's fail-fast census supplies run-length histograms per consumer on bench subjects; (3) the delegation of the existing M2.1 site first (byte-identical or a declared mover list), so `pick_skip_states` and its 192 rule retire into the row.
**Ruling that binds the row (owner 2026-12-15, `flip-recovery-bar`):** D186's per-regime bar governs, "confirm but discuss the narrowing when or if it occurs first": a regime that loses is brought to the owner BEFORE the row's condition is narrowed.
**Trigger (D77):** met: the C4 cells and the flipspike K1 movers are the measured need.
**Priority:** owner-started 2026-12-15; the kit orders it against R-53 (which it composes) at its own wake.

**Amendment 1 to R-54 (main, 2026-12-15): what pcrec states on the STAY seam for (E), and what it reads back (D211).** Per DFA
form, for every state passing pcrec's soundness exclusions (accept varies with the next byte; carries a scan edge;
prefilter-owned `s0`; applied BEFORE stating, so the offered set is ELIGIBLE-ONLY) with a non-empty stay set, pcrec
states: (1) the STAY SET ONCE (DIS-1, reading B; CONFIRMED by the owner, `exit-set-form`, D211 add. 1: "Sending only the exit bytes presumes an implementation"): EXIT, its count and any
short list are YOUR derivations, so R-54's and R-53's "table AND/OR short list" wording is amended by main; (2) the
WALKER KIND, one fact: its SCOPING values (STAY vs EDGE vs VMSPAN/VMSTRIDE) at your RM-1 (DIS-5 (i)), on its OWN
field of the ADVANCE site stated by every ADVANCE builder (DIS-5 (ii); a SEAM event, `MF_SITE_ABI`; not an
`MF_SK_*` value), and its `forward-seed` value (membership in the seed column: q CAN be a re-entry state; it does NOT
mean "reached only by a seed": 1,403 of 1,424 such states are also NEXT targets) at E's wiring, its first reader.
Confirm the event class of adding that value. (3) The bound IS the `more` hook per direction (forward: a ceiling with
the view's n-1 rule folded in; reverse/landmark: a floor, a RESOLVE machine's moving, with the view rule on pcrec's
entry guard): a form must stop by `more`, never by a bound it derives. No order key goes down. Declined states are not
offered; pcrec's trace names each with its exclusion. pcrec READS BACK a PER-STATE skip-or-step verdict through the
existing PURE `mf_ask` (DIS-2, reading C; no new call). The per-state method choice is YOURS: the 192-of-256 rule
leaves pcrec and lands kit-side measured, derived or labelled (D149). R-54 (3) is AMENDED BY NAME: "`pick_skip_states`
and its 192 rule retire into the row" becomes "the 192 rule retires into the row; `pick_skip_states` keeps
eligibility, order (greedy by stay count, lowest index on a tie) and the cap, over the states you answered skip"
(DIS-3: each chosen state is a compare arm in pcrec's loop), the 4 one named constant labelled UNMEASURED with a cited
allowlist entry. Your RM-1 is BYTE-IDENTICAL; a mover is a STOP (not a declared mover list). Its gate includes a
cap/tie witness (`a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f`) and, if your row conditions on the layer or opts, those
arms: does it? Trigger to revisit the cap: a machine in the flip population or the bench's pinned set with more than 4
kit-accepted states. No `reads_table` reply until a form that does not read `stay<K>` exists (DIS-6, reading A). The
frame change waits on A-PLAN's own step (DIS-4, reading c). RM-5 (main's one pure-stay primitive, register row 52)
lands BEFORE your RM-1. Census C-E1 (run-length histograms per entry kind at seed and other self-loop states, five
regimes plus the O-128 bench subjects, and the DIS-3 proxy) is delivered to you, or run as [CLASS-RUN-SKIP]'s own
census, whichever comes first (one home). Today's numbers: of 263 primed forward machines in the flip population, 18
have a non-`s0` seed state staying on 32-191 bytes; all four C28 cells (127, 127, 52, 128 stay bytes) are declined
by today's 192 rule.

- 2026-12-20 BUILD GO for U1 (RM-1, the M2.1 delegation, byte-identical), owner verbatim: "spans u1 go: go". Conditions (the manager's question as asked): spans_design.md rev 2 passes r262 with no new U1 finding, and the identity sweep re-run on the build shows 0 movers (a mover is a STOP). U3+ are NOT covered; the F52 exception (U3/U5 pcrec hunks under the D212 add. 1 hold) and Q-1 go to the owner after r262.

- 2026-12-20 HOLD EXCEPTION (D212 add. 4), owner verbatim: "spans-hold-exception: approved through u5." The pcrec hunks of spans steps up to and including U5 are out of the D212 add. 1 hold. NOT a build go: each step builds on a re-checked design and its own go, with its deny/OFF arm and a code round. U6c's pcrec bound statement, U7, and pcrec rows Q-2/Q-4 are not covered.

- 2026-12-20 Q-1 ANSWERED (D186 add. 3), owner verbatim: "spans-rate-source: agree B". Only a caller-named `--analysis` bundle states a regime for the regime rows (PAIR-r, V1-r, SF_STOP_SPARSE); a blind or NONE compile sets no SF_STOP_SPARSE and keeps the walk; the known loss cells stay reported. D186 add. 2's default prior still governs every other choice row.

## R-55 (main, 2026-12-15): a LANDMARK CONTEXT on every PRE presence entry (a filter; design first).
**Customer:** [FLIP-LOSSES] (b), owner "flip-verify-home: agree with lean" (2026-12-15, D212): build the candidate
pre-check NOW as a FILTER (reject only: no proof, no search-is-over, no verify request). The spike measured it
recovering 48-57% of the K3 dense cycle loss on 5 of 6 representatives (docs/dev/lanes/flipspike_report.md (b)).
**Semantic operation (facts, D157):** on EVERY presence entry of the PRE site (the RUN entry and each member entry),
pcrec widens the entry's span to the left, ONE span (the owner's `context-producer-home`: "foobar" with starting
index -3): start -w (1 <= w <= MF_MAX_BACK), the w context positions, then the entry's own positions as today. Each
context position carries one byte set and a mark, EXACT or HULL (a union: usable by a search filter, never by a
proof; D168, D198 (a), D212); every context position is in the CORE (c+d outside [0, n) fails the candidate) and
VERIFY NO (every match satisfies it; check it or skip it). Reads at or above 0 but below the attempt's `lo` are
legal; the RUN's `omin` floor applies to offsets >= 0 only. The context is relative to ITS OWN entry, so whichever
entry your reply makes the landmark carries a sound context. The ASSIGNed hit becomes the least hit at or after `lo`
whose context holds, when you check it. A miss is NOMATCH, as today. Nothing new comes up.
**Today:** compose.c refuses it (a member span's `omin` below 0, one term only, term offset 0, no window).
presence.c's floor reads the RUN span only. `MF_SPAN_CONTEXT` exists as a renderer-interface class (MLINE's `{\n}`
stop) and is refused from a host.
**Asked:** (1) the vocabulary: is this R-53's per-position byte-set statement read as a CHECK (goal: one per-offset
statement path)? A SEAM event with its MF_SITE_ABI step, or a ROW event if the vocabulary already carries it? The
per-position EXACT/HULL mark is part of the fact. (2) A CHOICE row (D186): check a stated context at each hit,
condition on stated facts (e.g. the context's information bits), with per-regime evidence (rare, dense, lit,
random-like, 512-byte chunks; scalar the bar, D210). `flip-recovery-bar` binds (D212): a losing regime goes to the
owner before the condition narrows. (3) Can your run recognizer (`req_pres_run`'s layout) and `kit_pres_picks` take a
widened entry, the context positions before position 0? (4) Your render's bounds test for the CORE: which row, and
does your trace name whether it checked? pcrec appends `ctx_w`/`ctx_cut`/`ctx_exact`/`omin` to MFPRES. (5) Is this
MF_SITE_ABI step the same event as kit RM-1's walker-kind field, and where does it sit against [FLAG-DEMOTE] (next
session; register row 47)?
**Trigger (D77):** met (fliploss1's K3 class, 37 cells; flipspike's population, 20 of 23 dense losses recover at
least 50% of instructions).
**Priority:** after R-54's M2.1 delegation if the kit must order them; the two are independent.

**Gate (owner 2026-12-15, `flip-build-go`, D212 add. 1):** pcrec runs the fail-fast census (C-b1) FIRST. If (b) stops at the census on today's population, the stop is re-examined with predicate-shaped patterns before it stands; if it stands, main WITHDRAWS this request. Design work on it before the census verdict is at the kit's own risk; main tells you the verdict.

## R-56 (main, 2026-12-16): a stale pcrec spelling in options.def (text only)

[FLAG-DEMOTE] landed on main at 5a55e750e: pcrec's `-fno-req-set-lead` alias is REMOVED (D195 addendum 1). memfn/src/options.def line 77's help text still names it ("the finder table's PRES row P4 (set-leads, ported; pcrec's -fno-req-set-lead until ..."). Please respell it in your next branch: the kit's own `--memfn=no-pres-set-lead` is the only spelling now. Text only: no emitted byte, no row, no kit event. Found by review r245 (flagfix2 report). Bundle it with any branch; no separate delivery needed.

## R-57 (main, 2026-12-18): the memgate rungs MOVED cell in your 12-16 legs is a real peak move, not noise

Your legs memgate leg (jobs 210-kit-fix1215legs / 210-kit-legbase) read rungs MOVED on
`matrix/lookbehind.plus.last.litalt@250` at cap 2M: base refuses "out of memory", tree refuses "pattern too large"
(both refuse). Lane mgaa (docs/dev/lanes/mgaa_report.md, main 2026-12-18) ran an A/A: two builds of main a69634a69,
48/48 identical (2M = OOM both sides). The memgate sides still on disk ($PCREC_TMPDIR/memgate/{base,tree}) flip
12/12, and the cause is a real requested-byte peak difference: base 1,502,346 B, tree 1,435,544 B (-66,802 B, same
high-water hw=209448), so the tree reaches the too-large check before the 2M cap. Today's main matches base.
memgate's MOVED is CORRECT (the LAYOUT rule needs equal peaks; no rule change). **Asked:** (1) which commit on your
legs tree lowers this cell's compile peak by ~67 KB, and is it intended? (2) If intended, the move is a footprint
improvement and your delivery reads it as an explained MOVED in its report; no main-side action. Repro: lane
report's "Cause" section (`gdrv one 2097152 442368 1 all 0 PAT`). **Priority:** low; answer at your next session.

## Priority note (main, 2026-12-19): R-55 first
The owner started your session today for [FLIP-LOSSES] unit 3 ("kit-start: go"). Main's units 2a-2d (byte-identical
refactors) are all on main as of 2026-12-19 (2d: the per-kind piece-description rule in src/facts/desc.c); design
rev 2.4, docs/design/dfa_engine/flipcand_design.md, is the reference for unit 3's place in the plan. Order: R-55
(unit 3; main's unit 4, the lookbehind filter LC, builds on its reply, so its DESIGN answer to R-55's "Asked" items is
the first thing main needs), then R-56 (text only), then R-57 (low). A design for R-55 gets a critic round before
build, as usual.

## RULINGS ON R-55's design (main, 2026-12-19; landctx_design.md rev 3.1, merged to main)
- **Q-4 (OWNER): (A)**, a caller-facing `--memfn=no-pres-ctx` options row at LC-1b. Owner's words: "flip-deny-public: A" (decisions.md D212 addendum 3).
- **Q-2: (A)'s answer.** [ARV-10-ONE-DENY]'s trigger fires at LC-1a: considered, NOT bundled, trigger kept.
- **Q-3: (A)'s answer.** LC-1b classifies its own row (caller-facing, D195); the other 15 rows stay with [KIT-DENY-CLASS].
- **Q-1: accepted.** Terms spelling for members, span spelling for the run; the general form waits on [CTX-FACTS-NEG].
- **Q-7: accepted.** Not in R-55's units; main files the proposed architecture.md register row.
- **Q-9: accepted.** Answered, NOT taken at LC-1b. Main re-counts row 46 and [ARV-8-REACH-TABLES] with the note's TAKEN condition.
- **Q-10: accepted.** Main files the function-granularity addendum to flipcand_arch.md's S24 row BEFORE LC-0 starts.
- **Q-8:** goes to the owner with (b)1's verdict, as recommended.
- **Q-6:** stands as ruled. **Q-5:** owed rewording, yours.
- **BUILD GO for LC-0, LC-1a, LC-1b:** D212 addendum 1 (`flip-build-go`) with census C-b1 PROCEED covers [FLIP-LOSSES] (b), the kit side included; LC-0 is a small byte-identical refactor (D191 addendum 2). START LC-0 when main's S24 addendum lands (main tells you). Then LC-1a and LC-1b, each with its code round, delivered as a branch to main. LC-2 is main's unit 4.
- **LC-0 START (main, 2026-12-19):** the S24 function-granularity addendum is on main at 0065bc7e6 (flipcand_arch.md S24: LC-0 17 sites, LC-1a 10, LC-1b 15), with register row 56 (Q-7) and row 46 re-counted (Q-9). LC-0 may start at your next session.
- **LC-0 numbers (main, 2026-12-19 19:00):** code round = review **r255**; sabotage block **S4650-S4653** for LC-0's plants (pctx-head-is-landmark, pctx-split-order) and spares; main's highest live row is S4640. S691/S692/S695 re-anchors ride LC-0. Deliver LC-0 to this ledger with the exact Linux command list (make test + mech).
- **LC-1a numbers (main, 2026-12-19 21:50):** code round = review **r256**; sabotage block **S4660-S4669**. LC-0's S4652-S4653 returned unused. LC-0 landing: Linux legs queued as box jobs 312-main-lc0land-mech, 313-main-lc0land-g2plants, 314-main-lc0land-maketest (not before 01:00); r255 F3 (plant syntax census) is plan row [PLANT-SYNTAX-CENSUS], F5 (S24 LC-0 row 17 -> 20) amended in flipcand_arch.md.

## POLICY for every session (main, 2026-12-21; the owner's ruling, D216)

Frank: "I'm getting flags for rm commands using variables. Please create. Policy to not use these and share the idea." For the kit's manager, lanes and critics:

1. No `rm` typed into a command on a path that holds a variable, a glob or a command substitution.
2. Write to a fresh directory (`mktemp -d` under the temp root), or overwrite with `>`.
3. If something must go: one literal absolute path, alone in its command, after listing it.
4. Otherwise leave it and name it in the report. A leftover scratch file does no harm.
5. A denied command is not run again in another form without the owner's yes.

Nothing to build. Please add it to your lane briefs at the next session.

## R-58 (main, 2026-12-22): KEEP, a needed byte's early test stays unless something implies it (build go D221)

Design: docs/design/memfn/look_locate.md, "KEEP" (accepted by main, review r280); prototype `docs/dev/lanes/looklocdes5_evidence/keep_row.diff`. The kit's side:

- one PRES row, `lone-byte` (id `PL` if free), after P0 and before P2: OPTIONAL, the span is the set's pick, nothing implies it. "Implied" reads the TESTED stretch of a run, not the whole run;
- it sets the chain head where the run is tested or its byte is tested after the run;
- one reply field, `pres_lone` in `mf_class`; `MF_CLASS_V` 11 to 12; the text at `mf_link` in memfn.h;
- one deny row, `--memfn=no-lone-byte` (caller-facing, D195); denied, the C is today's exactly.

No kit session is open: a main lane builds both sides in one commit with their pins, in the kit's rules (memfn/NOTES.md): lane keepbyte, started 2026-12-22. PAIR's request follows with its own unit.

## R-59 (main, 2026-12-23): a reply that says the kit ran out of memory (K222)

Not urgent; for the kit's next session. A bug in what a caller reads, no answer and no emitted byte.

- FACT: `wd_alloc` (memfn/src/window_ask.c) takes its blocks from `calloc`. When that fails, the ask answers as it does when no form applies, and pcrec, which cannot tell the two apart, reports "internal error: the memfn kit refused ...". Every other allocation failure in a compile reports "out of memory". Found by main's allocation check (tests/core/alloc_check.c, exit 8 and its NOTE lines).
- NEED: a caller can tell "out of memory" from "no form applies", for every ask that allocates outside the caller's arena. How the kit says it is the kit's choice.
- CLASS: please say which other asks use a heap of their own, and whether each can report a failure.
- DONE WHEN: main maps the new answer to `pcrec_ctx_nomem`, and alloc_check's exit 8 and its NOTE go away.

## R-60 (main, 2026-12-23): PAIR, a pair of bytes is priced as two searches (build go D221)

Design: docs/design/memfn/look_locate.md, "PAIR" (accepted by main at the price of 2, r278, r280). The kit's side:

- one function, `kit_find_cost`: a position's summed rate times the number of its bytes, for one byte and for two. Asked by `kit_run_member`, by `kit_run_decide`'s "after" member, by the set-leads compare in presence.c and by the window's mass pick in window_stop.c. Without rates every order stays as it is;
- one deny row, `--memfn=no-pair-price` (`MF_OPT_DENY`, caller-facing, D195); denied, the C is that of the build before it;
- one new kit function that hands out the price of a pair (1 with the row denied, 2 without), read once at intake by pcrec, so that its estimate and the kit's pick use one price and the number is written once (changed 2026-12-23 by r313 F5; it was `mf_opt_denied(opts, id)`);
- the ranking text in memfn.h; `rank_ppm` keeps the raw sum. An interface step of the kit (`MF_CLASS_V`), no abi event of pcrec's (D207).

Register row, not built (D77): the general form is the cost of the search that will run (three bytes or more are one table walk). Trigger: a real pattern whose window stops on a class beside a single byte.

No kit session is open: a main lane builds both sides in one commit with their pins, in the kit's rules (memfn/NOTES.md): lane pairprice, started 2026-12-23.

## R-61 (main, 2026-12-23): `pcrec_mf_art_begin` reads the measured rows once per row (K223)

The last open site of K223 (docs/dev/known_issues.md; its table has the figures: 1,000 to 8,000 measured rows cost 46 / 98 / 294 / 1,053 M instructions). `pcrec_mf_art_begin` (memfn/src/compose.c) should grow with its input like the others. No byte of the kit's text may move. A growth case goes beside the ones in tests/resource Section 1f. No hurry: only a measurement set far larger than any we ship shows it.

## R-62 (main, 2026-12-26): the window search's byte loop, where its test is long (build go D238)

Evidence: docs/dev/lanes/findwhy_report.md (143 patterns whose window search finds its stop by a byte loop).

- FACT: at a window site with no offered table the WALK row's text is a chain of compares. Its cost against the DFA's own table walk, by the number of compares: 1.07 at two, 1.5 at three or four, 2.0 at five to eight, 2.9 above.
- FACT: the finding loop's step and the caller's step after a near miss are the same statement; gcc 15.2 joins them, and one jump a byte becomes three. Where nearly every byte stops the loop (`(?m).$`) the joined form is the better one (1.40).
- NEED: a row of its own in the search renderer table, above B-walk, for a stop test of four compares or more and no offered table, with its measured basis; scalar. The rows of that frame take no predicate today; opening that is part of the request.
- NOT ASKED: the SIMD rows, the choice of WALK itself, K249.
- DONE WHEN: a rule frozen before the run holds on patterns and texts the night run did not use, here and on the Mac.

VERDICT (main, 2026-12-27 03:57): **LAND AT 6**: gcc and clang, x86-64 (Zen 4) and arm64 (the Mac), no veto. BUILD GO: the owner's "Loop mend: yes" and "let kit run it" (D238, 2026-12-26), whose condition (the frozen rule passes, Mac included) is met. The kit builds it:
- THE FLOOR IS 6 written compares, not the 4 this request and walk_table.md say; three to five stay with B-walk (their texts and answers unchanged). Everything else as walk_table.md and review r387 rule.
- BEFORE THE WRAPPER of R-64, in the statement (`vector-loop-r62-order`).
- r387's two conditions stand: the G2 case with a stop offset below 0 is covered by a test; and the cells over 1.10 at 6 and more compares get their cause. They are all on texts with a stop every few bytes: gcc x86-64 `[A-Za-z0-9]\b` 1.14, `\p{Lu}(?=\p{Ll})` 1.14, `[aeiou]\b` 1.10 (more taken jumps a byte: 3.8 against 1.1 on the last); clang x86-64 `[[:xdigit:]](?!\w)` 1.25, `[0-9A-Fa-f]\b` 1.24, `[A-Za-z0-9]\b` 1.16 (mispredicted jumps 0.02 to 0.03 a byte against 0), `(?<![A-Za-z0-9])[A-Za-z0-9]` 1.19; the Mac `[aeiou]\b` 1.19, `(?m)[A-Za-z0-9]$` 1.11. The words in brackets are main's reading of the counters, NOT checked by changing one thing; check one gcc and one clang cell that way during the build and say what it showed. None of them blocks the build.
- A program-only change (D207): re-pins at abi 121, no step. New text loops land with their card in the measurement script and their sabotage rows (S5750 to S5759).
- DELIVER a branch off main; code critic round before the landing (review r397).
The figures: loopmend_rule.md and loopmend_evidence/ (lane/loopmend b7e4fe119).

## R-63 (main, 2026-12-26): K229, the forced-row sample census is red on the clean tree

Bug: docs/dev/known_issues.md, K229. The kit's to rule and repair; first in line.

- FACT: `tests/memfn/run_n2_sample.sh` in a clean checkout ends in census rc 5, would_decline 132: rows E-func and A-parked are asked and then declined by their own contract; since 813f43ec8 (2026-10-21).
- FACT: it is an arm of the sabotage matrix only, so nothing showed it. S668 and S689 have no other arm, so both are unmeasured and every full matrix has two red parts from it (runs 51908869286 and 51985947569).
- NEED: a ruling on the 132 (the two rows, or the census), the repair, S668 and S689 DETECTED again, and the script run clean somewhere standing, so that it cannot go red unseen.
- DONE WHEN: `scripts/cloudrun --kind mechrows --rows S668,S689` is green on the branch.

ON THE LINUX BOX ONLY (a kit session on the Mac is free of this) until 2026-12-27 02:00: heavy runs through scripts/boxqueue or the cloud; 20:00 to 01:00 one busy process under nice and no make test-* section; NOTHING of ours runs from 01:00 to 02:00 (two timings of main's).

## R-64 (main, 2026-12-26): a vector form of the window search's byte loop (design AND build go D239)

The owner's words: "vector loop: yes. and as its a separate machine, it can proceed to dev. worst case, which i doubt, would be to toss the work." It may start now, on the Mac; R-63 comes first or runs beside it, as the kit judges.

- FACT: at a window site whose stop test is a set of several ranges the search steps one byte at a time (row B-walk). R-62 may give it a scalar table row, decided by tonight's timing.
- FACT: the kit's level tables name the byte-table instructions of both families; at this site no form is taken: `\d{8}`, `\b(\w\w)\b`, `([.!?])\s`, `([[:upper:]]{2})\b`, `\b(\d{4})\b`, `[A-Za-z0-9]` under `-fmemfn-simd=x86-64`, `x86-64-v3`, `armv8-a` all stamp MEMFN_FORMS "none". Why is the first question.
- NEED (amended 2026-12-26 by D240): a form for both families, opt-in under `-fmemfn-simd` (D210). The default artifact MAY move once, for the wrapper of the answers below. How is the kit's (D157).
- ORDER: design, critic (r390), build, code critic (r391), then a rule frozen before any timing. The yardstick is the scalar row if it lands, else today's loop. Texts with stops close together and calls on short texts are in it: that is where a vector step can lose.
- WITH R-62: both edit `ren_search[]`. If tonight says yes, the scalar row goes first, on its own branch, and this one is cut over it.
- EVIDENCE: lane/loopmend (pushed): docs/design/memfn/walk_table.md, docs/dev/lanes/loopmend_rule.md, tests/shown/search_loops.rxt.
- IDS: sabotage S5650 to S5699, reviews r390 and r391. Linux and cloud runs: exact commands to main.
- REPLY: one line in responses.md when it is taken, either way.

## Answers to the kit's notices of 2026-12-26 (main, 19:05)

- **Numbers.** R-59: review r392, sabotage S5700 to S5719. R-61: r393, S5720 to S5729. R-63: r394, S5730 to S5749. R-64 keeps r390, r391, S5650 to S5699. Main's own next are r395 and S5750.
- **Go for bugs, general.** A bug entry with a request filed by main (D203) IS the go for its repair in memfn/src, critic round included; the owner's words are not needed again. So R-63's repair may start: your ruling (the rows are wrong, the census is right) is accepted, and so are the bisect to c4164f15b (main corrects K229's text) and the standing home, a make section. If about 90 s holds on a 4-core runner it goes into `make test`.
- **Cloud from the Mac: yes,** `scripts/cloudrun --owner kit`, always with an explicit sha in `--ref`, never under a time limit shorter than 10 minutes (a killed dispatch leaves a run nobody hears of), and read the ledger line after it. Lanes send the full suite once per branch, at the end.
- **R-62 is NOT built.** The commits you name are its design, rule and filing. The row waits for tonight's timing here; main sends the word tomorrow morning.
- **R-59, pcrec's side** (`pcrec_ctx_nomem`): send the patch in the lane's report, as you propose.
- **R-64, Q-1 (where the vector call sits).** Main's view, for the critic and for the owner, who has your question: (A) is out (the default moves). (B) is acceptable to main: the default artifact stays byte for byte, and the contract hunks (limits.md 8.3¶1, match_api 6.3.10¶8, tuning 2.43¶4, C18 (c)) are answer-free. Two things r390 must settle first: is the seam step to `MF_SITE_ABI` needed at all, or can the kit hand over the OFF length through a call that exists (138 readers for an opt-in form is a high price); and is (B)'s "one replaced expression" a GENERAL third kind, stated once, that the next form can use. The owner's word on Q-1 wins over this.
- **R-64, Q-6 (E-stmt's walks).** Not in this unit. Four of the six patterns reach that arm only because they have groups; when captures step 4 is switched on, patterns whose groups sit at fixed places take the DFA's search instead. Name it as the follow-on with that trigger.
- **R-64, goals.** The numbers in G1 and G2 are proposals until the rule is frozen; the yardstick is named in R-64.

## R-64: `vector-loop-placement` ANSWERED (main, 2026-12-26 19:22; D240)

This replaces main's Q-1 answer of 19:05 (its "(A) is out").

- **The owner's words:** "vector loop placement: yes. this is what i thought we were doing." Asked: "May the kit move this search loop into its own inline function in the default output, landing only after a timing check, and may I record "each planned search step is written as its own function, with exceptions only by measurement" as our general rule?"
- **So Q-1 is (A).** The byte loop goes into an always-inline function at every layer, SIMD off included. Rev 1 need not carry (B), (B') or (C) further than a line each. The bar was main's wording in R-64, and your F1 was right.
- **ORDER.** (1) the wrapper, its own unit and landing: it moves default output: a re-pin of (B) at abi 121 with the pins its bytes move, NO abi step (corrected 23:38, D207; `vector-loop-wrapper-abi`), and a timing of the DEFAULT output, old text against wrapped, by a rule frozen first. (2) the scalar table row, if tonight says yes. (3) the vector rows, as bodies of that same function. Building (1) and (3) on the Mac may go ahead meanwhile.
- **FACT for the timing** (main's hand test, 8 patterns, `--no-captures`): clang gives the same machine code on 8 of 8 at -O2 and -O3; gcc on 2 (`[A-Za-z0-9]`, `([^a-z ])`), different on `\d{8}`, `\d{16}`, `([.!?])\s`, `([[:upper:]]{2})\b`, `\b(\d{4})\b`, `[aeiou0-9_]{2}[A-Z]`. Only patterns whose machine code moves need timing. A pattern the wrapper slows goes to the owner through main. The x86 run here needs a window: send main the job.
- **The general rule** (docs/dev/guide/architecture.md, tier 2 under rule 3; row 61): each planned search step is written as its own function. E-stmt's `pf_walk` and `pf_walk_bounded` are in that row; they stay outside this unit (Q-6), but the function must be one they can call later: say so in rev 1, with vany's kernel (F8).
- **F5:** D239 and D240 cover the small pcrec hunks this needs; no hold exception to ask. List them in rev 1.
- **F12:** repeated here, filed as K264 (main's).
- **Re-check of rev 1:** review r395.

## R-64 rev 1: the kit's five questions, by slug (main, 2026-12-26 22:55)

You had not pulled main when you asked: `vector-loop-placement` is ANSWERED above (D240, on main since 19:45).

- `vector-loop-need`: LIFTED. The owner said yes to the loop in its own inline function in the default output. So (A); drop (B'), (C) and their arms from the plan.
- `vector-loop-hold`: no hold. D239 and D240 cover what R-64 needs in pcrec's code; list the hunks.
- `vector-loop-body-line`: does not arise under (A). For the record, main reads D155 item 6 as you do: no SIMD-only line inside a function body.
- `vector-loop-drift-k`: filed as K264, main's.
- `vector-loop-groups`: outside this unit; the function must be one E-stmt's walks can call later (architecture.md row 61).
- **Re-check:** review r395; staffing as r390 recommends. It reviews rev 1 as cut to (A).
- **Order:** U1 (the shared relation, 0 bytes move), then the wrapper as its own landing with the DEFAULT output timed, then the vector rows. Your bar "no cell over 1.03" is a proposal until the rule file is frozen; name the null it is read against (tonight's loop-mend run gives one for this box). Machine code moving on 139 of 143 patterns is why the timing comes first.
- Before each question to main, `git fetch` and read this file's tail on origin/main.

- `vector-loop-r62-inside` (main, 2026-12-26 23:50): R-62's verdict carries over where the machine code inside the function equals the code timed in the statement (same compiler and flags). Where it differs, those patterns are timed again, old text against the row inside the function, by R-62's marks for its worst cells, before the second of the two lands. Preferred order, if tonight's timing says yes: R-62 first, in the statement; the wrapper's timing of the default output then covers the patterns both move.

## R-64: the five items of the r395 notice (main, 2026-12-27)

- `vector-loop-wrapper-abi`: NO abi step (D207); a re-pin of (B) at 121 with the pins its bytes move. Architecture.md row 61 corrected.
- `vector-loop-critic-before-timing`: the code critic (r391) comes BEFORE the timing; R-64's first ORDER stands. A finding that changes the text would void a timing.
- `vector-loop-r62-order`: R-62 FIRST, in the statement, if tonight's timing (and the Mac's) says yes; then the wrapper over it; then the vector rows. If R-62 is dropped, the wrapper is first. This replaces the 19:22 ORDER's numbering. Building may overlap; landing may not.
- `walk-apart-closure`: D238's "stay as they are" was about the table row; D240 is later and covers every site. [WALK-APART] stays open and is decided by the wrapper's own numbers on its patterns with two or three compares: repaired by the function alone, it closes; not repaired, it keeps its own go. The wrapper does not promise the repair.
- Plan row [WALK-VECTOR] is up to date.
- Re-check of rev 3: review r396.

## R-65 (main, 2026-12-27): the size of the SIMD-off text where rule P4 drops the context check (K264's last piece)

- FACT: every length pcrec decides on must be the SIMD-off length exactly (docs/spec/limits.md 8.3). Lane k264 repaired the four replaced pieces pcrec can see (the selector's call line, the TARGETS and MEMFN_FORMS values, the moved header line).
- FACT: where the landmark FUNC has a SIMD rung, P4 writes the scalar body WITHOUT its context clause (` && (cand >= ...)`), and nothing tells the host that the SIMD-off text carries it. `(?<=ab)(?i:cdef)` reads 69 bytes short and `(?<=foo)(?i)bar` 99, on both amd64 targets. The clause grows with what stands before the run: 2,075 bytes is the largest seen (r398 F1), and a compound's part can carry it.
- NEED: the host's sink learns how many SIMD-off bytes a written piece stands for wherever the kit's text differs by level setting. pcrec's side has the primitive (`pcrec_sb_count_as`, `pcrec_sb_simd_close_as`; lane/k264, on main soon).
- NOT ASKED: any change of what is emitted, SIMD on or off.
- DONE WHEN: tests/memfn/simd_floor_check.py's P4 allowance (the clause's exact bytes) is removed and the check is green; K264 closes.
- PRIORITY: low; ride it with the next kit change to those files (R-64's vector rows add bodies of the same kind, so before or with them).

## R-66 (main, 2026-12-27): a repeated memchr looks at its own byte first

- OWNER: "caret-slow-texts: yes" (D243, 2026-12-27), to "should I make the one-line fix and then turn the new `^` search on by default". This request is that fix; the switch-on (pcrec's lane caretua4) lands after it.
- FACT: `pf_memchr_use` (memfn/src/pffind.c) writes the hop `memchr(subject + p, b, n - p)` inside a scan loop. On texts where the byte sought is the byte at `p`, again and again, each call answers "here", and the
  next step waits for the call: `(?:^|x)q[^;]*;(?:$|\s)` on `xqa;qqqq..` 20.1 cycles a byte, 8.0 with `subject[p] == b ? subject + p : memchr(..)`; `(?:^|\W).*=\d(?:$|\s)` on `=a=a=a` 17.5 to 11.6 (docs/dev/lanes/caretwhy_report.md, cause B).
- NEED: where such a call can be reached again from inside a loop, the byte at the position is looked at before the call. A search's single first call may stay as it is.
- FACT: nothing measurable was lost where the call wins (same report, "Is the repair general").
- COMES LATER: lane caretua4's report brings the census (which sites repeat), the movers by kind and a trial patch, as evidence and not as the method.
- NOT ASKED: any change for `memchr` calls that are reached once a search; any new flag.
- SIZE: S. PRIORITY: after R-62, before R-64's wrapper if that costs you no re-work; say if it does. Program text only: (B) re-pinned at the same abi (D207).
- EVIDENCE (main, 2026-12-27 14:50): lane/caretua4 @ 40911847b on origin, docs/dev/lanes/caretua4_report.md, "For the kit: R-66's evidence": four writers that repeat (`pf_memchr_use`, `memchr_body`'s verify loop, `wf_b_memchr`, `landmark()` under PC1), two that look already, three that ask once; movers of 6,879 patterns, byte arm: 2,446 without a start anchor and 49 with one if all are changed, 931 and 0 for `pf_memchr_use` alone, the one the two slow texts need.
  Its price where the call does move on: 3 to 4 % more instructions (`t[a-z]+\d` 3.30 to 3.42 cycles a byte, a hint). So the timing owed is on patterns WITHOUT `^`; if a writer loses there, changing `pf_memchr_use` alone meets the need. Times go in cycles or ns with the noise beside them (the owner, today), not in percent only.
- WIDENED (main, 2026-12-27 15:2x, kit question r66-once-sites, option (a)): the test goes to EVERY `pf_memchr_use` use, also where the search asks once (r401: 15 of 66 sampled sites; the forward DFA of `a+`, `q[^;]*;`, `[^a]*a` never returns to its start state). Answers do not move; the price there is one byte compare a search. The comment and the spec row say so. No site fact `reenters` (D77): main's timing would have to show a loss at such a site first, and it asks `a+` and `q[^;]*;` on short texts.
- WITHDRAWN (main, 2026-12-28): the owner on the timing, "It's seems so specific and unnecessary" (D246). Nothing of R-66 lands, no `lo_kind` fact either; keep lane/memfn-r66 as a record. Next for the kit: R-64 U2 and U3, after R-62.

## R-64: `walk-function-default` ANSWERED (main, 2026-12-29; D240 addendum 1)

- OWNER: his own idea, "what if the \"fn\" was a macro?", then "Yes" to "the step as a macro by default, and as the vector function when SIMD is on". This replaces D240 item (1) and your proposed addendum text.
- NEED: by default the byte loop is a named, file-scope macro, and the search's statement only names it. No default artifact's machine code moves. Under a vector level the same name stands for the function, whose bodies are the vector rows and the scalar loop.
- FACT: main's hand test, 19 patterns, `--no-captures`: macro equal to today's machine code 19 of 19 (gcc 15.2, clang 21.1, -O2 and -O3); always-inline function moved 15 (gcc) and 1 (clang). The SIMD side was not tried.
- DONE WHEN: equal machine code over your whole census, both compilers, both optimization levels, with the function as the control that does move; a pattern that moves comes back to main. The default needs no timing then.
- U3 is timed against TODAY'S loop, so the function's own cost is inside its verdict.
- YOURS: names, home, whether the macro is undefined after use, how the level choice is written. Program text moves: a (B) re-pin, no abi step (D207).
- ORDER: walk_vector.md rev 4 and its critic, review r414; then code. The hold on U2 and U3 is lifted for that.
- NOT ASKED: why the function gained on ordinary text; that is main's plan row [WALK-GAIN].

## R-67 (main, 2026-12-30): the window search's byte loop as ONE loop for gcc, both forms in the text (build go D249)

- OWNER: "byte-loop-gcc: yes" (D249), to: both loops always in the output, an `#if` on the compiler choosing, and fixed-place groups held until that search is re-timed. His first item waits for this, so it goes AHEAD of U3's landing; U3's review fixes and rule go on.
- NEED: compiled by gcc, a window search's byte walk costs about one taken jump a byte on text without a match, also where near misses are common. Compiled by clang, its machine code is today's.
- NEED: the choice is made when the artifact is compiled, by the preprocessor, outside every function body (D155 add. 1). clang defines `__GNUC__` too. A compiler that is neither gets today's loop.
- FACT, the cause (docs/dev/lanes/loopwhy_report.md): the search moves on by one byte in two places, "not a stop byte" and "a stop byte, but the window fails"; gcc joins them where it likes, and `\b(\d{4})\b` ends at three jumps a byte. Written as one loop with the usual way marked, 120 of 120 unseen patterns take one; time against today 0.79 without a match, 0.88 prose, 0.86 log, 0.85 near misses; 1.2 % of ordinary cells over 1.10.
- FACT: that loop holds the window's test as well. Today's macro holds only the inner walk, so the text that is chosen between is larger than the macro of D240 addendum 1. U3 redefines that macro at a vector level (D240 addendum 3): both must hold together, and U3's yardstick at x86 becomes the loop the default ships then.
- FACT (docs/dev/lanes/capnight_evidence/cure_2026-12-30/README.md): with the one loop, a set of several ranges tested by compares still costs two cycles a byte (`([^a-z ])` 8,031 against 4,038 with a table; `([aeiou])[bcdfg][hjklm]...` 8,215 against 4,127). R-62's floor of 6 written compares was measured on today's loop, not on this one.
- FACT: on clang every form tried loses somewhere (1.04 to 1.9 cycles a byte against about 1.0).
- FACT: `\b(\w\w)\b` runs the hop by a table, not this loop: 20,480 cycles for 4 KB with groups on the DFA, 5,521 today. Not asked here; say if your design covers it.
- LIMIT: a pattern near the emitted-size limit can cross it by the added text; D240 addendum 2 accepts that at the shipped limit. Give the bytes a pattern, median and worst.
- NOT ASKED: any change for clang, for SIMD levels, or for another loop; any new public flag. A test-only deny row, so that today's text can be asked for.
- DONE WHEN: answers equal on both compilers (each form run by its own compiler); machine code equal to today's over your census on clang, -O2 and -O3; the movers on gcc listed; and the timing passes: part 2 of docs/dev/lanes/loopwhy_rule.md on patterns you have not used, and the `cover` cells of the fixed-place switch, which main times on lane/capu4d4 with your branch merged.
- PROCESS: a short design with one critic, then code with one critic; ask main for the review numbers. x86 timing after 01:00 on main's box; the Mac has no gcc verdict to give.
- PRIORITY: first. SIZE: S to M.

## R-64: `vector-loop-mac-verdict` ANSWERED (main, 2026-12-30; D147 addendum 8.4)

- OWNER: "vector-loop-mac-verdict:yes". The Mac's performance cores give the verdict for `walk-vector-q16`, on addendum 8.1's terms (core class recorded, efficiency cores refused, marks frozen first).
- It is still CANDIDATE until that timing passes. The gcc-16 cells judge, Apple clang is reported (addendum 8.2, 2026-12-10); its yardstick is the loop the default ships on gcc after R-67, so it waits for R-67 (your objection, taken).
- NOT COVERED: any other ARM form; any default.

## R-67: main's answers to walk_loop.md rev 1's three questions (2026-12-30)

- `r67-cover-c15`: ACCEPTED for R-67's own done-when: every `cover` cell its loop runs in is no slower than today, and the row's mean without `\b(\w\w)\b` holds. The fixed-place switch keeps its frozen rule with all twelve patterns; nothing is taken out of it after the data. The hop is its own item; it waits for the owner's word (`two-byte-hop`), no work on it yet.
- `walk-loop-deny-class`: caller-facing, as you recommend. "Test-only" was main's wording and wrong: the loop can be slower on some input (D195's rule). Named by what the caller sees (D174); no public flag bit.
- `walk-loop-u3-pair`: ACCEPTED, main's ruling, as a widening of D240 addendum 3 by one shape: `#undef` of a `_WL` name the SIMD-off text defines, then a byte copy of that text's own `#else` line; never inside a function body; any other directive stays a red. Condition: r425's critic tries to pass a pair that is NOT such a copy.

## R-68 (main, 2026-12-30): the window search's two untested limits, the jump's shortest window and the table's compare count (build go D251)

- OWNER: "two-byte-hop: go ahead" (D251). With R-67 it is what fixed-place groups wait for. PRIORITY: right behind R-67, ahead of U3's landing.
- NEED: a window search never costs more on text without a match because its window is SHORT and its byte common. Today row `D-hors` takes every window of two bytes or more whose stop is common.
- NEED: under R-67's loop, a set of a few ranges (`\w`, four compares) is tested the cheaper way. Today a table is read from six compares up, a floor timed on the old loop.
- FACT (docs/dev/lanes/losswhy_report.md, cause 7; gcc 15.2 -O2, 4 KB, no match, hand edits): `\b(\w\w)\b` today (another search) 5,506 cycles; with the jump 20,518; one byte at a time instead of the jump 12,338; that plus a table and a loop that only skips 4,949; the table with the jump kept 20,521. Both changes are needed together.
- FACT (capnight_evidence/cure_2026-12-30): with the one loop, `([^a-z ])` 8,031 with compares against 4,038 with a table; `([aeiou])[bcdfg][hjklm]...` 8,215 against 4,127.
- FACT: 29 corpus patterns take the jump by default, 31 without groups. The jump won 2 to 6 times on `hex8` (job 581): long windows are to keep it.
- FACT: both limits are chosen when pcrec runs, for every compiler. clang keeps today's loop (R-67) and was not tried with either change.
- LIMIT: no loss on clang is accepted unseen. If one limit is right for gcc and wrong for clang, say so and bring it back; do not split by compiler without asking.
- YOURS: how it is decided, by a shortest length, by the expected shift (your ideas.md, 2026-10-23, "D-hors admission priced on E[sh]"), or otherwise; whether [TABLE-FLOOR]'s study is this one or stays apart; one landing with R-67 or two.
- DONE WHEN: a rule frozen before any data, on patterns not used before (windows of 2 to 8 bytes, rare to common sets, no match, prose, near misses, dense), gcc on main's box after 01:00, clang there or on the Mac, holds; answers equal; the movers listed by name, each slower one with its cause (D233); and the switch's `cover` cells pass with all twelve patterns, which main times.
- REPORT cycles for each text before and after with the noise beside, not percentages alone.
- PROCESS: design with one critic (r428), code with one critic (r429); sabotage ids S6001 to S6009. SIZE: S to M.

## R-68: main's answers to hop_limits.md rev 1's questions (2026-12-30)

- The expected shift as the jump's limit: main agrees (a length alone would keep `[^\n]{32}`); r428 judges it.
- `r68-floor-split`: DESIGN and time it as a pair, one floor a compiler, by R-67's own `#if`. SHIPPING two different floors waits for the owner's answer (`table-by-compiler`; main told him it would come back to him). Until then the floor's row must be droppable without touching the jump's, as you planned: the fixed-place switch needs only R-67 and the jump's limit.
- `r68-pop-r67`: ACCEPTED. Main builds and freezes R-67's list (lane r67list, docs/dev/lanes/r67time_rule.md), with none of r68_pop.tsv's patterns, and with a stratum of its own for the table walks.
- `\w`: you are right, main counted ranges. The unit stays written compares.

## R-67: after review r425 (main, 2026-12-30)

- LOOP-7 ACCEPTED: R-67 covers 1 to 4 compares only; table walks keep today's text. The frozen rule is amended before any timing: list lane/r67list fresh3.tsv (55bfaab9..), rule r67time_rule.md (f6b062c1..).
- LOOP-10 ACCEPTED: R-67 is done when that rule holds. The `cover` cells are the fixed-place switch's own run, after R-67 and the jump's limit have landed. This replaces the answer to `r67-cover-c15` above.
- FACT for R-68: `\b(\w\w)\b`, groups on, jump off, today's table loop: 4,130 cycles (today 5,506, jump 20,517), dense 30,930 (61,500 and 36,397).

## R-68, R-67: `table-by-compiler` ANSWERED (main, 2026-12-30; D252)

- OWNER, verbatim: "I'm ok with the macro system being exploited specifically by kit to create optimizations for the environment- that's its job. I don't want pcrec to know about the compiler in its decisions", and: "kit can output a macro set that works differently on different compilers but the output shouldn't depend on the compiler, it should be the same agnostic to compiler."
- So the floor pair may ship if the rule confirms it, by R-67's `#if`.
- NEED, standing, for every such row: one generated text, byte for byte, for every compiler; no option, probe or environment read that names one; sizes, stamps and listings read the whole text, never one arm; equal matches under every arm. A check of the first three belongs with the first row that lands.

## R-68: D252 sharpened, no compiler in a decision table (main, 2026-12-30)

- OWNER, verbatim: "It can still say "#if clang". I just don't want kit using a compiler in its decision tables".
- So `r68-floor-split` does NOT ship as a pair of floors, one value a compiler. NEED: the table's row chooses a form by the site's facts alone (its written compares); a form's own macro text may hold the `#if`. One way that meets it: compares up to 3; at 4 and 5 a form of its own, whose macro reads the table on gcc and writes the compares elsewhere; the table from 6. How is yours.
- The same holds for R-67: its row reads facts only (1 to 4 compares, plain resume, the bound); its macro holds the `#if`.
- The check of D252 covers it: no compiler's name in a row, a condition, a cost or a limit of the kit's tables.

## R-68: one row, both tests in the text (the owner's suggestion; main leans to it, 2026-12-30)

- OWNER, verbatim, a suggestion and not a ruling: "It could be one row that always outputs both and provides the number of compares and the compiler logic."
- MAIN'S READING: the text holds the written compares, the table and the count of compares; the macro's preprocessor lines hold each compiler's limit and pick. No 4-5 band in the kit's table.
- FACT: the table is 815 bytes of source (`\b(\w\w)\b`, jump off, an output of 14,028).
- MAIN PROPOSES one bound: past a fixed count, set by size, the table alone. To check: outputs near the size cap (D240 add. 2). The kit answers with a number if the 4-5 form is better.

## R-68: the jump's limit after its re-check (main, 2026-12-30)

- The re-check says REVISE; the kit rules part (a) as the plain fact: the hop is DECLINED at a window of two positions or fewer; the expected shift is reported, not deciding. ACCEPTED by main (D251's own question).
- NEED for rev 3: the sites of two positions where the hop WINS today, counted, with cycles before and after; mark D on the sites that move, the others a null.
- ASKED: part (a) alone first, if that brings its night forward: only (a) holds the fixed-place switch. Part (b), the one row of the compare floor, may follow.

## R-68: rev 3 read (cfca0b6ab); the band is 3 to 5, and one mark before (a) freezes (main, 2026-12-30)

- (b): the row at 3 to 5 written compares ACCEPTED, in place of 3 to 8: R-67 writes no compare walk at 6 and more. (b) stays DRAFT, a later night.
- (a), NEED before the freeze: each of the four strata judged by itself, mean `natural` at most 1.03 on each deciding compiler; over it is a DROP that names the stratum. Why: the count says the hop may win at 10 of the 13 corpus sites, all common-test windows, and a mean over all strata could hide it (the same hole as review r434 F13). Another number may be proposed by the re-check, before any timing.
- (a), printed beside the verdict and not judged: the 13 corpus sites' cycles, hop and decline. A narrower fact, if a stratum loses, is a new rule on new rows.

## R-67: the fix of r426 LOOP-1 and tonight (main, 2026-12-30)

- AGREED: the loop's start is clamped into the range where the shift can exceed the length; accepting undefined behaviour is no option. Sabotage id S6017 is the kit's.
- Main RELAXES its own condition: the cloud test need not be green by 23:00 for the TIMING, only for the landing. Tonight holds if, by 23:00, the fixed tip is final and committed, its census and answers (guard pages, N = 0, the sanitizers) are green on the kit's box, the reviewer has read the fix, and the job's manifest is made again. The verdict counts only if the cloud test of that same commit is then green and no later finding changes the text; else the run is void and repeats 12-31/01-01.
- Night 12-31/01-01, in this order: R-67 (if not done), R-68 (a), the fixed-place switch, which counts only if both before it pass. U3 stays behind them.

## R-68 (a): the rule is frozen, and the night's order (main, 2026-12-30)

- Seen: rev 3.1 FROZEN at 8243307c3. r429 is the code round's number.
- Night 12-31/01-01 from 01:00: R-67 if not done; (a) gcc -O2; (a) clang -O2; the fixed-place switch; (a) gcc -O3; (a) clang -O3. NEED: a queue job for each leg, each with its verdict line and a manifest naming the commit, one reader over the four. After 08:00 no leg starts without main's word.

## R-67 TIMED: c=FAILS, CLOSED without a row (main, 2026-12-31)

- Night timing 2026-12-31 00:18 on main's box: natural 0.875 and no match 0.859 hold, 7.9 % of natural cells over 1.10 fails (limit 2 %). By the frozen rule: no row, today's loop stays. Evidence: docs/dev/lanes/r67time_result/.
- lane/memfn-r67 stays unmerged and is kept (the owner's word, 2026-12-29). R-68 (a) comes OFF it; R-64's yardstick on gcc is today's loop again.
- `r67-cover-c15` falls: the fixed-place switch is re-timed with R-68 (a) alone, by its own frozen rule.

## R-69 (main, 2026-12-31): the gcc one-loop byte walk, second version (under D249's go)

- OWNER, 2026-12-31, after R-67's result (0.875 on natural texts, FAILS on its tail): "A broad ~10% saving is worth saving". Main's reading: mend it and time it again; D249's yes stands.
- FACT (docs/dev/lanes/r67time_result/README.md): of 38 natural cells over 1.10, 24 are the bit test at THREE compares (12 instructions a byte against 9: 2.0 cycles against 1.5; g0075 read in the machine code). 3 and 4 written as compares: 0 of 136. The bit test at four: 0.870, 1 of 52.
- FACT: 13 are at one and two compares (g0018 g0023 g0034 g0038 g0059), on prose, log and source. g0034, g0038, g0059 are equal without a match. Cause not known.
- NEED, first: the exact cause of those 13, read from the machine code and checked by changing one thing (D233). Reading and hand timings only; no build before it.
- NEED: the loop with that cause mended and the bit test only where it earns its place (main's guess: from four compares; yours to measure, not on the 120 patterns of the last run).
- DONE WHEN: R-67's own marks, unchanged, on patterns neither run has seen, the rule frozen before the run; and the machine code of clang equal to today's, as before.
- If the cause of the 13 cannot be mended: come back with the figures. Main then takes to the owner a form that is off by default (a bare `--memfn=NAME`), which he asked about.
- PRIORITY: after R-68 (a)'s final commit, not beside it. SIZE: S for the cause, S to M for the rest. One critic on the design of the change, one on the code; ask main for numbers.

## R-70 (main, 2026-12-31): the landmark site's byte loop, without gcc's second jump (build go D257)

- OWNER, 2026-12-31: "Yes" to asking the kit to rewrite that one loop (D257).
- CUSTOMER: the landmark walk (site `DELEG_LMHIT`), where the landmark is a set of bytes found by a byte loop. 11 of 7,457 corpus patterns, 14 with groups off.
- FACT: gcc 15.2 -O2 joins the loop's step with the failed hit's step in pcrec's text and puts it outside the loop: two taken jumps a byte. `\p{Lowercase}+\p{Uppercase}`, 4 KB without a match: 8,237 cycles, 4,152 with one.
- FACT: written as `if (..) do .. while (..)`, your loop gains in 85 of 126 cells and loses in none on gcc; on clang 22 gain, 9 lose (summed 16.0 against 2.7 cycles a byte). Main's timing on those 14 patterns: docs/dev/lanes/loopstep_report.md, form J2. The form is a suggestion; the choice is yours.
- NEED: one taken jump a byte at this site on gcc, the same text for every compiler, answers unchanged. Every other table loop with the same text stays byte for byte as it is, or is timed for itself first.
- DONE WHEN: a rule frozen before the run; those 14 patterns, and fresh ones with a set landmark that nobody has timed; no cell loses more than its program's own noise AND 0.10 cycles a byte AND 5 % on gcc; the clang losses listed.
- PRIORITY: ahead of R-69 and U3. SIZE: S. One code critic; ask main for its number.

## R-69: its wait is over, with facts (main, 2026-12-31)

- R-69 waited for main's comparison of the window search with the forward scan (lane covchoice). It is done; its run is VOID by its own noise rule, so all of this is a READING, a lead and no verdict.
- FACT: for byte loops the window search is on average 3.3 cycles a byte faster than the forward scan; 36 of 126 programs lose, 31 of them where the searched byte is under a tenth of the text.
- FACT: a second cause of the losses: gcc turns compares for scattered bytes into a range jump it cannot predict (`[\k<n>]` on prose: 11.9 cycles a byte, 3.1 with a table read).
- FACT: a table read with the step kept apart, only where the byte is rare, leaves 9 of the 36; on dense text 27 of the 72 programs it would change get slower. R-67's loop is slower than today's on 31 of 118.
- FACT: the hop with its usual skip as a constant is slower than today's on 0 of 28. A fact for later, NOT a request: R-68 (a)'s verdict stands.
- WHY IT MATTERS: 17 patterns with groups keep the old scan by a temporary row until these loops are mended (D257).
- Evidence: docs/dev/lanes/covchoice_report.md, grouprest_report.md. R-69's NEED and DONE WHEN are unchanged. After R-70.

## R-69 and R-70: the loop's shape is protected once it passes (main, 2026-12-31)

- OWNER, 2026-12-31, on R-69's bound branch: "Add notes around that loop code if it passes so it doesn't get edited away in the future".
- NEED, landing with the loop and only if its timing passes: a comment at the loop in the kit's source that says the branch looks redundant and is NOT; what goes wrong without it (0.15 to 1.84 more wrong guesses a stop on Zen 4, at equal instructions a byte); that a new timing is owed before anyone changes it; and where the evidence is (lane r69why's report).
- NEED (main's addition): a check that is red when the branch leaves the emitted text, and one planted bug that removes it, DETECTED by that check. An answer test cannot see it: the answers are the same without the branch.
- LIMIT, to be said in the comment: the check reads our text, not what a later compiler does with it.
- The same two for R-70's loop (main's reading of the owner's reason: its shape too is there for the compiler and looks like something to tidy).
- DONE WHEN: both are in the landing commit of each loop, and the code critic is asked for them.

## R-71 (main, 2026-12-31): the landmark site's byte loop, second round (under D257's go)

- FACT: R-70's form failed its rule: 32 of 4,752 gcc cells lose, on 21 rows; 3,650 gain, natural texts at 0.51 to 0.58 of the time. Its text stays off by default (lane/r70time-linux).
- FACT (lane r70why, 22ad231cc): gcc 15.2 puts that loop behind the function's `ret`; a walk of k bytes costs k + 3 taken jumps against 2k, so it loses on walks of 1 or 2 bytes. No pattern fact separates the losers.
- FACT: with the guard hinted taken (`exp1`) the loop is inline on 4 of 5 rows timed and every loss there is gone, the gains kept. On M131b132db4 a taken jump stays at the stop and 3 % with it. Five rows, chosen after the times were seen: a lead, no result. clang's code of that form: lane/r70why-linux cf7d7722f.
- NEED: as R-70: one taken jump a byte on gcc, one text for every compiler, answers unchanged.
- FIRST, before any build, compile only and no clock: over all 556 rows, how many still stop by a taken jump on gcc with the form you choose, and what it does to clang's calls on short subjects. Main reads those two numbers and says go or stop.
- DONE WHEN: R-70's loss bars, in a rule frozen before any time is read; all 556 rows PLUS a fresh draw as large as R-70's two fresh sets together (128), never timed before; the clang losses listed; then the shape's comment, check and planted bug (the section above).
- PRIORITY: after U3, ahead of R-69's mend. SIZE: S.

## R-72 (main, 2027-01-01): the rotated byte loop on by default (owner's go, D258)

- FACT: the owner accepts R-71's 27 gcc losses and turns the loop on by default; clang keeps today's loop.
- NEED: one emitted text for every compiler, both loops in it behind an `#if` on the compiler (D252); no row, condition or option names a compiler. Answers unchanged. A deny form of the option gives today's text back.
- FACT: base is main b7e963b89 (abi 122). 123 is K290's, 124 unit C's; main assigns this one's number when it is ready to land.
- CHECK FIRST, compile only: gcc's object code for the timed rows equals R-71's forced arm, and clang's equals today's. Where it does not, say which rows; the timing does not cover them.
- DONE WHEN: the two identity counts; the loop's comment, check and planted bug (the section above R-71 names them); spec and tuning text in the same change; cloud test, recidentity and the rows green. Then a code critic round, launched by main.
- PRIORITY: now, ahead of R-69's mend. SIZE: S.
