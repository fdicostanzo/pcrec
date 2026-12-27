# The byte loop's vector form: the loop as its own function, SIMD rows as its bodies (R-64)

**Status: PROPOSED rev 3** (lane r64rev3, 2026-12-27), answering review r395. Placement (A), by the owner's D240 and main's answers in `memfn/docs/requests.md` ("R-64: `vector-loop-placement` ANSWERED", "R-64 rev 1: the kit's five questions, by slug") and main, 2026-12-27, requests.md (r395 items). Go: D239 (design AND build); this is the design step only. Re-check: review r396, sized to the text fixes. Order (main, 2026-12-27, `vector-loop-r62-order`): R-62 first if its timings say yes, then the wrapper, then the vector rows; if R-62 is dropped, the wrapper first. Building may overlap; landing may not. U1 (the shared relation, 0 bytes move) comes before the wrapper. No code yet.
Evidence: rev 0's `docs/dev/lanes/r64des_evidence/`, rev 1's `docs/dev/lanes/r64des2_evidence/`, rev 2's `docs/dev/lanes/r64cut_evidence/` (all re-used) and rev 3's `docs/dev/lanes/r64rev3_evidence/` (new); every number names its command there or here.

**Changelog.**
- **rev 3** (r64rev3, answering r395). The relation is ONE table, `memfn/src/formlevels.def`, with a member x column table and its NULL rule (§3.2 H2). vrun, mfind and the walk form are walked by `kit_walk`; V and vany keep their own walkers over their rows of the same table, as a noted deviation with a register row. The wrapper is a FUNCTION SLOT over the chosen search row, with its deny as that slot's `opt` and the plan holding both rows (§3.2 H3, §3.4.3; R5 (a)). There is one level-block writer and one token writer for FUNC, V, vany and the walk form, and the fit test is generalised at U3 (H6). V's block writers are split into a membership writer and a reduction, and the walk form takes V's `bb` lookup for the q16 bit (H5). The range enumerator is extracted from `kit_set_test` (H5). Every level row has `rungs`: w32 names w16, so there is one w32 text and a four-value `MEMFN_FORMS` set (§3.4.4, §4.2). The entry line's two clauses are each planted (§4.3, S5668). U1's check gains a render diff of the G2 generators (§9.1). The timing marks are reshaped (§7), main's five r395 answers and `vector-loop-r62-inside` are folded in (§9, §10), and the file lists, register and quotes are corrected.
- rev 2 (r64cut, cac03afbe): cut to (A); the function byte for byte; 52 of 143 movers; units in main's order.
- rev 1 (r64des2, 3213a13d5; answering r390): the homes H1-H5, four placements by bytes, vany's loop shape.
- rev 0 (r64des, 03c0d5a0f).

## 1. Goals

| # | goal | who benefits | measurable form |
|---|---|---|---|
| G1 | At a window site whose stop is found by a byte loop, a `-fmemfn-simd` artifact finds the stop faster than the yardstick | a caller who opts into SIMD (D210) and searches text where stops are rare | SIMD-on over yardstick, at most 0.70 on text without a match and 0.90 on natural text, pooled by pattern (PROPOSALS until the rule is frozen, main 19:05) |
| G2 | No regime gets much slower, R-64's two in particular: stops close together, and short calls | the same caller | no cell over 1.10 on natural text, no mean over 1.03 on packed near misses; short calls (0-15, 16-63 bytes) as an ABSOLUTE delta per call against the null's band (D144 add. 1), never a ratio (PROPOSALS) |
| G3 | The default artifact moves ONCE, by the wrapper (D240), and the move costs no caller time | every caller who does not opt in (D210) | the wrapper's movers manifest equals its census (§3.5, counted at the build), answers identical, and its timing (§7.1) LANDS by the frozen rule; every pattern it slows, by any margin past the null's band, is listed to main for the owner (D240) |
| G4 | The step is ONE function the plan names and the emitter writes (D240's general rule; architecture.md row 61): scalar, table and vector are bodies of it, found in the homes that already exist | the next kit worker; E-stmt's walks and E-find's other search rows later (§3.4.6, §3.7) | one function-slot row over the chosen search row, its level rows in the ONE (form, level) table, one deny per level plus the slot's, `MEMFN_FORMS` tokens. No second loop writer, no second level table, no second block or token writer |

In a conflict G3 beats G2, G2 beats G1, and G4 beats size. **Not goals:** a SIMD default (D210); the choice of WALK itself (R7w); the scalar table row (R-62/D238, which keeps its own rule); E-stmt's walk arms (`vector-loop-groups`, answered: a follow-on, §8); K249; reopening the set-FIND default question (`walk_vs_v1_record.md`).

## 2. Why no form is taken today

**The premise test re-run at 7fa61bcd2** (`r64des_evidence/premise.sh WORKTREE OUTDIR`, build `make CC=gcc-16`, output `r64des2_evidence/premise_7fa61bcd2.out`; reproduced by r395 at cb806fa9b, 48 of 48 line for line): each of the six R-64 patterns, with groups and with `--no-captures`, at the default and at `-fmemfn-simd=x86-64`, `x86-64-v3` and `armv8-a`, with `--features all`. **48 of 48 artifacts stamp `MEMFN_FORMS "none"`.** The control is live: `\d{30}` stamps `span-vector@q16` at armv8-a and `span-vector@w32` at x86-64-v3 (`build/pcrec -p rx --features all --no-captures -fmemfn-simd=T -o OUT --pattern '\d{30}'`; again at 0137a36a1 by `r64rev3_evidence/g2_gen_render.sh`, `r3_render_reach.txt`).

The cause is rev 0's, unchanged, and r390 held it (36 trace compiles):
1. The FIND has no SIMD row. fd row R7w picks WALK. On E-find the only renderer row keyed by WALK is B-walk (`window_ren.c` `ren_search[]` `RB_WALK`), whose text `wf_b_walk` (`window_find.c:88-94`) is scalar.
2. The byte-table instructions serve the CHECK only (the V span, `window_vform.c`).
3. At target `x86-64` there is no byte table (SSE2 only).

With groups, four of the six reach E-stmt's composer arms, not B-walk (rev 0 §2's table, held by r390). The row reaches 2 of the 6 as written and 5 of the 6 without groups.

## 3. ARCHITECTURE

### 3.1 The conflict, and how D240 settled it (r390 F1, F2, F12)

B-walk's text is a piece in the middle of ONE line. The kit writes the line: E-find's whole search is the statement expression `wf_find_expr` builds (`window_find.c:254-280`), inside the statement frame `wf_frame` (`window_text.c:262-303`). Between the SIMD-off text (OFF) and the SIMD-on text (ON), the contract admits whole bracketed lines plus two asides: the replaced call line, one `return <fn>__body(..);` per selector (`docs/spec/limits.md` §8.3¶1; C18 (c), `tests/memfn/simd_floor_check.py`), and the moved header line (`docs/spec/match_api.md` §6.3.10¶15). pcrec's StrBuf refuses a bracket opened or closed mid-line (`src/core/sb.c:248-272`).

So a vector step cannot sit in the line itself without a new kind of guarded text. The owner's rulings already prescribed the way out, and D240 made it the rule:
- D155 item 6's AMENDMENT: "The SIMD-off artifact routes through the helper too — a one-time, measured byte move and abi event — so the floor rule stays exact." (Its "abi event" predates D207; read through D207 the wrapper takes no step, §5.)
- D201 add. 2 ("the function goes inline so it's just code organization? If that's true I don't have a problem with that") and add. 5 ("Policy is inline wrappers where possible").
- **D240:** "vector loop placement: yes. this is what i thought we were doing." The loop moves into an always-inline function at every layer, SIMD off included, landing only after a timing of the default output; and, as a GENERAL RULE, each planned search step is written as its own function, an exception needing a measurement.

Under (A) the piece in the line becomes one plain call at every layer. The level choice is the selector's, at file scope, through the EXISTING replaced-call-line aside. There is no new guarded-text kind, no seam step and no StrBuf change.

**Pre-existing drift (r390 F12), filed by main as K264:** the replaced call line is not compensated in the quoted lengths today (`\d{30}` at 56149479f: 18966 bytes at OFF and x86-64, 18929 at armv8-a, 18931 at x86-64-v3; r395 at cb806fa9b: 18967 / 18930 / 18932 / 18967), so limits.md §8.3¶1's last sentence does not hold. (A)'s vector unit adds replaced call lines of the same kind. Its quoted lengths are exact once K264's repair is. K264 is main's and is not this design's to fix. The wrapper moves K264's figures by its own bytes (§3.5); their differences do not move.

### 3.2 HOMES (r390 F8-F11, F16; r395 R2, R5, R6, R8, R10): decided before any unit

**H1, the loop writer: ONE, vany.c's kernel generalised (F8).** `mf_kernel_find_any` (`memfn/src/vany.c`) already has the vector bodies' contract: "returns the least i in [pos, n) with subject[i] a member, else n" (vany.c:33-35) and "every function reads only [pos, n)" (vany.c:41). Its text has the seam's shape: `<fn>__body`, one `<fn>__<stamp>` per admitted level, each falling to the next lower one, and a `kit_selector` selector (vany.c:24-35, :196-222). Its loop is the one this form needs (§4.3): the entry test first, whole blocks, then ONE unmasked overlapped final block (vany.c:50-56).
- **Decision:** vany.c's level writer becomes THE set-find kernel. `mf_kernel_find_any` stays its stand-alone entry, byte-identical (checked by §9.1's render diff, not by `run_g2_any.py`, which checks answers). This form's level bodies are that kernel rendered with the site's names. There is no second loop. R-53 (multi-position byte-set find, k = 1) and E-stmt's walks (§3.4.6) are the same kernel's next clients.
- **The kernel's columns, and the unit that builds each (r395 R2 last clause):**

| column | today | built in | its first non-vany client |
|---|---|---|---|
| membership writer (per algorithm: eq-OR, bitmap, truffle, ranges) | eq-OR in vany.c (`vany_mask`, :150-161); bitmap and truffle inside V's block writers (`vs_tbl_b`, `vs_nib_b`) | U1 splits bitmap and truffle out of V's block writers (H5; 0 bytes); eq-OR stays vany's; ranges in U3 | V (U1); the walk form (U3) |
| reduction (first member lane, or all lanes members) | first lane: vany's `__builtin_ctz(m)` (vany.c:182, :189); all lanes: V's reductions (`vminvq ... == 255`, `movemask(...) == 0`) | U1 (V takes "all lanes", vany "first lane") | V (U1); the walk form (U3) |
| lane-mask facts: mask type, ctz builtin, lane shift | vany hard-codes `unsigned` / `__builtin_ctz` / 0; mfind's `mfind_lv` (vrun.c:551-566) holds the same three as data | U1, as the relation's mask columns (H2); vany reads its row's | the walk form's q16 row (`unsigned long long`, `__builtin_ctzll`, 2; U3) |
| offset d (positions from the candidate) | none (vany's position is its argument, d = 0) | **U3**, with its client and G2's d > 0 / d < 0 cases (r395 R3: a d != 0 path has no client before U3) | the walk form |
| names (subject, length, position) | vany hard-codes `subject`, `n`, `pos` (vany.c:130, :174, :208) | **U3**, with its client; the render diff re-proves vany's bytes there (§9.3) | the walk form (`S`, `N`, `C`) |
| head attributes | vany's `static inline size_t` (vany.c:130) | **U3**, with its client | the walk form (`always_inline`) |

  U1 builds only columns whose values a member holds today. The three U3 columns have no client before U3 (D77). U3 widens vany.c's writer interface by them and re-proves vany's bytes by the same render diff.

**H2, the level rows: ONE (form, level) table, built first (F9; r395 R2).** neon_v.md §4.8 names the family of four spellings of "which levels does form F serve, by what writer": vany's `vany_levels`, vrun's and mfind's `mf_formdecl` rows, and V's level table. Its D77 trigger ("the first form OTHER than V that gains a second family's level ... or a fifth member of the family") fires by both clauses here. **Decision: build the general form first (unit U1), as ONE table.**
- **The table:** `memfn/src/formlevels.def`, one `MF_FORMLV(...)` row per (form, level), beside `levels.def` and `levels_c.def` (neon_v.md §4.8: "owned beside levels.def"). It is compiled into `memfn/src/levels.c` as `const mf_formdecl mf_formlv[]`, with an index enum `FLV_<NAME>` generated from the same lines, as `levels_c.def` generates `LC_*`: there is no second hand-kept list. The row type is `mf_formdecl` (`memfn/src/kit.h:1046-1064`), widened by the columns below. Each member file keeps its writers and predicates (extern, `MF_NS`) and names its rows by `&mf_formlv[FLV_...]`. `fn_rows[]`'s PREFIX entries (ofsskip.c:546-555) point there in place of `&vrun_w32_decl` and the rest.
- **The NULL rule:** a NULL pointer column, or 0 in a count column, means "not read: the walker asks no such question of this row". It never means "any". A level a form has no row for is not served, and the form renders its body (§4.8's absent-row semantics). The `*_levels` masks (`vrun_levels` vrun.c:203, `vany_levels` vany.c:111) are deleted: the rows are the served set.
- **The typed input:** `applies` and `render` take `const void *x`, the member's own walk input. Every input whose rows `prefix_holds` asks embeds `mf_lvin { const mf_site *site; const mf_pred *p; const char *body_row; int brackets; }` as its FIRST member. `fn_in` (kit.h:1075-1094) gains it, and its existing `site`, `p`, `body_row`, `brackets` fields move into it (byte-neutral). `prefix_holds` (ofsskip.c:525-535) reads only `mf_lvin`.
- **The member x column table** (at 0137a36a1; a value in `code` is today's, moved unchanged):

| column | vrun (w16, w32) | mfind (w16, w32) | vany (w16, w32) | V (w32, q16) | WV (w16, w32, q16; U3) |
|---|---|---|---|---|---|
| name | `vrun-w16`, `vrun-w32` | `mfind-w16`, `mfind-w32` | `vany-w16`, `vany-w32` (new names; no options.def row) | `span-vector-w32`, `span-vector-q16` (`-w32` a new name; no options.def row) | `walk-vector-w16`, `-w32`, `-q16` |
| form (`MEMFN_FORMS` stem) | `vrun` | `mfind` | `vany` (no token: unrouted) | `span-vector` | `walk-vector` |
| level | `LV_X86_W16`, `LV_X86_W32` | the same | the same | `LV_X86_W32`, `LV_A64_Q16` | `LV_X86_W16`, `LV_X86_W32`, `LV_A64_Q16` |
| opt (the deny, an options.def row) | `vrun-w16`, `vrun-w32` | `mfind-w16`, `mfind-w32` as today (a name with no options.def row: the walk's deny test reads it, no caller spells it; unchanged) | NULL (vany.c:16-18: no deny where no caller can be slower) | w32 NULL (neon_v.md §14 F-4), q16 `span-vector-q16` | `walk-vector-w16`, `-w32`, `-q16` (§4.6) |
| over | `{ "fn-pair" }` | `{ "fn-mfind" }` | NULL (no BODY slot: its body is its own loop) | NULL (its body is the wrapper's) | `{ "B-walk", "B-walk-table" }` (the chosen search row, §3.4.3) |
| rungs | w32: `{ "vrun-w16" }` | w32: `{ "mfind-w16" }` | NULL (its walker renders every admitted row, vany.c:24-31) | NULL (one level) | w32: `{ "walk-vector-w16" }`; w16, q16: none (§4.2) |
| insn (kit.h's `MF_I_*`, read by levels.def's `forbid` test) | `VRUN_INSN` | `MFIND_INSN` | 0 (its walker reads no class; the eight classes today, kit.h:1011-1018, name no OR) | 0 (likewise; C9 keeps V's own `pshufb`/`tbl` cell) | per row, the union of its writers' classes. U3 adds the classes they need to kit.h's enum (OR, SHUFFLE, XOR, TABLE, TEST, SUB, MINU), each read by `forbid` and by C9's -O0 map (§6) |
| reach | `reach_w16`, `reach_w32` | `mfind_reach_w16`, `_w32` | NULL | NULL (V's K >= 16 stays a SAFETY precondition, a `kit_fail` in its writer, window_vform.c:235-238, never a decline) | NULL (the entry test takes short calls, §3.4.4) |
| guarded_max | 2400, 2800 | 1400, 1500 | 0 (no bound declared: unrouted, no stamp reads it) | 1700, 1300 (`tests/memfn/simd_bounds.tsv` today, pinned equal, §9.1) | measured at U3 over G2's space, FUNC's rule (vrun.c:430-445) |
| contract | `vrun_w16_ct`, `vrun_w32_ct` (moved from `fn_row.ct`) | `mfind_w16_ct`, `mfind_w32_ct` | NULL (no site to gate) | NULL (V's level choice is ungated today; a contract would trace and could decline at an INLOOP site, moving bytes) | a SIMD row's contract of vrun's shape over the E-find site |
| applies | `vrun_applies` | `mfind_applies` (the fit test) | NULL | NULL | `wv_covers` (§4.2's "covers") and the fit test (H6) |
| render | `vrun_render` | `mfind_render` | vany's level text (`vany_level`'s body) | V's block writer at that level (`vs_nib_b`, `vs_tbl_b`, after H5's split) | the kernel at that level (H1) |
| npos | 1, 2 (`ops_of[]`'s, vrun.c:185-192; D147 add. 16) | 0 | 0 | 0 | 0 |
| mask type, ctz, ones, lane shift | NULL (vrun's text keeps its own) | `mfind_simd[]`'s (vrun.c:563-566) | `unsigned`, `__builtin_ctz`, NULL, 0 | NULL (an all-lanes reduction reads no lane) | w16, w32: `unsigned`, `__builtin_ctz`, NULL, 0; q16: `unsigned long long`, `__builtin_ctzll`, NULL, 2 |
| **walker** | `kit_walk` over `fn_table`'s PREFIX slot (`fn_select`, `fn_rungs`, ofsskip.c:598-660) | the same | **its own**: `mf_kernel_find_any`'s loop over its rows the target admits (vany.c:230, :262-266) | **its own**: `vs_level_of` (window_vform.c:202), first match over its rows | `kit_walk` over `wv_table`, a `kit_table` whose rows are the form's (§3.4.4) |

- **ONE walk, and the noted deviation.** The kit's one first-match walk is `kit_walk` (compose.c:113): deny, gate and trace come with it. vrun, mfind and the walk form use it. **V and vany keep their own walkers over their rows of the ONE table, and only their DATA moves.** This is a NOTED DEVIATION from neon_v.md §4.8's "one walk". The reasons: vany has no site, so a gate has nothing to read; V's x86 row has no deny, and a contract plus trace would add MF_TRACE records and could decline V at an INLOOP-policy site (vrun's SIMD contract serves NONE and SIZE only, vrun.c:780), which moves bytes in a 0-byte unit. PROPOSED register row (4), §3.7: "V's and vany's level walkers beside `kit_walk` over the one (form, level) table. Trigger, V: its next level row or an x86 deny (neon_v.md §14 F-4). Trigger, vany: its routing (row 51's event)."
- **The fact columns (§4.8):** taken. vrun's `npos` and mfind's `vw/shift/mtype/ctz/ones` (`vw` is the level's, levels.def) move into the rows, so neither keeps a second per-(form, level) table. `mfind_swar` (the BODY's SWAR word) is a BODY fact and stays in vrun.c.
- **Spellings (register row 44):** vrun's and vany's `ops_of[]` move to `levels_c.def`'s cells in U1. Their files change in U1 for a reason, which is levels_c.def's own rule (its header, :10-12). Every op they spell has a cell already: TYPE, SET1, LOAD, AND, OR, CMPEQ, MOVEMASK at LV_X86_W16/W32 (levels_c.def:53-72; r395 held this for vany's six). The walk form's spellings go there in U3 (§4.2).
- §4.8's last item, "B-s2's level choice and block-open", is H6's.

**H3, the wrapper: a FUNCTION SLOT over the chosen search row (F10; r395 R5 (a), the kit's R0).** FUNC's `fn_rows[]` BODY/PREFIX shape is the house shape for "packaging over a chosen body" (ofsskip.c:290-304): the BODY row is chosen FIRST, and the PREFIX walk is handed it. The wrapper follows that order, and is not a competing first-match row:
1. `ren_find` picks E-find's search row exactly as today: B-walk, or R-62's B-walk-table. The plan records it (`wf_plan.srch` window.h:230, `wf_fx.srch` :289).
2. THEN the function slot is walked: `ren_fn[]`, a `kit_table` with ONE row in U2 (`walk-fn`), whose `opt` is `walk-vector`. So the deny, the gate and the trace are `kit_walk`'s. The trace prints DENIED for the deny, where a deny tested inside a predicate would show only as a row not taken.
3. The row holds where the chosen search row's new `fn` column says "its find is a function" (`REN_FN_WALK` on B-walk and B-walk-table; `REN_FN_NONE` on B-memchr, B-pair, B-hors and the E-stmt rows) and the define sink exists. That column is how E-find's other search steps join later, one value each (§3.7 row 61). The predicate never re-asks the rows below it.
4. The plan records the slot's row beside the search row: `wf_plan.fn` / `wf_fx.fn`, NULL where the slot is empty. That is today's text, the statement as before.

The level rows (H2) are PREFIX-like rows whose OVER is the chosen SEARCH row's id, read from `mf_lvin.body_row`. `__body` is that search row's own `find` text, so it cannot drift from that row.
- *B-fn (RF_FN) is the precedent, not the route.* B-fn already writes a whole E-find search as a file-scope function at EVERY layer (`ren_fused[RF_FN]`, `window_ren.c:207-214`; D155 per the `b_fn_holds` comment, `window_ren.c:77-85`). It replaces find, check and resume, and holds only where the plan IS the offset-skip function's predicate with a PAIR body. The wrapper replaces the FIND alone.
- *R-62's predicate opening* (`ren_x`, a predicated search row, `wf_ren_check`'s below-row rule; walk_table.md) is R-62's own, for its own row. The wrapper needs none of it under (a).

**H4, the finder's SIMD-layer axis: kept dead, with a register row (F11).** `fields.def:168-169` (L_W16, L_W32), the LINER templates and `fd_w64_built` (finder.c:46, :80) declare a layer axis for the FIND's PICK. Both askers set `q.ff.layer = CL_L_OFF` (finder.c:715, :900), and it has no q16 class. This form does not change the pick: WALK stays WALK at every layer, and the function renders it at a level. **Decision:** the axis is not this form's key and stays dead. PROPOSED register row (3): "the finder's layer axis (L_W16/L_W32, LINER, `fd_w64_built`) is declared and unread; trigger: the first SIMD form that changes the PICK at a layer (W64), which must also add a q16 class" (`vector-loop-layer-axis`).

**H5, the membership pieces: one source each (F16; r395 R8, R10).**
- *The lane-membership writers (R8):* V's block writers ARE the per-algorithm membership tests followed by an all-lanes reduction: `vs_nib_b` (window_vform.c:103-133, truffle) and `vs_tbl_b` (:149-181, bitmap). U1 splits each into its membership writer (truffle: the two shuffles, the 0x80 flip, the high-nibble bit; bitmap: `vqtbl2q_u8(t, x >> 3)` with the bit by `vqtbl1q_u8(bb, x & 7)`, `vtstq_u8`) and its reduction (all lanes, V's). The kernel (H1) reads the same membership writers with the first-lane reduction. V's bytes do not move (0 bytes).
- **The q16 bit is V's `bb` lookup, not a variable shift.** One primitive answers "the bit of x & 7 in a lane". Checked in candidate terms (`r64rev3_evidence/wv_cand.sh OUTDIR`, gcc-16 -O2 on arm64, `wv_cand.out`): §3.4.4's q16 body with V's `bb` lookup and the first-lane reduction gives **0 mismatches of 8,378,880 cells** against the OFF loop in all three layouts (guard after, guard before, guard after plus the poison). Rev 2's `vshlq_u8` and its `vreinterpretq_s8_u8` cell (r395 R9) are dropped. The `bb` load is one more 16-byte table load per find; §4.4 prices it, and U3's rule times it.
- *The tables:* the bitmap and the truffle tables come from ONE shared function per algorithm, moved out of `vs_tbl_b`/`vs_nib_b` and `vs_set_bitmap` (window_vform.c:212-218) in U1, byte-identical for V.
- *The ranges (R10):* `kit_set_test` (generic.c:113-137) PRINTS `(byte >= lo && byte <= hi) || ...` and returns no ranges. U1 extracts its range loop as `kit_set_ranges(set, lo[], hi[], max)` (the maximal ranges in order, and their count), and `kit_set_test` becomes that enumerator's text writer (0 bytes). WV-w16's writer (each `(lo, hi)`) and its covers() (the count against `WV_W16_RANGES`) read the enumerator. So do R-62's compare sum (a sum over the same ranges: 1 at an edge or for one byte, else 2) and the existing callers. There is no second walk over ranges (walk_table.md's rule). If R-62 lands first with its sum output, U1 extracts the enumerator under that sum.
- *C-table sites:* a C-table site (pcrec offers a table, `w->table[stop_ix] != 0`) is wrapped like any other: its `__body` names pcrec's file-scope table, as B-fn's function does through `ofs_site_table_name`. Whether a level row takes it is U3's count. The census population has none: 0 of 143 B-walk pieces index a table (`grep -l -E 'while \(rx_mf1_c( \+ [0-9]+)? < rx_mf1_n && !\(rx_[a-z0-9_]+\[' OUTDIR/*/p.c | wc -l` over `a1_census.py`'s OUTDIR).

**H6, the per-site function's block, token and fit writers: one each (r395 R6, the kit's R0).** Three "function with level bodies" writers exist today, and the walk form would be the fourth: FUNC's `ofs_fn_render` (ofsskip.c:891-907), vany's `mf_kernel_find_any` (vany.c:225-271) and V's `wf_span_v_define` (window_vform.c:278-306). Each spells its own bracket open, include report and token (the bracket opens at ofsskip.c:797, vany.c:172, window_vform.c:294; the token at ofsskip.c:829-831, window_vform.c:304).
- **U1 builds two writers in `levels.c`:**
  - `kit_level_block(o, includes, lv, text, ctx)`: it opens the bracket, ORs the level's header bit into `*includes`, has `text` write the block's functions (each ending `}\n`), writes the blank line and closes the bracket;
  - `kit_note_form(forms, form, lv[], n)`: it writes `<form>@<stamp>[+<stamp>..]`, comma-joined (match_api.md §6.3.10).

  FUNC, V and vany call them. The walk form calls them in U3.
- **0 bytes, by reading; the build is owed to U1:** the patch is `r64rev3_evidence/r6_shared_writers.patch`, written by `r6_make_patch.py TREE OUT`. Each block's trailing blank line moves from the member's text into the writer, so the same bytes are written in the same order. vany's `*includes` gets the same bits. The token's grammar is unchanged. **It was not built here:** `scripts/borrowtree` refuses on this Mac, because `/var/tmp` is a link (`borrowtree: refused, nothing done: /var/tmp/pcrec-claude: Not a directory (a link, or not there)`, and with the resolved path, "neither /var/tmp/pcrec-claude nor a test root under its scratch/"; `r3_render_reach.txt`). BOILERPLATE says to report such a refusal, never to route around it. **U1's rule (the kit's R0):** U1 takes the two writers if §9.1's render diff and the identity sweep show 0 bytes. If either shows a byte, U1 keeps them per form, and register row 44's "left" half (block-open, include report, token) stays with its trigger, "the walk form's U3 rows".
- **The fit test** (`ofs_fn_fits`, ofsskip.c:760-772) renders with FUNC's `fn_head` / `fn_call_line`, so it cannot bound a WV helper. It is generalised over head and call callbacks (`kit_selector`'s `kit_sel_line` pair, kit.h:1274) **at U3**, where its second caller arrives. FUNC's call is byte-neutral. After that, WV's `guarded_max` is a bound by construction (§4.6).

### 3.3 Who writes the statement (r390 F3)

| text | writer (file:line) | sink path |
|---|---|---|
| E-find's statement expression (the B piece in it; under (A), the call) | the kit: `wf_find_expr` window_find.c:254-280, `wf_find_b` :124-132 | the USE sink pcrec passes, `pcrec_memfn_use` memfn_sites.c:999-1004 |
| the statement frame (`result = (...)`, the NOP guard, the on_miss test) | the kit: `wf_frame` window_text.c:262-303 | the same |
| file-scope text (under (A), the function, its level bodies, the selector, the tables) | the kit: E-find's define `wf_find_define` window_find.c:297-312 | the DEFINE sink |
| the brackets | pcrec: `pcrec_sb_simd_open/_close` sb.c:248-272, offered by both sinks (memfn_sites.c:474-475) | — |
| the cover host (the hooks `s`, `n`, `lo`, `result`) | pcrec: `pcrec_cover_site` known.c:738 | — |

There is no pcrec use writer. The kit writes the statement and the file-scope text. E-find's define already writes file-scope text into the artifact today: V's span functions (`rx_mf1_vs0__body`, `rx_mf1_vs0` at file scope in `build/pcrec -p rx --features all --no-captures -o OUT --pattern '\d{30}'`) and D-hors's shift table.

### 3.4 Placement (A), worked fully

#### 3.4.1 The function

There is one function per E-find site whose function slot holds (H3). `<H>` is the site's stem `<prefix>_mf<handle>_` (the names every E-find identifier takes, `window_find.c` header). `S`, `N`, `C` are the site's own subject, length and candidate names (`rx_mf1_s`, `rx_mf1_n`, `rx_mf1_c` at the first site of prefix `rx`).

| name | signature and attributes | text |
|---|---|---|
| `<H>wv__body` (`rx_mf1_wv__body`) | `static inline __attribute__((always_inline, unused)) size_t <H>wv__body(const unsigned char *S, size_t N, size_t C)` | the chosen search row's find text, byte for byte, then `return C;` (§3.4.2) |
| `<H>wv__<stamp>` per rendered level (`__q16`, `__w16`, `__w32`), U3 only | `static inline __attribute__((always_inline)) size_t ...(const unsigned char *S, size_t N, size_t C)`, bracketed | H1's kernel at that level (§3.4.4, §4.3) |
| `<H>wv` (`rx_mf1_wv`), the selector | `static inline __attribute__((always_inline)) size_t <H>wv(const unsigned char *S, size_t N, size_t C)` | `    return <callee>(S, N, C);` by `kit_selector`, callee the top rendered level, else `__body` |

- The parameters keep the site's names, so the body's interior is the loop's own text (V's precedent: "The parameters keep the walk's own names, so the body's text is the walk's, unchanged", `window_vform.c` `wf_span_v_define`'s header). `__body` is `unused` so its head is one line at every layer (C18 (c)'s reading, as V's).
- One wrapper per site: an E-find statement holds one B piece (`splice.py`'s assertion over the 143, and walk_table.md's count: "no artifact has two byte loops at all" over 7,637 patterns).
- **Where it is emitted:** E-find's define (`wf_find_define`), at file scope, through the DEFINE sink, ahead of the matcher function, as V's span functions are today. The search row's own file-scope text is written first (R-62's `<H>st[256]`, where B-walk-table is the chosen row, by R-62's `define` column).
- **Which kit file renders it:** `memfn/src/window_find.c`: the call `wf_fn_call` and the function `wf_fn_define`, the function slot's find and define. The slot table `ren_fn[]` lives in `window_ren.c`. The level bodies' text comes from vany.c's kernel (H1), the blocks and token from H6's writers, and the selector from `kit_selector` (`ofsskip.c:693`).
- **The call** replaces the piece in the statement at every layer: `C = <H>wv(S, N, C); ` (`rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c); `). It is the same at every layer, so the statement line never differs between OFF and ON.

#### 3.4.2 The OFF body, byte for byte against today's loop

Today (`wf_b_walk`, window_find.c:88-94) the piece is `while (P < N && !(T)) C++; `, where P is `C` or `C + d` (`wf_at`) and T is the stop's member test (`wf_member`). Under (A):

    static inline __attribute__((always_inline, unused)) size_t rx_mf1_wv__body(const unsigned char *rx_mf1_s, size_t rx_mf1_n, size_t rx_mf1_c)
    {
        while (rx_mf1_c < rx_mf1_n && !(((rx_mf1_s[rx_mf1_c] >= 48 && rx_mf1_s[rx_mf1_c] <= 57)))) rx_mf1_c++; 
        return rx_mf1_c;
    }

(`\d{8}`, `--no-captures`, from `a1_census.py`'s splice; the piece's own trailing space is kept.) The interior line is `wf_b_walk`'s output, unchanged: the kit renders the chosen search row's `find` into the function with the same `wf_rc` names, so there is no second text to drift. The OFF body IS byte-identical in the function's interior.

**The function's contract** is the loop's exactly. It returns the least C' >= C with P(C') < N and T(C'). Failing that, where P(C) < N, it returns the C' with P(C') = N (that is N - d). Otherwise it returns C itself. Every level body returns that same value for every input (§3.4.4), so the selector's value never depends on the level.

**Answer identity of the call:** `C = <H>wv(S, N, C)` assigns what the loop left in C, so the statement's every later read of C is unchanged. The function reads only S, N, C and file-scope tables, nothing of the frame (no F, no bound, no hook). r395 held this: 15 real shapes x 4 variants with 0 mismatches, R-62's text as the body included, plus a synthetic d = -2 run of 7,300,570 cells.

#### 3.4.3 The function slot and its deny

- **The slot (H3):** `ren_fn[]` in `window_ren.c`, a `kit_table` walked once by `kit_walk` per E-find define, AFTER `ren_find` has chosen the search row. U2 gives it ONE row:
  - id `walk-fn`, opt `walk-vector`, contract E-find's (a frame row's shape);
  - predicate `fn_walk_holds(x)`: the chosen search row's `fn` column is `REN_FN_WALK`, and the define sink exists;
  - find `wf_fn_call` (the call); define `wf_fn_define` (the function, after the search row's own define);
  - libc 0, head and skip are the search row's.

  The row adds no WPATH path segment, so every WPATH id stays (`window_frame.c:265-266` builds it from the frame and search rows, and `tests/memfn/d27_frame/d27_frame.c` reads it). An empty slot (denied, or a search row whose `fn` is `REN_FN_NONE`) renders the statement exactly as today.
- **The columns it adds (r395 R5):** one, `fn` on `ren_search_row` (window.h:306-318), positioned LAST, after `skip` (and after R-62's `define` where R-62 has landed). E-find's rows are POSITIONAL initializers (window_ren.c:138-153), and S2982's `SAB_BEFORE` quotes RB_PAIR's initializer line byte for byte, so only a last column leaves that line unchanged. U2 adds no `define` column: the search row's own define is R-62's column, "if absent, R-62 adds it" (walk_table.md's row table). The wrapper's file-scope text is the slot row's define.
- **The plan holds both rows:** `wf_plan.fn` and `wf_fx.fn` beside `.srch`, written by the one `kit_walk` call. The level rows read the chosen search row's id from it (H3).
- **The deny:** `memfn/src/options.def` row `MF_OPT("walk-vector", MF_OPT_DENY, MF_B_ANY, MF_L_SCALAR, ...)`, `--memfn=no-walk-vector`, read as the slot's `opt` column by `kit_walk` (`kit_row_denied`, compose.c:75-79). It takes layer scalar on `span-vector`'s precedent (options.def:170-181: the deny is "LIVE at both settings" and "restores the bytes of the build before the vector span at every layer, level and target"). It is the wrapper's alpha OFF arm (D144 item 4, options.def's header). It empties the slot at every layer and target, and so also denies every level row, since no function is written.
- **Its class (r395 R31, [KIT-DENY-CLASS]):** the trigger "the next `MF_OPT_DENY` row" FIRES at U2 (`walk-vector`) and at U3 (three level denies). Considered, not bundled: all four are CALLER-FACING under D195 as D212 add. 3 extends it, since the wrapper and each level can be slower, which is what §7 times. That is a sentence in their rows, not a change of mechanism. The other rows stay with [KIT-DENY-CLASS].
- **Its caller line (D174, D147 add. 8.3 (b)), what the caller turns off:** "a window search finds its stop through one inlined step at every setting, and with the SIMD layer on, a block search where the target admits one; denied, the build before this step, byte for byte (its `abi` digits aside), at every setting, level and target".
- **Trace:** `kit_walk`'s own records for the slot (`sel` `wfn`), and the FDROUTE line keeps `ren=B-walk` (or `B-walk-table`) and gains ` fn=walk-fn` (`memfn/docs/trace_format.md`'s FDROUTE paragraph). **Stamps at OFF:** none. `MEMFN_FORMS` gains a token only where a level body is the selector's callee (U3), as `span-vector`'s wrapper stamped nothing at abi 110 (`docs/dev/history/abi_changelog.md`, R-47 unit U2).

#### 3.4.4 How each SIMD level supplies a body (U3)

A level body is H1's kernel at that level, with the site's offset d in its offset column:

    static inline __attribute__((always_inline)) size_t <H>wv__q16(const unsigned char *S, size_t N, size_t C)
    {
        if (C + d >= N || N - (C + d) < VW) return <the next lower RENDERED level, else <H>wv__body>(S, N, C);
        <the level's table vectors>
        size_t i = C + d;
        for (; N - i >= VW; i += VW) { m = BLOCK(S + i); if (m) return i + first(m) - d; }
        if (i == N) return N - d;
        m = BLOCK(S + (N - VW)); return m ? N - VW + first(m) - d : N - d;
    }

(`+ d`/`- d` are dropped at d = 0, and written `- k`/`+ k` at d = -k. RAISE has put C + d at or past 0 before the loop, window_find.c:24-27.)

**It returns exactly the OFF value at every input.** Where C + d >= N, or fewer than VW bytes remain, the call falls to the next level and finally to `__body`, which IS the OFF text. Past the entry test C + d < N, so the OFF exhaust value is N - d, which both miss returns give. A hit at position p returns p - d, the least such C'. So G2's reference compares exact return values, and the kernel's "else n" needs no "max" case. r395 held it: spliced literally at q16 into 30 real artifacts (d = 0, 1, 2, 3, 9), 0 of 5,084,664 calls differed, and 0 of 24,487,680 cells in candidate terms at d -4..9. Rev 3's `bb` lookup gives 0 of 8,378,880 cells (`wv_cand.out`).

- **The ladder (r395 R4):** a level body falls to the next lower RENDERED level. Which levels render is the rows' `rungs` column, FUNC's rule (`fn_rungs`, ofsskip.c:646-660): the chosen row, then each rung it names that holds (kit_ask). WV-w32 names WV-w16, and WV-w16 and WV-q16 name none (§4.2). So at x86-64-v3 the ladder is `__w32` -> `__w16` -> `__body` where WV-w16 covers the set, else `__w32` -> `__body`.
- **The selector** is `<H>wv`. Its whole body is one call, and that call line is the one replaced per level: `return <H>wv__body(S, N, C);` at OFF, `return <H>wv__w32(S, N, C);` bracketed at ON. That is the EXISTING replaced-call-line aside (limits.md §8.3¶1, C18 (c)). It is admitted by D155 add. 1 Q-R9-10: "A function that does work never contains `#if`. A selector function's whole body may be the `#if` chain, one call per arm, and nothing else." No SIMD-only line enters a function that does work (r395 R29). Main's `vector-loop-body-line` reading ("no SIMD-only line inside a function body") was said of (B)/(C)'s in-statement lines, where it holds.
- The levels and their mask writers are §4.2's rows.

#### 3.4.5 With R-62 (the scalar table row, D238; not built)

The order is main's (2026-12-27, `vector-loop-r62-order`): **R-62 first if its timings say yes, then the wrapper, then the vector rows; if R-62 is dropped, the wrapper first.** Building may overlap; landing may not. The branch "R-62 lands after the wrapper" is dropped.
- **Branch 1, R-62 landed first:** its row B-walk-table sits in `ren_search[]` above B-walk, with its own predicate (R-62's opening) and its `define` column. Where `ren_find` chooses it, it is the search row the slot wraps. `__body`'s interior is then R-62's text byte for byte (`{ size_t H_k = H_c; while (H_k + d < H_n && !H_st[H_s[H_k + d]]) H_k++; H_c = H_k; }`, walk_table.md "The text"), and its `<H>st[256]` table precedes the function. R-62's own cursor is then redundant inside the function but harmless. It is kept so the interior stays R-62's timed text. **Main's rule for the verdict's carry-over (`vector-loop-r62-inside`, answered):** R-62's verdict carries over for every pattern whose machine code inside the function equals the code timed in the statement (same compiler and flags; the wrapper's census decides). Where the code differs, those patterns are timed again, old text against the row inside the function, by R-62's marks for its worst cells, before the wrapper lands. The wrapper's own timing of the default output (OLD = R-62's text in the statement) then covers the patterns both move (§7.1).
- **Branch 2, R-62 dropped:** the chosen search row is B-walk everywhere. S5667 is withdrawn.

#### 3.4.6 The function E-stmt's walks can call later (architecture.md row 61; r390 F8)

Architecture.md tier 2 under rule 3, row 61, is the noted deviation "search steps written as text inside another statement, not as their own function". It is known at `wf_b_walk` and at E-stmt's `pf_walk`, `pf_walk_bounded` (`memfn/src/pffind.c:296-320`: `while (lo[ + 1] < n && !T[s[lo]]) lo++;`). This design corrects the first. For the second it holds the function to a shape E-stmt can call later:
- the signature is frame-free (S, N, C in, the new C out), and the function reads nothing of E-find's frame;
- pf_walk's loop is this function's d = 0 case with a table test, and pf_walk_bounded's bound `lo + 1 < n` is the same loop over a length one shorter;
- the vector bodies are H1's kernel, the SHARED kernel (r390 F8), so an E-stmt instance renders the same kernel with its own names and set.

**Not designed here** (`vector-loop-groups`, answered): E-stmt's use is a follow-on, triggered when captures step 4 ([ENG-TDFA]) is switched on (main, Q-6: patterns whose groups sit at fixed places then take the DFA's search instead). E-find's other in-statement steps are counted under row 61 in §3.7.

### 3.5 What the default move costs, counted (no timing)

`r64cut_evidence/a1_census.py PCREC SPLICE_PY STOPSETS_TSV OUTDIR WORKTREE` was run at 29e9a9b83, with `make -s -j4 CC=gcc-16` first; `PCREC=build/pcrec`, `SPLICE_PY=docs/dev/lanes/r64des2_evidence/splice.py`, `STOPSETS_TSV=docs/dev/lanes/r64des_evidence/stopsets.tsv`. Its output is `r64cut_evidence/a1_census.tsv`, and `awk -F'\t' 'NR>1 && NF>=8 {n++; g+=$4; c+=$5; r+=$6; if($7=="ok")ok++} END{print n,g,c,r,ok}' r64cut_evidence/a1_census.tsv` prints `143 91 134 4 143`, reproduced byte for byte by r395 at cb806fa9b. It splices §3.4.2's text (`a1`) into each of rev 0's 143 byte-loop patterns at SIMD-off:
- **source:** +414 bytes a site, at every site. The moved piece is the same bytes, so the delta is the two heads, the braces, `return` and the call;
- **machine code moves (gcc-16 -O2, arm64, objdump of off against a1): 52 of 143** (91 the same). By offset: 44 at d = 0 and 8 at d > 0 (all 8 of the d > 0 sites move);
- **machine code moves (Apple clang -O2): 9 of 143** (134 the same);
- **answers:** a1 equals off on prose, dense, gap24 and none, 143 of 143 (a check of the splice, not a soundness proof);
- **against rev 1's splice:** a1 and rev 1's a0 have the same gcc-16 machine code on only 4 of 143. So rev 1's "139 of 143" counted its rewritten test, not the wrapping. Main's "Machine code moving on 139 of 143 patterns is why the timing comes first" (22:55) still holds as the REASON for the timing. The number is 52 at gcc-16 -O2 on arm64; its home is the kit's correction in `memfn/docs/responses.md` (the r395-ready notice, "CORRECTION to the figure main quoted").
- **Main's hand test agrees** where the patterns meet: gcc moves on `\d{8}`, `\d{16}`, `([.!?])\s`, `([[:upper:]]{2})\b`, `\b(\d{4})\b` and not on `([^a-z ])`; clang moves on none of these six (`grep -F` of each pattern in `a1_census.tsv`). `[A-Za-z0-9]` and `[aeiou0-9_]{2}[A-Z]` are not in the 143. Neither record names the hand test's box (D240: "Main's hand test, 8 patterns, `--no-captures`"; 19:22: "main's hand test, 8 patterns").
- **The cause, read from `\d{8}`** (`r64cut_evidence/asm_d8/d8.off.dis` against `d8.a1.dis`, gcc-16 -O2): gcc no longer joins the walk with the candidate loop. A stepped byte costs 8 instructions (a1 0x14-0x30) in place of 11 (off 0x10-0x28 plus 0xc4-0xd0). That is R-62's "own cursor" effect (walk_table.md) wherever gcc moves, and a scalar change only a timing judges (D233; §7).
- **The 2-3 compare patterns (r395 R30; [WALK-APART]):** the wrapper moves the patterns with two or three written compares, which D238 ruled "stay as they are" (`\b(\d{4})\b` is among the gcc movers above). Main re-scoped [WALK-APART] (`walk-apart-closure`): it stays open, and closes only if the wrapper's own numbers on those patterns show the repair. So the wrapper's census and its timing report those patterns as **their own group** (compare bands 2 and 3), and the owner report names them as [WALK-APART]'s population.
- **The wrapper's bytes count in every length decision (r395 R15):** they are program text at OFF, not SIMD-guarded. So they enter the two emitted-code caps, the size term's threshold and share (VM only, tuning.md §2.16¶1), the VM entry-shape knee and `--warn-emit-bytes`' quote (limits.md §8.2¶1, §8.3¶1). A pattern near an edge can change form at U2. The wrap identity check's declared shape shows that as an undeclared diff (§6). K264's figures are re-measured after U2.

Rev 1's bytes census (`r64des2_evidence/bytes_per_call.py`, Tables 1-2 of `bytes_summary.txt`, reproduced by r395) stands for the vector bodies' reach. Under (A) every trip is a function call, so (A) reaches 67.9 % of prose's stepped bytes, 69.8 % of C source's, 61.2 % of CSV's, 100 % of no-stop and gap24/gap100, and 0 % of dense, gap8 and the 0-15 band (trips shorter than one block). Those last regimes can only cost; §7 times them.

The census is of rev 0's 143 findwhy patterns, on the Mac. The wrapper unit's own census (U2, §9.2) counts the corpus and the bench patterns, per compiler and -O level, on both boxes.

### 3.6 Not taken (D240)

- **(B)** one replaced inline expression, mid-line: not taken, D240 ruled (A); it needed a mid-line guarded-text kind and a seam member.
- **(B')** the whole statement line rendered twice, OFF and ON: not taken, D240 ruled (A); it needed a replaced-line primitive in StrBuf and an `MF_SITE_ABI` step.
- **(C)** an ON-only pre-advance line in the frame: not taken, D240 ruled (A); it reached first trips only and left the default unwrapped, against D240's general rule.
- **Rev 2's first-match wrapper row** (`B-walk-fn` in `ren_search[]` with a look-down predicate): replaced by the slot (H3; r395 R5).

### 3.7 Ride-along register and roadmap triggers (r390 F15; r395 R11, R12)

| row | what | disposition under (A) |
|---|---|---|
| 19 | one first-row walker | **fires at U1** (a new declared table): considered. The relation is walked by `kit_walk` for vrun, mfind and WV. V's `vs_level_of` and vany's loop stay as the noted deviation, PROPOSED row (4) |
| 38 | `ren_fused` replaced by the table it second-guesses | **fires at U2** ("the next row added to ... E-find's renderer tables": `ren_fn[]` is a new E-find renderer table, and the `fn` column a new search-row column) and at R-62 (B-walk-table). Considered, not ridden: the slot wraps the FIND alone and leaves `ren_fused`'s B-fn as it is. Trigger kept, unchanged |
| 43 | KIT-WINSPLIT | stale: winsplit landed. No action (the register's owner closes it) |
| 44 | the per-level emission unit (spelling half, one selector writer; "level choice and block-open/include report are left, same event") | **rides at U1:** vrun's and vany's spellings go to `levels_c.def` (H2); the level choice is the ONE table (H2); block-open, include report and token are H6's writers, if U1's 0-byte check holds, else the left half stays with trigger "the walk form's U3 rows". Selectors stay `kit_selector` (one writer). The fit test rides at U3 |
| 46 | REACH from the declared tables | **fires at U1** (a new declared table): considered, not ridden. Its (i), "a check wants its REACH", is met by U3's plants with reach floors, which count cells in G2, not table REACH. Trigger kept |
| 47 | one deny mechanism at the seam (fires at the next `MF_SITE_ABI` event) | no event under (A): trigger kept |
| 48 | the renderer interface leaves the public structs | (A) touches no public struct: noted |
| 49 | formhash.c kept in libpcrec with no product caller | stands; U3 adds the form's hash entry |
| 51 | NOTED (ARV-14): vany.c kept with no product caller | **CORRECTED at U3:** the walk form's level bodies are vany.c's kernel, its first product caller. The row's status changes at U3's landing. vany's own entry stays unrouted |
| 56 | the membership family's choosers over `kit_set_test` | **fires at U1** (generic.c is edited: H5's range enumerator). Ridden for its range half: the enumerator is the ONE range source, read by `kit_set_test`, WV-w16 and R-62's sum. The choosers are not ridden: (A) does not edit `wf_frame`'s membership choice, and that trigger is kept |
| 61 | search steps written as text inside another statement ("the full list is not counted") | **counted, corrected at `wf_b_walk` by U2.** The other E-find members are B-memchr (`wf_b_memchr`, window_find.c:71-85), B-pair (`wf_b_pair`, :101-111) and B-hors (`d_hors_head`, :184-201). Each joins the function slot by its search row's `fn` column, and each trigger is "the first vector or table form of that step" (a SIMD memchr; a PAIR SIMD row on E-find; R-53 for a multi-position find). E-stmt's `pf_walk`/`pf_walk_bounded` stay open, with the follow-on's trigger (§3.4.6). The gate column's "an abi event" was corrected by main (`vector-loop-wrapper-abi`) |
| 6c, 7b, 13 | compile.c length readers; typed parts; string protocols | (A) adds none |

Roadmap triggers:
- **[MEMFN-ENTRYSINK]**'s first clause is MET under (A) at ON: gcc-16 reloads the table (`ldr q28`) at each find inside E-find's `for (;;)` (§4.4). Its second clause (a measured gain from a hoisting hand twin) is U3's rule's: the hoisted arm uses the E-find search row's LOOP STATE column (`b_pair_state`'s precedent, window_find.c:116-121), with no new sink.
- **[SIMD-SIZE-PARITY]**: depends on K264's replaced-line accounting; not met by this design.
- **[PILOT-SIMD]**: not met (its trigger is the pilot's verdicts).
- **[KIT-DENY-CLASS]**: fired at U2 and U3, considered, not bundled (§3.4.3).
- **[WALK-APART]**: re-scoped by main; it closes on the wrapper's own numbers for the 2-3 compare group (§3.5, §7.1).

PROPOSED rows (the register's owner adds them), each with its event:
1. One description of the guarded text kinds (inserted line, replaced line, moved header) that C18, limits.md §8.3¶1 and StrBuf all read. Trigger: K264's repair, which must state the replaced line's length rule once for all three readers.
2. The near-copy StrBuf bracket pairs (simd/scaf open-close) as one bracket primitive. Trigger: the next bracket kind StrBuf gains, or the next edit of either pair.
3. H4's finder layer axis. Trigger: W64.
4. V's and vany's level walkers beside `kit_walk` over the one (form, level) table (H2). Trigger, V: its next level row or an x86 deny (neon_v.md §14 F-4). Trigger, vany: its routing (row 51's event).

### 3.8 Seams and owners

| unit | kit | pcrec (main) | shared, landing with its reader |
|---|---|---|---|
| U1 | the ONE table and its members, the shared writers (H6), the membership split and the range enumerator (H5), the mask columns | none | none (0 bytes) |
| U2 wrapper | the slot, its row and column, the function, the deny | the pins its bytes move and the spec hunks (§9.4); no abi step (`vector-loop-wrapper-abi`, answered) | the timing rule and job |
| U3 vector rows | the level rows, mask writers, kernel columns, level denies, stamps, the fit test | the `rx_info.abi` ritual (new `MEMFN_FORMS` values), spec hunks | the rule, the cloud and Mac runs |

There is no `MF_SITE_ABI` step and no sink member at any unit.

## 4. The design of the vector bodies

### 4.1 The level bodies: H1's kernel at the site

There is one `<H>wv__<stamp>` per rendered level, falling to the next lower rendered one and finally to `__body` (§3.4.4). The kernel's contract inside the body is vany's: over positions [C + d, N), the least member position, else N, reading only [C + d, N). The body converts it to the candidate contract (`- d`), so each level returns the OFF value exactly. At OFF no level is admitted and the selector calls `__body`.

### 4.2 The stop-set classification and the level rows

Rev 0's census stands (`r64des_evidence/stopsets.py`, `stopsets.tsv`, 143 sets read back from the emitted B-walk line; `exact_selftest.py` 22,312 sets). As rows of the ONE table (H2), first match widest first, OVER = the chosen search row:

| row | level | rungs | mask writer (H1) | covers | deny | lands as |
|---|---|---|---|---|---|---|
| WV-w32 | `LV_X86_W32` | `{ "walk-vector-w16" }` | eq-OR where the set has at most 3 members (vany's), else truffle (V's truffle membership writer, H5) | always | `walk-vector-w32` | CANDIDATE (D155 Q-R9-2) |
| WV-w16 | `LV_X86_W16` | none | eq-OR where at most 3 members, else ranges (`kit_set_ranges`, H5) | eq-OR, or at most `WV_W16_RANGES` ranges (4, UNMEASURED, labelled; `vector-loop-sse2-row`) | `walk-vector-w16` | CANDIDATE |
| WV-q16 | `LV_A64_Q16` | none | bitmap (V's bitmap membership writer, the bit by `bb`, H5) | always | `walk-vector-q16` | CANDIDATE (§10 `vector-loop-mac-verdict`) |

**The artifact and token per target (r395 R4):**

| target | rendered | `MEMFN_FORMS` token |
|---|---|---|
| `-fno-memfn-simd` (the default) and generic | `__body` and the selector only | none |
| `-fmemfn-simd=x86-64` | `__w16` where WV-w16 covers, else none | `walk-vector@w16`, else none |
| `-fmemfn-simd=x86-64-v3` | `__w32`, and `__w16` as its rung where WV-w16 covers | `walk-vector@w32+w16`, else `walk-vector@w32` |
| `-fmemfn-simd=armv8-a` | `__q16` | `walk-vector@q16` |

**The full value set U3 adds** is the four tokens `walk-vector@w16`, `walk-vector@w32`, `walk-vector@w32+w16` and `walk-vector@q16`. Each level deny's state reaches one of them: at x86-64-v3, `no-walk-vector-w32` leaves `@w16`, and `no-walk-vector-w16` leaves `@w32`. Since the token grammar is FUNC's (`fn_note_form`, ofsskip.c:827-832; match_api.md §6.3.10¶4), H6's token writer writes it. `guarded_max` is per row, and a `+` token is bounded by the sum of its rows (simd_bounds.tsv's own rule).

**ONE w32 text (r395 R4):** §3.4.4's, at VW = 32. Whole 32-byte blocks, then one unmasked 32-byte final block at N - 32. A span with N - (C + d) < 32 falls WHOLE to the next rendered level (`__w16` where it renders, else `__body`). There is no 16-lane tail inside the w32 body; rev 2's "w32 renders 16-lane blocks for its tail half" (§4.3) is dropped. So the w32 plants (S5650, S5651) plant the VW = 32 bounds, and sets that w16 does not cover take `__body` for short spans.

No row covers the set: the form is not served, and the selector calls `__body` (§4.8's absent-row semantics).

**U3's op list for `levels_c.def` (r390 F18; r395 R9), checked against the file at 0137a36a1:**
- q16, new cells: the first-lane reduction's `vshrn_n_u16`, `vreinterpretq_u16_u8`, `vreinterpret_u64_u8` and `vget_lane_u64` (each a whole intrinsic: the file admits no fragment op). The bitmap membership uses existing cells: LOAD, SET1, AND, SHR, TBL2, TBL1 (V's `bb`), TST. The variable shift `vshlq_u8` and its `vreinterpretq_s8_u8` are not used (H5). With them gcc-16 had refused the body without the s8 cell (r395 R9: gcc-16 rc=1, clang rc=0); with `bb`, gcc-16 -O2 builds it (`wv_cand.sh`).
- w16, new cells: `_mm_sub_epi8`, `_mm_min_epu8`. `_mm_cmpeq_epi8`, `_mm_set1_epi8`, `_mm_or_si128` and `_mm_movemask_epi8` exist.
- w32: none new. The truffle cells (SHUFFLE, SETV, XOR, SRLI16, SETZERO, AND, OR, CMPEQ) and `_mm256_movemask_epi8` all exist, and there is no 16-lane tail.
- Adding an op touches that file alone.

### 4.3 The loop: vany's shape, one guard LINE with two clauses (r390 F20, F22; r395 R1)

§3.4.4's text. In position terms (q = C + d):
- **One guard line, two load-bearing clauses.** The entry line `if (C + d >= N || N - (C + d) < VW)` is the only bound. Each clause holds on its own population:
  - `C + d >= N` matters at **d > 0**. The statement calls the find with C = search_from, and search_from = N passes every artifact's `if (search_from > subject_length)` test (r395 read it at `a1/h33/p.off.c:72-77`). So the level is entered with C + d = N + d > N. Without the clause, `N - (C + d)` wraps, the block loop's `N - i >= VW` wraps too, and the first block loads past the subject. At d = 0 and d < 0 the clause is redundant (C + d <= N).
  - `N - (C + d) < VW` matters at **N - q = VW - 1**. It keeps the final block's start N - VW at or above q.

  Below the line N - q >= VW, so at least one whole block ran and the final block's start N - VW >= q. The final block is UNMASKED: its lanes below i lie in the last whole block, which held no member (vany.c:50-56). Rev 0 had both a mask shift and a second condition, each making the other redundant (S5652 and S5650B were equivalent mutants, r390 F22). Each clause is now planted alone (S5668, S5650; §6).
- **Lead-in arm.** One scalar byte test before the entry test, so that a stop at the very next byte returns at once (R-64's "stops close together"). It is a rule arm (§7), not built by default.
- **Stride:** the level's width, with no tail stage (§4.2's one w32 text).
- **First lane:** on NEON, `shrn` by 4 of the 0xFF lanes gives a 64-bit mask, then `ctz >> 2` (the q16 row's mask columns). On x86, `movemask` (complemented for truffle's zero test), then `ctz`.
- **Checked, rev 1 (`r64des2_evidence/vfind2.c`, this shape in position terms, plant switches; r390 F21; reproduced by r395).** The subject sits between a `PROT_NONE` page directly before its first byte and one directly after its last, and every byte below the entry position is a MEMBER. Every (set, text, n 0..3·VW+1, pos 0..n+1) cell was run, 400 sets of 1-4 ranges and 12 densities, 12,720,000 cells per level:

| level (how run) | base | PLANT 1 (entry `VW - 1`) | PLANT 2 (block bound `VW - 1`) | PLANT 3 (highest lane) | PLANT 4 (bit / range / flip) |
|---|---|---|---|---|---|
| q16 bitmap (gcc-16, native) | 0 mismatches | SIGBUS (the guard page BEFORE the subject, at pos = 0) | SIGBUS | 4,921,339 | 3,464,855 (`x >> 5`) |
| w16 ranges SSE2 (clang x86_64, Rosetta) | 0 | SIGBUS | SIGBUS | 4,921,339 | 5,136,467 (one range dropped) |
| w16 truffle SSSE3 (Rosetta) | 0 | SIGBUS | SIGBUS | 4,921,339 | 4,257,309 (0x80 flip dropped) |

- **Checked, rev 3, in candidate terms** (`r64rev3_evidence/wv_cand.sh OUTDIR`, gcc-16 -O2, arm64; `wv_cand.out`). §3.4.4's q16 body with V's `bb` lookup, d in {-3, -1, 0, 1, 2, 3, 9}, N 0..49, C from max(0, -d) to N, 120 sets x 8 densities. 8,378,880 cells per run, of which 681,600 are at (d > 0, C + d > N) and 220,800 at N - q = VW - 1:

| plant | layout U (guard after) | layout L (guard before) | layout P (after, plus the poison) |
|---|---|---|---|
| none | 0 mismatches | 0 | 0 |
| first clause `C + d >= N` dropped (S5668) | SIGBUS | SIGBUS | SIGBUS |
| `< VW` -> `< VW - 1` (S5650) | 72,405 mismatches, **no fault** | SIGBUS | 220,485 mismatches |
| block bound `>= VW - 1` (S5651) | SIGBUS | SIGBUS | SIGBUS |
| bit index `x & 7` -> `x >> 5` (S5654) | 1,992,498 | 1,992,498 | 1,992,498 |
| highest lane (S5655) | 2,087,045 | 2,087,045 | 2,087,045 |
| `- d` dropped on a hit (S5659) | 2,048,825 | 2,048,825 | 2,048,825 |

  S5650's extra byte is s[q - 1], below the entry, never past N (r395 R17). It faults only against the guard BEFORE the subject (layout L, at q = 0). Elsewhere it is a wrong answer, and in a real artifact a HANG: the candidate steps back, the TEST fails, and `C++` returns to it (r395: pattern 1245 at P50 did not finish).

  **Unchecked until G2 at U3 (r390 F21, DOC):** the w32 AVX2 loop (Rosetta has no AVX), checked only on the amd64 cloud; and the candidate conversion in a real G2 window case at d = 0, d > 0 and d < 0 (r395 checked it at q16 in 30 real artifacts, §3.4.4).

### 4.4 The loads and the short call, as gcc-16 emits them in the real loop (r390 F19, F20)

Read from `\d{8}` (`r64des2_evidence/asm_d8/`, rev 1's splices, gcc-16 -O2; and `r64cut_evidence/asm_d8/` for (A) at OFF). The loop named is **E-find's `for (;;)` in `rx__search`**.

| cost | OFF today | (A) at OFF | (A) at q16 |
|---|---|---|---|
| a stepped byte, scalar | 11 instructions (gcc joins the walk with the candidate loop: `d8.off.dis` 0x10-0x28, 0xc4-0xd0) | 8 (`__body`'s own loop, `r64cut_evidence/asm_d8/d8.a1.dis` 0x14-0x30) | 8 in `__body` (short trips) |
| 16 stepped bytes, vector | — | — | 13 instructions (`d8.b.dis` 0xc0-0xf0: 0.81 a byte), with rev 2's shift for the bit; rev 3's `bb` lookup replaces the shift by one `tbl`, unmeasured in the real loop |
| per call of the function (a find) | — | the entry compare into the loop | **6 before any block** in (A)'s literal text (r395's splice of `\d{8}`: an extra `mov x4, x2` at the loop head; rev 1's (B) splice had 5: `cmp, b.hs, sub, cmp, b.ls`, `d8.b.dis` 0xa0-0xb0), then on the long path `ldr q28` + `movi` (0xb4-0xb8), and with `bb` one more 16-byte load |
| per matcher call | — | — | 4 hoisted to the function entry (`movi` x2, `adrp`, `sub`; 0x88-0x94) |

- **F19:** the table load IS inside E-find's `for (;;)` at ON: `ldr q28` once per find on the long path, plus `bb`'s load. These are L1 loads per find, issued beside the block load they pair with; timing decides. The hoist is U3's rule's hoisted arm ([MEMFN-ENTRYSINK]).
- **F20:** a call shorter than one block costs the entry test's 6 instructions and then `__body`, not "one compare". The table loads and the broadcasts are never reached on a short call.
- **Regimes priced (an instruction model, not a timing):** on prose, (A) at q16 saves about 4.5 M stepped bytes (67.9 % of 6.62 M) x (8 - 0.81). It costs 6 for each of about 0.38 M short later trips and each short first trip (Tables 1-2). On dense and gap8 it saves no bytes and costs 6 a find; on short 0-15 it costs 6 a call for nothing. These are the cells §7 judges for U3.

### 4.5 The hand-off after a near miss

A stop that fails the window's TEST resumes by today's stream row (S-restart, `C + 1`), and the loop head calls the function again. Nothing is carried between calls: no mask state and no stale positions (`walk_vs_v1_record.md` §6).

### 4.6 Deny rows, trace and stamps of the vector bodies (r390 F17)

- `memfn/src/options.def`: **one deny per (form, level)** (D155 item 7; vrun-w16/w32 and `span-vector-q16` are the precedent): `walk-vector-w32`, `walk-vector-w16` and `walk-vector-q16`, each `MF_L_SIMD`, inert at `-fno-memfn-simd`, and each caller-facing (§3.4.3). A denied level row is skipped, and the next one (or `__body`) is the selector's callee. `walk-vector` (U2, scalar) still denies every level. Each caller line says what the caller turns off, for example "a window search's stop is found 32 bytes per step with the target's 32-byte vectors; denied, 16 bytes per step where the target admits that, else byte by byte".
- Stamp: `<P>_MEMFN_FORMS` gains §4.2's four values. They are new stamp VALUES, so U3 is an `rx_info.abi` event (§5). `<P>_SIMD_GUARDED_BYTES` counts the level bodies, tables and bracketed call lines. Each level row's `guarded_max` bounds them by construction through the generalised fit test (H6; limits.md §8.3¶2). `MEMFN_LIBC` does not move.
- Trace: the level rows are walked by `kit_walk` (`wv_table`), so their records are `kit_walk`'s (CHOSEN, DECLINED, PRED_FALSE, DENIED), and the FDROUTE line is §3.4.3's.

## 5. The standing questions

1. **Measurement regime: relevant.** Every number here is a count, a simulation or an assembly reading, never a timing.
   - §3.5's census: gcc-16 -O2 and Apple clang -O2 on the M1 Max (arm64), objdump of whole objects. Another box (Zen 4, gcc 15.2), another -O level or another compiler moves the counts, and the wrapper's own census counts each (§7, §9.2). Main's hand test (gcc, 6 of 8 move; box not named in the record) is a second reading.
   - Tables 1-2 (rev 1) are per-trip byte counts on 64 KiB iterator texts and fresh short calls. §4.4 is gcc-16 -O2 for one pattern. `wv_cand.out` is candidate-terms simulation at gcc-16 -O2 on arm64.
   - Regimes that could flip a decision: for U2, dense stops and short calls, where gcc's joined walk may have been the better code (R-62's FACT in `memfn/docs/requests.md`: where nearly every byte stops the loop, `(?m).$`, the joined form is the better one, 1.40); for U3, packed near misses and short calls (6 instructions a find). The rules time exactly these (§7).
2. **Independent control: relevant.**
   - *U1:* the render diff of the G2 generators' text, parent against U1 (§9.1). The reference is the PARENT build's output, never the same binary's. The control holds: two parent renders at 0137a36a1 differ in 0 of 96 files (`r3_render_reach.txt`).
   - *U2:* the wrapper's bytes against the PARENT build (the deny restores them; the reference is the parent binary's output, never the same binary's); its answers against the corpus's libpcre2-held expectations; G2's window cases against `g2_win_run.c`'s own decision.
   - *U3:* G2 compares each level's return value with the scalar walk's semantics written in the reference (`memfn/tests/g2/`, never another kit output), over a GENERATED space: stop sets by density, by range count (R_MAX and R_MAX + 1, with a counted floor of R_MAX + 1 sets: r390 F23) and by member count (3 and 4, the eq-OR edge); offsets d = 0, > 0 and < 0, with search_from = N at d > 0; subjects of 0..3·VW+1 bytes between two guard pages, every entry lane, and the poison below the entry (the D27 author's brief, accepted in principle by the kit manager, recommended again by r395). The census sets of §4.2 are read from the emitted C, not from the kit.
   - *Population:* the movers manifests come from pcrec's compile, default against the deny, counted with a K35 floor. *Reach:* each plant's witness is a named pattern whose artifact reaches its site, checked by `REACH_ONLY=1`, and each plant whose net is G2 has a counted reach floor (§6).
3. **What moves when data is regenerated: relevant, small.**
   - `WV_W16_RANGES` is a labelled constant. A re-measure that moves it moves the x86-64 and x86-64-v3 ON text of the sets at the edge (program text, D207).
   - A rule's verdict may delete a level row: an ON byte move and the loss of `MEMFN_FORMS` values, so an `rx_info.abi` event (a stamp value-set change, D207).
   - **The `abi`.** U2 (the wrapper): **NO step** (`vector-loop-wrapper-abi`, answered by main; records in §10). At OFF it changes only what program text a pattern gets: no entry, symbol, `rx_info` member, stamp name or value set moves. **D207's fifth item, the file's scaffolding (declarations, comment blocks, layout), is met as well:** the function pair carries no comment block at any comment tier, as V's span functions carry none under `-fcomments` (r395's probe), and the artifact's layout is unchanged. It takes D207's program-only path: the (B) identity pin re-pinned at the same abi, every pin its bytes move, and no `abi_changelog.md` entry. U3: the four new `MEMFN_FORMS` values are a stamp value-set change, so an `rx_info.abi` bump. Its number is the next one at landing, never a literal. Every reader of the current number is found by the grep of §9.4, then the suites that count (registry, codegen, rxtsource) are run.

## 6. Checks and sabotage

- **U1's control (r395 R3, R22):**
  - the RENDER DIFF: `r64rev3_evidence/g2_gen_render.sh TREE OUTDIR` at the parent and at U1, then `diff -r -x bin PARENT U1`, empty. It renders `g2_any_gen` (vany, seed 20261029, 40 sets), `g2_simd_gen` (vrun, seed 20261009, 400 sites) and `g2_mfind_gen` (mfind, seed 20261114, 160 sites, lever 1 and 0), each at x86-64-v3, x86-64 and generic, plus V's four witnesses through `build/pcrec` at the default, x86-64, x86-64-v3 and armv8-a. Rendering needs no x86 host. **Reach at 0137a36a1 on the Mac** (`r3_render_reach.txt`): vany 40 `__w32` and 40 `__w16` helpers at x86-64-v3; vrun 281 and 281; mfind 145 and 145 at lever 1 and 0 at lever 0; V's witnesses stamp `span-vector@w32` at x86-64-v3 and `span-vector@q16` at armv8-a, the width-4095 K40 witness (V's 32-byte nibble block, r395 READY-U1-7) included. A reach plant (`r3_reach_plant.patch`: one byte in each of vany's, vrun's and mfind's text) is the check's own sabotage. It was NOT run here: borrowtree refused, §3.2 H6. U1 runs it once;
  - `emit_sweep` OFF and ON against the parent at every target, every axis arm of integration.md §17.1 included: 0 movers;
  - `run_g2_any.py`, `run_g2_simd.py`, `run_g2_mfind.py`, G2-V, G2-N and G2-pres (`run_g2_pres.sh`, re-aimed to read vrun's rows in formlevels.def), and `tests/memfn/targets_check.c` (`mf_kernel_find_any` at each target), all unchanged in their verdicts;
  - `simd_guarded_check.py` reads `memfn/src/formlevels.def` in place of vrun.c alone, so every row's `guarded_max` (V's included) is pinned against `simd_bounds.tsv`, and a member with no pin is not left uncounted (K35).
- **U2 (the wrapper):**
  - the WRAP IDENTITY check: `--memfn=no-walk-vector` restores the parent's bytes at every layer and target. The default-vs-deny diff at each mover is the declared shape: one inserted function pair, and one single-line call hunk per site. `tests/memfn/span_vector_identity.py` holds V's form of this check. U2 generalises it to a per-form declared shape (V: `(S, C)`; walk: `C = fn(S, N, C); `) rather than writing a second copy (the general-mechanisms rule). **Its same-binary declared-shape arm (its arm (3)) also runs at make tier** (r395 R18): split out as `tests/memfn/wrap_shape_check.py`, run by `make test-memfn-simdfloor` beside C18 (`tests/memfn/run_simd_floor.sh`). The parent-reference arms stay a delivery step (span_vector_identity.py:60-62);
  - the movers manifest: default against deny over the corpus and the bench patterns, each artifact with a WALK E-find site moving and no other, with a K35 floor in `scripts/emit_sweep.py`'s floors table (as `span-vector`'s rows there);
  - answers: the corpus with and without the deny (`tests/axes/memfn_arm.py`'s DIFFER class with a floor and a witness), and G2's window cases (`memfn/tests/run_g2_win.sh`). Its `e-find walk` floor is RE-AIMED: `ef_walk` (`g2_win_gen.c:1904`) counts `while (` in the USE text `t`, which falls to 0 under (A). It now counts `__body`'s `while (` in the define text `ft`, and the floor `walk:103` (`run_g2_win.sh:105`) is kept (r395 R13);
  - C18 at every `--list-cpu-targets` row: the wrapper adds no bracketed text, and the exclusivity lint holds.
- **U3 (the vector bodies):**
  - G1 alpha at both layers (D147);
  - C18 with the replaced-call-line leg at EVERY `--list-cpu-targets` row (r390 F26's net), and C9 cross-target syntax;
  - **C9's -O0 rule generalised (r395 R7):** `simd_floor_check.py`'s `LEVEL_INSN` (:260-261) requires `pshufb` (amd64) or `tbl` (arm64) in the caller of every always_inline SIMD selector. WV-w16's ranges body and every eq-OR body hold none (vfind2's ranges loop at -O0: 0 `pshufb`). So the rule reads, per SIMD form token, the mnemonics of that row's `insn` classes from `formlevels.def` (one MF_I_* to mnemonic map per arch, in the check), and requires at least one of them in the caller. V's cell keeps `pshufb`/`tbl`. Its plant is S5669;
  - `simd_guarded_check.py`; UBSan/ASan over the ON artifacts of the corpus;
  - the corpus with and without each level deny (`memfn_arm.py` DIFFER rows; it is text-only, and its SIMD target is x86-64-v3 on every host, run_axes.sh:1376-1383, so these rows run on any host, the Mac included). At x86-64-v3, WV-w16 renders as WV-w32's rung where it covers, so `walk-vector-w16`'s DIFFER row reaches it with a covered witness (`\d{8}`: one range). No pins cell is needed for w16;
  - **the asm check names its loop (r390 F19):** in `rx__search`, E-find's `for (;;)` holds **at most one** table load per find, `bb`'s aside, counted over the six patterns' armv8-a objects. "Exactly one" goes red on an improvement: `\p{ASCII}` materialises both halves by `movi` (r395 R20).
- **Where each runs (r390 F23; r395 R20):** the q16 plants and G2's q16 leg run on the MAC (`-fmemfn-simd=armv8-a`; S5654 at q16 gave 8.5M mismatches on the Mac in r390, invisible on amd64). The q16 leg's suite is `g2win` (`run_g2_win.sh`) under `SAB_FAMILY=arm64`, as the arm64 rows S4500-S4505 run g2v/g2n (run_sabotage_matrix.sh:1254-1281). **Precondition:** that suite is run green on the Mac at the U3 base before any q16 row is run (r395 COMMON: some suites are red at base on host lines). The w32 and w16 G2 legs run on the amd64 cloud with the counted floor. The text rows (memfn_arm, C18, span_pins cells, simd_guarded) run on any host. So there are two G2 row runs, the cloud for x86 and a Mac run for q16, plus text rows anywhere.
- **Sabotage plants: ids from R-64's reserved S5650-S5699, named here, added at the build** (BOILERPLATE's row rules). Each G2 net carries a counted reach floor (K35):

| id | unit | plant | net (and where) | reach floor / witness |
|---|---|---|---|---|
| S5665 | U2 | `walk-vector` deny unread (the wrapper renders while denied) | `memfn_arm.py` DIFFER class (make tier, any host); the wrap identity check's deny arm (delivery). **Not** "default = denied", which an unread deny passes (r390 F24) | any WALK E-find site, `\d{8}` |
| S5666 | U2 | the call written without its assignment (`<H>wv(S, N, C); `) | corpus answers and G2 window cases: the TEST drops the stop B proved (window_find.c header, TEST), so candidates whose stop fails are accepted | cells of SHORT windows whose TEST fails on the dropped stop, counted; equivalent on long windows with no match (r395: 0 of 6) |
| S5667 | U2 (branch 1) | `__body` rendered from B-walk where the chosen search row is B-walk-table | `wrap_shape_check.py`'s declared shape (the interior equals the chosen search row's text), make tier | a B-walk-table site. **Live wherever B-walk-table is a chosen search row** (branch 1, §3.4.5); withdrawn in branch 2 |
| S5650 | U3 | entry clause `N - (C + d) < VW` -> `< VW - 1` | G2's READS layout **L** (the guard BEFORE the subject, at s + F; g2_win_run.c:27, :266) and the PLAN check with the poison (layout S). A per-call time bound in the real-artifact arm catches the HANG, else the suite timeout does (r395 R17). Prototype: SIGBUS at L, wrong answers at U and P (§4.3) | cells at N - q = VW - 1 AND q = F, counted |
| S5668 | U3 | entry clause `C + d >= N ||` dropped (r395 R1) | G2's layout **U** (the guard after the subject, at s + n). Prototype: SIGBUS at U, L and P (§4.3); r395: 8 of 8 d > 0 real artifacts SIGBUS, every d = 0 cell passes | cells with d > 0 and lo in (n - d, n], counted (prototype 681,600 of 8,378,880); witness a d > 0 walk at search_from = n (`([a-z]{2})[0-9]`, d = 2) |
| S5651 | U3 | whole-block bound `N - i >= VW` -> `>= VW - 1` | G2 layout U; ASan. Answers alone are EQUIVALENT (the extra lane is N, giving N - d, the miss) | N - i = VW - 1 after at least one block, counted |
| S5653 | U3 | truffle without the 0x80 flip | G2 wrong answer at w32 (cloud). Prototype: 4,257,309 (SSSE3, 16 lanes) | sets with members in 128..255 |
| S5654 | U3 | q16 bit index `x & 7` -> `x >> 5` (on `bb`) | G2 q16 leg (Mac). Prototype: 1,992,498 (`wv_cand`) | sets with a PARTIAL bitmap byte and a hit inside a block, counted (equivalent where every bitmap byte is 0x00/0xff: `\p{ASCII}`, `[\x80-\xbf]`) |
| S5655 | U3 | first lane by the highest lane | G2 (every level). Prototype: 2,087,045 (`wv_cand`) | blocks with two or more members, counted |
| S5656 | U3 | w16 covers() admits R_MAX + 1 ranges, the writer writes R_MAX | G2 at x86-64 (cloud), the R_MAX + 1 floor | sets with exactly R_MAX + 1 ranges |
| S5657 | U3 | `walk-vector-w32` / `-w16` deny unread | `memfn_arm.py`'s DIFFER class at x86-64-v3 (any host) | w32: any walk site; w16: a covered set (`\d{8}`) |
| S5662 | U3 | `walk-vector-q16` deny unread | a pins cell like S4506's (`tests/memfn/span_pins.py`'s deny cell at armv8-a: wants 0 level helpers), run by C18 (any host; r390 F24) | a walk witness at armv8-a |
| S5658 | U3 | a level row admitted at OFF | C18 (c) "SIMD FUNC %s replaced no floor call" (simd_floor_check.py:422-423) and `simd_guarded_check.py` PLAIN (stamp 0 at the default), any host. The exclusivity lint does NOT fail on it (it reads ON's helpers against ON's admitted levels) | any walk site at OFF |
| S5659 | U3 | `- d` dropped from a level body's return | G2 window cases at d > 0. Prototype: 2,048,825 (`wv_cand`); r395: 4 of 8 d > 0 artifacts | d > 0 level-body hits that ARE the answer, counted (equivalent on long windows with no match) |
| S5669 | U3 | a WV level helper's `always_inline` dropped | C9's -O0 leg (`o0_inline_issues`), generalised to read the row's `insn` (above): the caller then holds none of the row's mnemonics; amd64 toolchain (cloud) for w16/w32, the Mac for q16 | the six patterns' objects at each target |
| S5661 | U3 | the `MEMFN_FORMS` token not written | `simd_guarded_check.py` (the stamp against the counted guarded text) and C11's movers half (integration.md §18.2) | a walk site at each of armv8-a, x86-64, x86-64-v3 (r390 F27) |
| S5660 | R-62 | `wf_ren_check`'s below-row rule deleted | a fixture feeding a violating table (r395 R19): `wf_ren_check(void)` (window.h:448) becomes the call of `wf_ren_check_rows(rows, n, frows, fn)` over the static tables (0 bytes). The fixture `memfn/tests/ren_check_fixture.c` links `build/libpcrec.a`, includes `memfn/src/window.h`, and holds two violating tables (a predicated search row with no unpredicated row of its keys below it; the same in `ren_fused`) and the real one. It is run by `memfn/tests/run_ren_check.sh` from `make test-memfn-g2`; floor: 3 cases, the two violating ones refused | **R-62's row:** the below-row rule is R-62's opening, which the wrapper no longer needs (H3). Built with R-62 (branch 1); withdrawn in branch 2 |

  Withdrawn: S5663 and S5664 with (C); S5652 and rev 0's shift plant earlier (r390 F22). **PLAN (r390 F26):** a plant row "the level predicate admits WV-w32 at target x86-64", net C18's helper rule at every `--list-cpu-targets` row (simd_floor_check.py:231, :409-410; held by r395); its id is the next free one at the build.

## 7. The timing rules' SHAPE (each rule itself is frozen in a later step)

**Order, both units (main, 2026-12-27, `vector-loop-critic-before-timing`):** build, then the code critic, then the rule frozen and committed, then the timing, then the full cloud suite at the landing sha. A critic finding that moves bytes is answered before any program is timed.

### 7.1 The wrapper's rule (U2): old text against wrapped text, the DEFAULT output

- **Programs:** OLD = the default artifact with `--memfn=no-walk-vector` (byte-identical to the parent by the wrap identity check, so one binary builds both); NEW = the wrapped default; OLD2 = OLD built again, the null's arm. -O2 and -O3 (main's hand test read both). In branch 1, OLD's search row text is R-62's, in the statement.
- **Population:** "Only patterns whose machine code moves need timing" (main, 19:22, requests.md). The rule's census, per compiler, -O level and box, objdumps **the TIMED programs' objects** (OLD against NEW), not the artifact's own object, since gcc may inline `rx_search` into a one-file driver (r395 R16). It covers the corpus, the bench patterns and a NEW list: patterns not used by the findwhy or loopmend nights; every written-compare band 1, 2, 3, 4, 5-8, 9+; one-position and near-miss windows; R-64's six and main's eight, `--no-captures`. **The whole NEW list is judged:** U2's rule has no arms, so nothing is chosen, and the list is not halved. A pattern whose code does not move is LISTED with its count, not timed. **Bands 2 and 3 are reported as their own group**, [WALK-APART]'s population (§3.5). In branch 1 the census also lists the patterns whose B-walk-table code inside the function differs from the code timed in the statement (`vector-loop-r62-inside`, §3.4.5). On the Mac today the movers are 52 of 143 at gcc-16 -O2 and 9 of 143 at clang -O2 (§3.5); in main's hand test gcc moved 6 of 8 and clang 0 of 8.
- **Texts:** loopmend's set (`docs/dev/lanes/loopmend_rule.md` on lane/loopmend): the four natural texts, `none`, `late`, `dense`, `near`, `freq` (each byte a stop with chance one half), `short` (8 to 40 bytes, a call each). Dense, near, freq and short are where gcc's joined walk may have been the better code.
- **One figure and the null:** loopmend's figure (the median over 7 rounds, each a new process and the median of 5 samples; cycles a byte on the x86 box, ns on the Mac; the first program rotates). **The null is OLD2 against OLD, per text, its 95th percentile. Over 5 %, the run is VOID and is run once more. The marks are not loosened by it** (loopmend's rule, r395 R28 (b)). For the x86 box, main's run `290-loopmend-timing` (2026-12-27) gives one reading of it, its K2-against-K null, on the same box and harness. The wrapper's frozen rule states its own OLD2 null beside that one.
- **Marks (PROPOSAL, main 22:55: "a proposal until the rule file is frozen"):** no cell over 1.03; per text mean at most 1.00; no answer that differs. **Short calls (`short`) are read as an ABSOLUTE delta per call, ns or cycles, against the null's band, never as a ratio** (D144 add. 1, D147 add. 13). Every cell over 1.03, or past the short-call delta, is named with its cause read from the emitted machine code and checked by one change (D233), and with whether the same loss exists on another route today.
- **Verdict:** **every NEW cell slower than OLD past the null's band, below the mark or not, is LISTED to main with its pattern, for the owner** (D240: "A pattern the wrapper slows goes back to him"; D212's D186 addendum). The marks decide only LAND or HOLD. An exception to D240's rule is a named row with its measurement, never an `if` in the function; the rule does not invent one.
- **Boxes:** x86 (Zen 4, gcc 15.2, clang) is the verdict box for this scalar change (D144 item 1). **The x86 run needs a window that main clears: this design names the job and does not run it.** Job: the wrapper's timing at the U2 tip, estimated on loopmend's scale (13 min for 150 patterns), queued by main through `scripts/boxqueue` behind the night's jobs. The Mac (gcc-16, clang) runs the same rule on the kit's box, and its readings are REPORTED beside the x86 verdict, as loopmend's other compilers.

### 7.2 The vector rows' rule (U3): keep or delete CANDIDATE rows

- **What it decides (r395 R27):** U3's rule is the pre-landing KEEP or DELETE rule for CANDIDATE rows (D155 Q-R9-2; D144 item 1's tier). It is not their acceptance. **Acceptance** is a later pcrec-bench request through main, run on EVERY bench box that runs the level (Q-R9-2: "a loss anywhere blocks the level, and a win somewhere is required"; D144 add. 4). For x86 that means Zen 4 and ubuntubudu (Zen 1, where AVX2 splits into 2x128 uops, so w32's verdict can differ). For q16 it means the Mac, under the new D147 add. 8 sub-item of §10 `vector-loop-mac-verdict`. tuning.md §2.43's U3 hunk carries the CANDIDATE sentence (vrun's precedent: "The rows are CANDIDATE, not accepted on a bench reading, and no speed claim is made for them").
- **Yardstick:** the wrapped OFF artifact (U2 landed), whose `__body` is R-62's text where B-walk-table is the chosen row, else today's loop text. Both layers are reported (D147).
- **Arms:** at each admitted level, V-L0 and V-L1 (the lead-in), and a hoisted-tables twin ([MEMFN-ENTRYSINK]'s measured gain). The rule picks between arms before the run by a stated criterion, never after.
- **Patterns:** new ones, not used by the findwhy, loopmend or wrapper nights, halved by hash into a choosing half and a judged half (the arms need a choosing half); every written-compare band; one-position windows (96 of 143 have no later-trip bytes on any text, rev 1 §3.5) and near-miss windows; R-64's six.
- **Texts:** no match; natural (prose, C source, CSV, a web log); packed matches; packed near misses, alternating stops and gap8; gap24 and gap100; short calls 0-15, 16-63 and 64-255 bytes, each cell a fresh call.
- **Judged:** pooled ratios by text kind (G1); worst-cell caps and the near-miss mean (G2); short-call bands as absolute deltas per call against the null (D144 add. 1); per level and box. The null is OLD2's and voids a run over 5 %, never loosening a mark. Any losing cell carries its cause (D233), and every slower cell is listed to main.
- **The Mac's cells:** gcc-16 cells are read under the add. 8 sub-item; an Apple-clang cell is a REPORTED reading that never blocks (D147 add. 8.2's split for NEON V).

## 8. What is not in rev 3, with triggers (D77)

- **E-stmt's walks** (`pf_walk`, `pf_walk_bounded`; `vector-loop-groups`, architecture.md row 61). Trigger: captures step 4 ([ENG-TDFA]) switched on (main, Q-6). The function's shape is held for it (§3.4.6).
- **E-find's other search steps** (B-memchr, B-pair, B-hors; row 61, §3.7). Trigger: the first vector or table form of that step. It joins the function slot by its `fn` column.
- **The SKIP ADVANCE sites** (STAY, EDGE, VMSPAN, VMSTRIDE; `memfn/src/memfn_sites.def:67-74`) take the complement test with the same membership writers and V's all-lanes reduction (H5). Triggers: (i) a census, `MFROUTED` by DELEG id over U3's timing population, showing a SKIP site among the patterns U3 times, then a timed loss there; or (ii) [CLASS-RUN-SKIP]/R-54's per-state skip choosing a SIMD verdict.
- **R-53** (multi-position byte-set find, k = 1): H1's kernel is its text. Trigger: R-53's scalar form measured against its losses first (D210), then a SIMD request.
- **[OPT-SIMD-REVWALK]** (the scan edge's reverse class-run walk): the kernel's mirror. Trigger: that row's own design step.
- shufti8 at w32 (about 8 ops against truffle's 11-17). Trigger: the rule shows w32 short of G1 on the census sets.
- A range form at q16 for one range (2 ops). Trigger: a q16 cell short of G1 where the set is one range.
- The range enumerator's other callers (`generic.c`'s loops, `ofsskip.c`'s `set_at`), R-62's "out" list. Trigger: a loss traced to one of them.

## 9. Build units, in main's order

**Order (main, 2026-12-27):** U1 first (0 bytes, no timing). Then the two landings, R-62's row and the wrapper: R-62 first if its timings say yes, then the wrapper; the wrapper first if R-62 is dropped. Building may overlap; landing may not. Then U3. Each landing follows §7's order (build, code critic, rule frozen, timing, cloud suite).

### 9.1 U1 (kit): the ONE (form, level) table, 0 bytes move

- **What:**
  - `memfn/src/formlevels.def` with every member's rows (H2's member x column table), the `FLV_*` enum, `mf_formdecl` widened (name, contract, npos, the mask columns, typed `applies`/`render`) and `mf_lvin`;
  - `prefix_holds` over `mf_lvin`; `fn_rows[]`'s PREFIX entries pointing into the table; `vrun_levels` and `vany_levels` deleted;
  - vrun's and vany's spellings moved to `levels_c.def`;
  - H6's `kit_level_block` and `kit_note_form` (under U1's 0-byte rule);
  - H5's membership-writer and reduction split of V's block writers, the shared table functions, and `kit_set_ranges`;
  - the kernel's mask columns (H1).

  The offset, names and head-attribute columns are U3's. U1 does not build R-62's opening (H3).
- **Files** (`git grep -l -E 'mf_formdecl|prefix_holds|vany_levels|vrun_levels|vs_tbl_b|vs_nib_b|kit_set_test|ops_of' -- memfn/src`, plus readers by role, r395 R22):
  - `memfn/src/`: `kit.h`, `levels.c`, `formlevels.def` (new), `levels_c.def`, `ofsskip.c`, `vrun.c`, `vany.c`, `window_vform.c`, `generic.c`, `CLAUDE.md` (the new file's line), and `Makefile` if `KITSRCS` lists `.def` dependencies;
  - comments naming a moved reader or role: window_vform.c:184-189 (THE V LEVEL TABLE), vrun.c:194-202 (`vrun_levels`), vany.c:9-22 and :90-111 (`vany_levels`, "A STANDALONE ... kernel"), levels_c.def:10-12 ("Served today"), `memfn/src/CLAUDE.md`'s vany, vrun and levels lines;
  - `memfn/include/memfn.h`: `mf_kernel_find_any`'s contract, which does NOT move (stated here);
  - `memfn/data/cards/kit-kernels.tsv`, whose vany card's forms are unchanged, and `memfn/data/cards/NOTES.md`;
  - checks: `memfn/tests/run_g2_pres.sh` (622-633 parse the ONE `vrun_levels` line, re-aimed at vrun's rows in `formlevels.def`, and setup must still pass); `tests/memfn/simd_guarded_check.py` (reads `formlevels.def`); `tests/memfn/simd_floor_check.py` (:156, :202) and `tests/memfn/rows_check.py` (:418), whose comments name `vrun_levels`/`vany_levels`; `tests/memfn/targets_check.c` (calls `mf_kernel_find_any`: must stay green); `tests/memfn/decider_census.py`/`.tsv`, re-pinned by its own rule if a hand walk moves;
  - evidence and checks: `r64rev3_evidence/g2_gen_render.sh`, adopted into `memfn/tests/` as the render diff.
- **Sabotage anchors U1 moves** (re-anchored in the same commit, each with a REACH check; `python3 scripts/m6read_check_sab_anchors.py` before delivery):
  - S4506 (V's q16 row line, window_vform.c:197) for certain;
  - S3525 (`vs_set_bitmap`'s `kit_pos_in(w->set[st->i], x)`, :217), and S4501 and S4503 (the `m[32]` load line, :176), as H5 cuts the shared bitmap function. S4500 and S4502 (:167, :169) stay if only the tables move;
  - S815, S816 (the `npos` cells, vrun.c:188, :191) and S819 (AFTER `&ops_of[MF_NLEVEL - 1]`), as vrun's spellings and `npos` move;
  - S2996 (vany.c:208) only at U3, when vany gains the names column. S3003/S3004 stay.
- **Check:** §6's U1 control: the render diff, empty, with its reach plant run once; the identity sweep OFF and ON at every target, 0 movers; the named G2 suites and checks unchanged.

### 9.2 U2 (kit + main): the WRAPPER, its own unit and its own landing

- **What:** the function slot `ren_fn[]` and its row `walk-fn` (§3.4.3), the search rows' `fn` column (last), `wf_plan.fn`/`wf_fx.fn`, `wf_fn_call` and `wf_fn_define` (§3.4.1-2), the deny `walk-vector`, its trace field, the generalised wrap identity check with its make-tier arm, and S5665-S5667. No level body: the selector always calls `__body`. No `define` column: that is R-62's, if absent (§3.4.3).
- **Files** (kit; r395 R13):
  - `memfn/src/`: `window_ren.c`, `window.h`, `window_find.c`, `window_frame.c` (the plan's `fn` written at decide), `options.def`, `CLAUDE.md`;
  - comments naming the E-find B rows as "the pieces, inline": `window_find.c:29-33`, `:123`, `window.h:37`, `window_plan.c:196`, `window_ren.c:24-26`;
  - `memfn/docs/trace_format.md` (the FDROUTE `fn=` field);
  - `memfn/tests/g2/g2_win_gen.c` and `memfn/tests/run_g2_win.sh` (`ef_walk` re-aimed, floor kept);
  - `tests/memfn/decider_census.py`/`.tsv` (a new `kit_walk` table);
  - `tests/memfn/wrap_shape_check.py` (new) and `tests/memfn/run_simd_floor.sh`;
  - the design tables of the B rows, `docs/design/memfn/window_site.md` and `plan_frame.md` (B-walk's `libc` 0 list), noted as history and not edited;
  - `memfn/NOTES.md`.
- **The default output moves** at every E-find WALK site, at every layer and target, once. The movers census (corpus and bench patterns, per compiler and -O level, the machine-code half by objdump of the timed programs, §7.1) is the unit's population, with a K35 floor in `scripts/emit_sweep.py`.
- **The abi: no step** (`vector-loop-wrapper-abi`, answered, §10; D207's program-only path, its scaffolding item met, §5). Re-pin (B) (`tests/codegen/run_recursion_identity.sh` `FILEPIN`/`ABASEPIN`) at the same abi to the landing's last `src` commit, and re-pin every pin its bytes move (§9.4). No `abi_changelog.md` entry.
- **The spec hunks (D80; r395 R14):**
  - the deny's row in `docs/spec/registry.md` §6¶8a, with its cap-edge sentence (the call's text can push a pattern within a few hundred bytes of `PCREC_MAX_VM_EMIT_CODE_BYTES` over it, as `span-vector`'s row says), a place in ¶8a's lead, and the floor in §6¶8b (+1);
  - `docs/spec/tuning.md` §2.43¶3c (the scalar rows' switches, live at both settings) gains `--memfn=no-walk-vector`;
  - **two sentences that become false at U2 are amended:** `span-vector`'s "Denied, the stretch is tested inline as before: every artifact's bytes are those of the build before the vector span" (registry.md §6¶8a) and tuning.md §2.43¶3d's same sentence, each to "... the walk function aside (`walk-vector`, its own row)". V's walk-side population (R7w, 24-64 positions) is B-walk, and only `walk-vector` unwraps it (r395 READY-U2-2: `--memfn=no-span-vector` on `\d{30}` still holds the B-walk loop). The same holds for the comment at `memfn/src/options.def:174-176`.
- **Order and gates:** build, then the code critic (r391, R-64's), then §7.1's rule FROZEN and committed, then the timing (the x86 job in main's window, and the Mac leg on the kit's box), then the full cloud suite at the landing sha (r390 F28). U2 lands alone, before U3, and after R-62 in branch 1.
- **Branch 1 (R-62 landed first):** the slot wraps B-walk-table where `ren_find` chooses it, else B-walk; `__body` is the chosen row's text (§3.4.5); R-62's define writes `<H>st[256]` first; S5667 is live; OLD's text is R-62's in the statement; the movers are every WALK site of both rows. Main's `vector-loop-r62-inside` rule applies before U2 lands: patterns whose B-walk-table code inside the function differs from the timed in-statement code are timed again by R-62's marks for its worst cells. **Branch 2 (R-62 dropped):** the chosen row is B-walk everywhere, and S5667 is withdrawn.

### 9.3 U3 (kit + main's abi ritual): the vector rows, as bodies of that function

- **U3.1 rows:** the three level rows of §4.2 in `formlevels.def` (with `rungs`, `insn` and `guarded_max`), `wv_table`, their mask writers in the kernel, the kernel's offset, names and head-attribute columns (H1), the generalised fit test (H6), the `levels_c.def` ops (§4.2), the level denies, `MEMFN_FORMS` tokens through `kit_note_form`, `SIMD_GUARDED_BYTES` and the trace. Files:
  - `memfn/src/`: `formlevels.def`, `levels_c.def`, `levels.c`, `vany.c`, `ofsskip.c` (the fit test), `window_find.c`, `options.def`, `formhash.c` (the form's hash entry), `CLAUDE.md`, and `Makefile` (`KITSRCS`) and its `PROVENANCE.md` row if a file is added;
  - `tests/memfn/`: `renderer_rows.tsv`, `purity_rows.tsv`, `simd_accept.tsv`, `simd_bounds.tsv` (the three rows), `stamp_mover_census.py`, `rows_check.py`, `span_pins.py` (the q16 deny cell), **`simd_floor_check.py` (C9's -O0 rule over `insn`, and its V_O0_CONTROL per writer)**;
  - `tests/axes/memfn_arm.py`, `tests/ci/cloud_axes_shards.tsv`;
  - **the render diff re-run at U3** (§9.1's script), proving vany's bytes after its writer gains the three columns (S2996 re-anchored there);
  - the `rx_info.abi` ritual (§5, §9.4's grep);
  - the `SIMD_GUARDED_BYTES` readers by role (`git grep -l SIMD_GUARDED_BYTES`): the writers `src/gen/memfn_stamps.c` and `stamp_kinds.c` (move); the contract `docs/spec/limits.md` §8.3, `match_api.md` §6.3.10 and `tuning.md` §2.43 (move); the recounting checks in `tests/memfn/`, `tests/codegen`, `tests/cli`, `tests/resource` and `tests/mech/sabotages` (read and held; re-pinned where they pin a count).
- **U3.2 G2:** the generated space of §5.2 at each level. The q16 leg runs on the Mac (suite `g2win`, its base green first); w16 at x86-64 and w32 at x86-64-v3 run on the cloud with the R_MAX + 1 floor (`memfn/tests/g2/g2_win_gen.c`, `g2_win_run.c`, `memfn/tests/run_g2_win.sh`). Layouts U, L and S, and search_from = N at d > 0.
- **U3.3 sabotage:** §6's U3 rows and their reach floors; two G2 runs (cloud x86, Mac q16) and the text rows on any host.
- **U3.4 code critic** (its number from main), **then U3.5 the rule and the timing:** §7.2's rule frozen, then the timing, both layers. Then **U3.6 the full cloud suite** on the landing sha.
- **The chosen search row:** in branch 1, at a B-walk-table site the body is R-62's, and the yardstick is R-62's wrapped text there. In branch 2 the body is B-walk, and the yardstick is the wrapped B-walk.

### 9.4 The pcrec hunks (F5): what (A) needs outside `memfn/`, under D239 + D240

**No hold exception is needed:** main, 22:55, `vector-loop-hold`: "no hold. D239 and D240 cover what R-64 needs in pcrec's code; list the hunks." Found by grep at this tree:

| unit | pcrec-side file | hunk | found by |
|---|---|---|---|
| U1 | none | U1 moves no byte and names no pcrec identifier (r395: the `src/gen` hits are `pcrec_memfn_rows`, a different word) | `git grep -n -E 'mf_formdecl|vany_levels|vrun_levels|vs_tbl_b|kit_set_test' -- src cli lib` (no line) |
| U2 | `src/` | **none**: no abi step (`vector-loop-wrapper-abi`), and the DEFINE sink E-find's define writes into already carries file-scope kit text (V's functions, D-hors's table) | `git grep -n PCREC_ARTIFACT_ABI -- src` (not moved by U2) |
| U2 | `docs/spec/registry.md` §6¶8a (the row, its cap edge, the lead, `span-vector`'s "build before" sentence), §6¶8b; `docs/spec/tuning.md` §2.43¶3c, ¶3d | the deny row, the floor, the switch sentence and the two amended sentences (D80; §9.2) | `git grep -n -w span-vector -- docs/spec` (the precedent row's places) |
| U2 | `tests/codegen/run_recursion_identity.sh` | the (B) pin, re-pinned at the same abi (D207) | `git grep -n FILEPIN -- tests/codegen` |
| U2 | `scripts/emit_sweep.py` | the deny's floors rows (as `span-vector`'s) | `git grep -n 'no-span-vector' -- scripts` |
| U2 | `tests/axes/memfn_arm.py`, `tests/ci/cloud_axes_shards.tsv` | one more deny: its DIFFER row with floor and witness, its shard | `git grep -l -w span-vector -- tests/axes tests/ci` |
| U2 | `tests/memfn/renderer_rows.tsv`, `purity_rows.tsv`, `stream_support.tsv`, `decider_census.tsv`; `tests/memfn/d27_frame/d27_frame.c` (a blinded author's file: re-cut, never edited alone; its WPATH ids do not move, §3.4.3); `tests/mech/sabotages/S2982_ren_search_epair_dropped.sh` (its positional line does not move: the `fn` column is last), `S2992_wf_libc_union_two_pieces.sh` | readers of the row id `B-walk` or of `ren_search[]`'s rows | `git grep -l -w B-walk -- tests` and `git grep -l -E 'RB_WALK|wf_b_walk' -- tests` |
| U2 | `tests/memfn/span_vector_identity.py` | generalised to the wrap identity check (per-form declared shape), its arm (3) split into `wrap_shape_check.py` | `git grep -l span_vector_identity` |
| U2 | **the text-length pins** (r395 R15): `tests/codegen/run_size_term.sh` (text_edge and `--max-emit-*` cells), `tests/cli/run_cli_tests.sh`'s `--warn-emit-bytes` case, size rungs, and K264's figures in `docs/dev/known_issues.md` (main's) | re-pinned where the wrapper's +414 bytes a site cross a pinned edge, found by the unit's own make test. `scripts/regen_pins.py` re-pins POPULATION pins only (rxtsource counts, startset manifests, d3_census) and is run only if a population moves | the unit's make test (BOILERPLATE's delivery bar); `git grep -l -E 'max-emit|warn-emit-bytes' -- tests` |
| U3 | `src/gen/emit_dfa.c` and every reader of the abi number; `docs/dev/history/abi_changelog.md`'s top entry | the U3 abi bump (the four new `MEMFN_FORMS` values) | `git grep -n -I -w <N> -- src tests docs/spec lib cli scripts memfn/src memfn/tests \| grep -i abi`: at 0137a36a1, N = 121, **12 lines** (`docs/spec/match_api.md` 4, `src/gen/emit_dfa.c`, `tests/codegen/run_codegen_tests.sh`, `run_cpset_structure.sh`, `run_recursion_identity.sh` 2, `tests/core/run_core_tests.sh`, `tests/mech/sabotages/S693_abi_not_bumped.sh` 2; `run_cpset_structure.sh`, `run_core_tests.sh` and one S693 line are history comments that cite the number); then the suites that count (registry, codegen, rxtsource) |
| U3 | `docs/spec/match_api.md` §6.3.10, `docs/spec/limits.md` §8.3, `docs/spec/tuning.md` §2.43 (with the CANDIDATE sentence, §7.2), `docs/spec/registry.md` §6¶8a/¶8b | the new stamp values, the guarded text, the level switches, the level denies (caller lines, §4.6) and floor | `git grep -n 'span-vector@q16\|span-vector-q16' -- docs/spec` |
| U3 | the `SIMD_GUARDED_BYTES` readers | §9.3's roles | `git grep -l SIMD_GUARDED_BYTES` |

There is no `src/core/` StrBuf hunk, no `src/gen/memfn_sites.c` sink member and no `MF_SITE_ABI` step at any unit.

## 10. Open questions (each with a slug)

**Answered (records):**
- `vector-loop-placement`: answered, (A): the owner, D240, "vector loop placement: yes. this is what i thought we were doing." (`memfn/docs/requests.md`, "R-64: `vector-loop-placement` ANSWERED", main 19:22).
- `vector-loop-need`: answered, LIFTED: main 22:55, "The owner said yes to the loop in its own inline function in the default output. So (A); drop (B'), (C) and their arms from the plan."
- `vector-loop-hold`: answered, no hold: main 22:55, "D239 and D240 cover what R-64 needs in pcrec's code; list the hunks" (§9.4).
- `vector-loop-body-line`: answered, does not arise under (A): main 22:55; main reads D155 item 6 as "no SIMD-only line inside a function body", said of in-statement lines. The selector's replaced call line is admitted by D155 add. 1 Q-R9-10 (§3.4.4).
- `vector-loop-drift-k`: answered, filed as K264 (main's): main 19:22 and 22:55.
- `vector-loop-wrapper-abi`: answered, NO abi step at the wrapper. **Records:** main's message (2026-12-26): "NO abi step ... D207 is the later ruling: a new always-inline function that carries search code is program text. Precedent: K262 landed yesterday, adding a cold function to many VM artifacts at abi 120 unchanged. ... So the wrapper lands as a (B) re-pin at 121 plus the pins its bytes move, with no changelog entry; the step comes with the vector rows' new MEMFN_FORMS values." The kit's `ack: vector-loop-wrapper-abi answered by main` line in `memfn/docs/responses.md`. Main, 2026-12-27, requests.md (r395 items), item 1: no step, and main corrected register row 61's gate column. D207's scaffolding test is met (§5).
- `vector-loop-groups`: answered, outside this unit: main 22:55, "the function must be one E-stmt's walks can call later (architecture.md row 61)"; the follow-on's trigger is captures step 4 (main 19:05, Q-6) (§3.4.6, §8).
- `vector-loop-r62-inside`: answered by main (2026-12-26; the kit's `ack: vector-loop-r62-inside answered by main` line in `memfn/docs/responses.md`): "the verdict carries over for every pattern whose machine code inside the function equals the machine code that was timed in the statement (same compiler and flags; your census decides). Where it differs, it does not: those patterns are timed again, old text against the row inside the function, by R-62's marks for its worst cells, before the second of the two lands. The preferred order avoids most of it: if tonight says yes, R-62 lands first in the statement, and the wrapper's own timing of the default output then covers the patterns both move." Folded into §3.4.5, §7.1 and §9.2's branch 1.
- `vector-loop-critic-before-timing` (r395 R24): answered, main, 2026-12-27, requests.md (r395 items), item 2: the code critic r391 FIRST, then the timing (§7, §9.2, §9.3).
- `vector-loop-r62-order` (r395 R25): answered, main, 2026-12-27, requests.md (r395 items), item 3: R-62 first if the timings say yes, then the wrapper, then the vector rows; if R-62 is dropped, the wrapper first; building may overlap, landing may not. The other ordering is dropped (§3.4.5, §9).
- `walk-apart-closure` (r395 R30): answered, main, 2026-12-27, requests.md (r395 items), item 4: [WALK-APART] is re-scoped. It stays open and closes only if the wrapper's own numbers on the patterns with two or three compares show the repair, so the census and the timing report them as their own group (§3.5, §7.1).

**Open:**
- **`vector-loop-mac-verdict` (the owner):** the verdict grade of the q16 cells. D147 add. 8 refuses aarch64 SIMD-on forms "until Frank admits Mac measurements as verdict-grade for those cells, or an aarch64 Linux box exists". Add. 8.1 admitted them for NEON V's cells on its terms (efficiency-core runs refused; the official verdict a pcrec-bench run on the Mac), and add. 8.2 split NEON V's cells into gcc-16 cells that are read and Apple-clang cells that are reported and never block. **Recommendation:** ask, at U3, for a new D147 add. 8 sub-item (the next free number at asking; 8.2 and 8.3 are taken) admitting Mac readings for walk-vector-q16's own cells on 8.1's terms with 8.2's gcc-16/Apple-clang split, unless an aarch64 Linux box exists by then. Until then q16 lands as CANDIDATE (D155 Q-R9-2) behind the OFF switch (r390 F29). The wrapper (U2) is a scalar change and does not need it.
- **`vector-loop-sse2-row` (kit):** the w16 row at `-fmemfn-simd=x86-64`, and as w32's rung at x86-64-v3. **Recommendation:** build it in U3 (eq-OR at most 3 members, or ranges at most 4: 119 of 143 census sets have ranges <= 4), with the 4 labelled UNMEASURED, and let U3's rule keep or delete the row.
- **`vector-loop-floor` (kit):** a compare floor such as R-62's 4. **Recommendation:** none. The wrapper wraps every WALK site whatever its compare count (D240's rule names no floor), and U3's rule reads every band for the level rows.
- **`vector-loop-one-member` (kit):** D1w (one-member WALK) sites. **Recommendation:** no special case. The wrapper wraps them (same keys); eq-OR at K = 1 is vany's kernel at U3; the census counts the population and the rules read it.
- **`vector-loop-layer-axis` (kit manager, H4):** retire the finder's dead layer axis, or keep it dead with the register row. **Recommendation:** keep it dead with the row (its trigger is W64).
- **`vector-loop-v-vany-walkers` (kit manager, H2; new in rev 3):** V and vany keep their own walkers over the ONE table, as a noted deviation with PROPOSED register row (4), rather than moving under `kit_walk` in U1. **Recommendation:** keep the deviation. Moving them adds trace records and a gate, and could decline V at an INLOOP site, in a 0-byte unit. The triggers are V's next level row and vany's routing.

## 11. Evidence

Rev 0 (`docs/dev/lanes/r64des_evidence/`, re-used): `premise.sh`, `stopsets.py`/`.tsv`, `exact_selftest.py`, `vfind_proto.c`, `sse2_ranges.c`, `finds_per_call.py`/`.tsv`, `sitemap.sh`/`.txt`.
Rev 1 (`docs/dev/lanes/r64des2_evidence/`, re-used):
- `premise_7fa61bcd2.out` (48 of 48 at that lane's base);
- `bytes_per_call.py`, `bytes_per_call.tsv` (1,573 cells), `bytes_summary.py`, `bytes_summary.txt` (Tables 1-3);
- `splice.py` (rev 1's placements into a real artifact; its a0 is NOT (A)'s text) and `a_census.py`, `a_census.tsv`;
- `asm_d8/` (`\d{8}`'s off, a0, b and c disassembly, gcc-16 -O2);
- `vfind2.c` (vany's shape with plant switches, both-side guard pages, q16 native and w16 under Rosetta).
Rev 2 (`docs/dev/lanes/r64cut_evidence/`, re-used):
- `a1_census.py`, `a1_census.tsv` (§3.5: (A) as stated, 143 patterns, gcc-16 and clang -O2, answers on four texts);
- `asm_d8/d8.off.dis`, `d8.a1.dis` (`\d{8}`, gcc-16 -O2: the 8-against-11 reading).
Rev 3 (`docs/dev/lanes/r64rev3_evidence/`, new):
- `wv_cand.c`, `wv_cand.sh`, `wv_cand.out` (§4.3: the q16 body with V's `bb` lookup in candidate terms, three guard layouts, one plant per clause and per row);
- `g2_gen_render.sh`, `r3_render_reach.txt` (§6, §9.1: the U1 render diff, its parent-against-parent control at 0 of 96 files, and its reach on the Mac);
- `r3_reach_plant.py`/`.patch` (the render diff's own sabotage; not run here);
- `r6_make_patch.py`, `r6_shared_writers.patch` (H6's shared writers as a patch; not built here: borrowtree refused on this Mac).
