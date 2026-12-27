# aggregation findings (r395 memfn-walkvector-recheck)

## r390 status

- **F3 FIXED** (§3.3, :68-78; §3.6). The kit writes the statement (`wf_find_expr` window_find.c:254, `wf_frame` window_text.c:262), the use sink (memfn_sites.c:999-1004) and the brackets (sb.c:248/:262, offered at memfn_sites.c:474-475); the cover host is `pcrec_cover_site` known.c:738. Every cite was checked at cb806fa9b. (B') is recorded and set aside under (A) in §3.6.
- **F8 FIXED for the loop** (§3.2 H1, :50-52; §8 :338). vany.c's kernel is named as the one loop writer, and the SKIP ADVANCE sites are in §8 with a trigger. Residue in new findings: the lane-membership writers are duplicated beside V's block writers (AGG-5), and the SKIP trigger names no measurement (AGG-9 (d)).
- **F9 PARTLY** (§3.2 H2, :54-59; §9.1). The family and its D77 trigger are named, and "build the general form first" is decided. But what is built is a row type copied per form, with no named table, owner or walk. §4.8's fact columns and block-open are left out, and the ladder rule is unstated (AGG-1, AGG-2).
- **F10 PARTLY** (§3.2 H3, :61-62). `fn_rows` BODY/PREFIX is named, and B-fn is argued as precedent, not route. But only the predicate `prefix_holds` is reused. The slot structure is inverted: B-walk-fn is a first-match competitor that looks down at its OVER, with its deny inside the predicate (AGG-3). The render orchestration (`ofs_fn_render`'s level block, token and fit test) gets a fourth copy (AGG-4).
- **F11 FIXED** (§3.2 H4, :64; §10 `vector-loop-layer-axis`). The axis is kept dead, with a PROPOSED register row and a trigger that can fire (W64). Cites checked: fields.def:168-169, finder.c:46, :80, :715, :900.
- **F12 (general-form half: one replaced-piece primitive) PARTLY** (§3.1, :37-46; §3.7 PROPOSED row (1), :192). Under (A) no third replaced-piece arithmetic is added: the selector's existing replaced call line carries the level (§3.4.4, :136), so the build no longer needs the primitive. The general form is filed only as PROPOSED row (1), "one description of the guarded text kinds", with no trigger (AGG-8). The drift is K264's, main's.
- **F15 PARTLY** (§3.7, :174-192). There is now a disposition table, and its cited rows are real. Rows 38 and 51 are missing (both fire), 44 and 56 are mis-disposed, 61's list is not counted, and PROPOSED (1)/(2) have no trigger (AGG-8).
- **F16 PARTLY** (§3.2 H5, :66). One range source is named and the C-table site is answered. But `kit_set_test` writes text and returns no ranges, so it does not have the claimed contract: a ranges primitive must be extracted (a generic.c edit, row 56) (AGG-6).
- **F17 FIXED** (§4.6, :264; §4.2's deny column). One deny per (form, level) (`walk-vector-w32/-w16/-q16`, each MF_L_SIMD) plus the scalar `walk-vector`, on options.def's stated keying (options.def:21-29) and the `span-vector-q16` precedent (:189).
- **F18 PARTLY** (§4.2, :220-224). The op list is given per level. The q16 variable shift also needs `vreinterpretq_s8_u8`, a third reinterpret cell (AGG-9 (b)); moot if AGG-5 takes V's `bb` lookup.

## Findings

### AGG-1 CONFIRMED (design; U1, U3): H2's "relation" is a row TYPE, not the one declared relation neon_v.md §4.8 names. Its owner, its one table and its one walk are unnamed, so U1 as written can leave the family's walks where they are
- **The general form the design adopts** (neon_v.md §4.8 at cb806fa9b, "General form"): "One declared (form, level) -> writer relation, owned beside levels.def (levels_c.def's neighbour ...), with that one absent-row semantics; it also takes the per-(form, level) fact columns (`npos`, `vw`, `shift`, §4.3) and B-s2's level choice and block-open. Unlocks: ... `--list-axes`/REACH could list "form F at level L" from one table."
- **What H2 builds** (walk_vector.md:55-59, §9.1:349-350): "The relation is `mf_formdecl` (kit.h:1046-1064 ...)", with members "moved into it". `mf_formdecl` is a struct type. Today its instances are listed only in `fn_rows[]`'s PREFIX slot (ofsskip.c:546-555), walked by `fn_select`/`fn_rungs` (ofsskip.c:598, :646) through `kit_walk`. The design names no table that lists V's, vany's and the walk form's rows, no owning file (U1's file list, :350, has no `levels.c` and no new file, although §4.8 puts the owner "beside levels.def"), and no walk.
- **The walks that stay, read at cb806fa9b:**
  - V: `vs_level_of` (window_vform.c:202), a hand first-match loop with its own deny test (`kit_opt_denied`), no gate and no trace.
  - vany: `kit_target_levels(t) & vany_levels` and a render loop over every set bit (vany.c:230, :262-266).
  - FUNC: `fn_select` + `fn_rungs` over `fn_table` (ofsskip.c:598-646).
  - H3 says the walk form's rows are "walked by `prefix_holds`" (:61). `prefix_holds` is a PREDICATE (ofsskip.c:525-535), not a walk. It reads `x->brackets`, `x->site->span_hi`, `d->reach(x->site, x->p)` and `x->body_row`, all `fn_in` fields. V has no `mf_pred`, no REACH and no OVER, and vany has no site at all (`mf_kernel_find_any` takes a target, vany.c:225). So "`prefix_holds`, generalised to the typed input" cannot be V's or vany's walk as stated. Without a named walk, the walk form gets a fourth one.
- **Columns §4.8 lists that U1 leaves out:**
  - the fact columns: vrun's `npos` (vrun.c:181-192), mfind's `shift`/`mtype`/`ctz`/`ones` (vrun.c:555-566; "mfind (signature only)", :57);
  - "level choice and block-open" (see AGG-4).
- **Trace:** §4.6 (:266) says "the level named by the relation's trace line as V's is". V's level choice has no trace (`vs_level_of` calls no `gate_trace_*`; `grep -n -i trace window_vform.c` = 0 hits).
- **Rules:**
  - "Decisions are declared tables": one selector walks it.
  - "One table per slot": a row type copied into four arrays is four tables.
  - "One question, one primitive": four walkers of one question.
- **Fix shape:** name the relation's ONE table (rows of every form: V, vany, vrun, mfind, walk), its owner file (§4.8: beside levels.def, i.e. `levels.c` or a new file listed in U1), and its ONE walk (`kit_walk` over it, so deny, gate and trace come for free). Name the input accessor `prefix_holds` reads REACH, OVER and brackets through (or state which forms have no REACH or OVER, so the test passes). Either take the fact columns and block-open, or say which §4.8 columns are deferred and give their trigger. If the rows stay in per-form arrays, record it as a NOTED DEVIATION against §4.8 with a register row.
- **Effort:** medium (the U1 text; the build is U1's anyway). **Blast radius:** §3.2 H2/H3, §4.2, §4.6, §9.1's file list, neon_v.md §4.8's status.

### AGG-2 CONFIRMED (design; U3): the family has three LADDER rules today, and the design states two different ones for the walk form, so its `rungs` column, guarded bytes and `MEMFN_FORMS` value set are undetermined
- **Today, at cb806fa9b:**
  - V renders ONE level: the first `v_levels` row, no rung (window_vform.c:195-212, :292-299).
  - vany renders EVERY served and admitted level, each falling to the next (vany.c:262-266).
  - FUNC renders the chosen PREFIX row plus the rungs its `rungs` column NAMES (`vrun_w32_rungs = { "vrun-w16" }`, vrun.c:425; `fn_rungs`, ofsskip.c:646-660). Its token then reads `vrun@w32+w16` (`fn_note_form` ofsskip.c:827-832; match_api.md §6.3.10¶4, :2936-2943).
- **The design states:**
  - §4.2 (:212): the level rows are "first match widest first";
  - §3.4.1 (:89): "`<H>wv__<stamp>` per admitted level (`__q16`, `__w16`, `__w32`)";
  - §3.4.4 (:137) and §4.1 (:208): "each falls to the next lower admitted level, the last to `__body` (vany's shape)".
  These agree only if the w32 row's `rungs` names w16. No row states its `rungs`. §4.3 (:231) has w32 render its own 16-lane tail, which suggests w32 alone.
- **Consequence:**
  - At `-fmemfn-simd=x86-64-v3` (both x86 levels admitted) the artifact is either `__w32` falling to `__body`, or `__w32` -> `__w16` -> `__body`.
  - The token is `walk-vector@w32` or `walk-vector@w32+w16` (FUNC's grammar). §4.6 (:265) lists only `@q16`, `@w16`, `@w32` as the new values, which is the value set the U3 abi event declares (§5 item 3, :281).
  - `guarded_max` and the `SIMD_GUARDED_BYTES` counts differ by a whole helper.
- **Rule:** goal 1. The ladder is a decision of the (form, level) family, and the design gives it no one home. AGG-1's relation would carry it as the `rungs` column.
- **Fix shape:** state each WV row's `rungs` (data, FUNC's precedent), the resulting x86-64-v3 artifact and token, and the full value set for U3's abi event. Effort: small (text). Blast radius: §3.4.1, §3.4.4, §4.2, §4.6, §5.3.

### AGG-3 CONFIRMED by reading (design; U2): B-walk-fn puts two slots (the search METHOD and its PACKAGING) into one first-match table, re-asks the rows below it from inside its predicate, and reads its deny inside that predicate. These are a second selection and a second deny reading beside `ren_find`
- **The row as designed** (§3.4.3, :116): `walk_fn_holds(x)`: "a plan exists, `walk-vector` is not denied, and a row below it with the same keys holds (its OVER: B-walk-table where R-62 has landed and holds, else B-walk)". Then `__body` is "the OVER row's find text" (§3.4.1, :88; §3.4.2, :108).
- **What the home offers:**
  - `ren_find` (window_ren.c:55-63), the renderer tables' ONE accessor, returns ONE row (frame, keys, `holds`). It has no slot column and no deny column.
  - The plan keeps one search row: `wf_fx.srch` (window.h:289) and `wf_plan.srch` (window.h:230).
  - So the OVER row is either re-found by the predicate, which calls the rows below it (a private walk over `ren_search[]` from inside a row of `ren_search[]`), or re-found later by a second selection that skips B-walk-fn. Neither is named. The design names no plan field for the OVER row, and nothing records it.
  - The house shape for "a packaging row over a chosen body row" is a SLOT. `fn_rows[]` has BODY/PREFIX via the `slot` column and `kit_walk`'s slot argument (ofsskip.c:304, :311-325, :598-604): the BODY row is chosen first and the PREFIX row's OVER names it. The design cites this as H3's home (:61) and then inverts it: the wrapper is chosen FIRST and looks DOWN.
- **The deny inside the predicate.**
  - Every `kit_table` reads its deny as a column (`opt`, `kit_row_denied`, compose.c:75-79): wfS's `span-vector` (window_span.c:121-122, `s_opt`), arms, `fn_rows`.
  - `ren_find` cannot, so B-walk-fn tests `walk-vector` in `walk_fn_holds`, as R-62's `walk_table_holds` tests `byte-table` (walk_table.md "The row").
  - That makes two renderer rows that each spell a deny test by hand. "From the second caller" is the trigger for one primitive: an `opt` field on `ren_key` (kit.h:890-895) read by `ren_find`.
  - Also: the trace prints DENIED for a `kit_walk` deny, but a predicate deny shows only as the row not taken.
- **Rules:** "One table per slot"; "Decisions are declared tables" (a per-row deny, ONE selector walks it); "Act through the row, never re-ask its answer" (the predicate re-asks the rows below).
- **Fix shape (either):**
  - (a) `ren_find` picks B-walk(-table) exactly as today; the wrapper is a second slot over the chosen search row (or a `fn` column on the search rows the frame reads), with the deny as that slot's `opt`, and the plan record holds both rows;
  - (b) keep the row, but name the plan field that records the OVER row, the one walk that writes it, and an `opt` column on `ren_key` (shared with R-62's row).
  (a) is also the general form AGG-7 needs.
- **Effort:** small-medium (U2's text; the code is U2's anyway). **Blast radius:** §3.4.1, §3.4.3, §3.2 H3, §9.2, R-62's opening (walk_table.md) if it is still open.

### AGG-4 CONFIRMED (design / maintenance; U2, U3): `wf_b_walk_fn_define` would be the FOURTH per-site "function with level bodies" writer. The three today each keep their own copy of the level-block bracket, include report, head, `MEMFN_FORMS` token and fit test, and register row 44 names this half as left
- **The family at cb806fa9b** (standing question 1, "other per-site wrapper functions"):
  - FUNC: `ofs_fn_render` (ofsskip.c:891-907). `fn_head` :665; `fn_level_block` :793-805 (`simd_open` + `art->includes |=` + head + `decl->render`); `kit_selector`; `fn_note_form` :827-832 (token).
  - vany: `mf_kernel_find_any` (vany.c:225-271). `vany_head` :128; `vany_level` :165-194 (brackets INSIDE the level writer, includes reported through the out-parameter); `kit_selector`; no token (unrouted).
  - V: `wf_span_v_define` (window_vform.c:278-306). `vs_head` :47; `simd_open` + `art->includes |=` at :294-295; `kit_selector`; its own token `kb_printf(&art->forms, ...)` at :304.
  - `grep -n -E 'art->forms|->includes \|=|simd_open\(' memfn/src/*.c`: the bracket opens 3 times (ofsskip.c:797, vany.c:172, window_vform.c:294; kit_selector's :698 is the call line); the level include is reported at 3 sites; the token is written at 2 (ofsskip.c:829-831, window_vform.c:304).
  - The fit test that makes `guarded_max` a bound "by construction" is `ofs_fn_fits` (ofsskip.c:760-772). It renders with FUNC's own `fn_head`/`fn_call_line`, so it cannot count a WV helper with WV's head `(S, N, C)` and attributes.
- **What the design says** (§3.4.1, :95): "the function pair, `wf_b_walk_fn_define`. The level bodies' text comes from vany.c's kernel (H1), the selector from `kit_selector`." Which writer brackets the level body, reports its include, writes the `walk-vector@<lvl>` token and does the fit test is not said. §4.6 (:265) claims `guarded_max` "bounds them by construction (H2)" with no fit test that can render them. By default each is a fourth copy, written in window_find.c.
- **Register row 44** (architecture.md at cb806fa9b): "the per-level emission unit: the level C-spelling half (D146 add. 1) and one selector writer ... deletes: 3 of 4 spelling tables; 1 selector writer (**level choice and block-open/include report are left, same event**)". The event is "R-48's architecture note, or the next change to a spelling table". U1 and U3 change levels_c.def (§4.2 :220-224), so it fires. §3.7 (:178) disposes row 44 as "rides: U1 builds it (H2) ... Selectors stay `kit_selector`". That covers the selector and (with AGG-1) the level choice, not block-open, the include report or the token.
- **Rules:** "One question, one primitive, from the second caller" (the fourth caller); "Notice siblings of a decision family" (three dispersed members: propose the unified unit).
- **Fix shape:** one level-block writer (bracket, include bit, head through a head callback as `kit_selector` takes, the row's `render`, the blank line), one token writer (`<form>@<lvl>[+<lvl>]`), and the fit test over the same head/call callbacks. FUNC, V and vany call them in U1 (0 bytes) and the walk form in U3. Or state that block-open, include and token stay per form, with row 44's "left" half kept and a trigger.
- **Effort:** medium (U1 grows by three small primitives; 0 bytes). **Blast radius:** §3.4.1, §3.7 row 44, §4.6, §9.1, §9.3.

### AGG-5 CONFIRMED (design / maintenance; U1, U3): H5 shares the bitmap and truffle TABLES, but the per-lane MEMBERSHIP test over them is written a second time in vany.c's mask-writer column, and at q16 with a different op for the same bit
- **What exists:** V's block writers ARE the per-algorithm lane-membership writers.
  - `vs_nib_b` (window_vform.c:103-133, x86 truffle) computes `bm = OR(shuffle(lo_t, x), shuffle(hi_t, x ^ 0x80))` and the high-nibble `bit`, then REDUCES with "all lanes members" (`movemask(cmpeq(and(bm, bit), 0)) == 0`).
  - `vs_tbl_b` (:149-181, q16 bitmap) computes `y = vqtbl2q(t, x >> 3)` and `z = vqtbl1q(bb, x & 7)` (LC_TBL1, :168), then REDUCES with `vminvq(vtstq(y, z)) == 255`.
- **What the design adds:** H1 gives vany.c "a mask-writer column (eq-OR, bitmap, truffle, ranges)" (:52). §4.2 (:216-218) has WV-w32's writer as truffle over "`vs_nib_b`'s tables, shared" and WV-q16's as bitmap over "`vs_tbl_b`'s bitmap, shared, ... the bit by `vshlq_u8`". H5 (:66) moves only "the bitmap and the truffle tables" into one shared function per algorithm. So the same lane test (the shuffle/xor/or/and sequence; the tbl2 lookup plus the bit test) gets a second writer in vany.c, and only the REDUCTION differs (first member lane against all lanes members).
  - At q16 the two writers even spell the bit differently: V by a 16-entry table lookup (`vqtbl1q_u8(bb, x & 7)`), WV by a variable shift (`vshlq_u8(one, vreinterpretq_s8_u8(x & 7))`, `r64des2_evidence/vfind2.c:72-75`; §4.2 :221 adds the shift as a new levels_c.def op).
  - So q16 would have two primitives for "the bit of x & 7 in a lane", in two files.
- **Why it matters beyond size:** §8 (:338) says the SKIP ADVANCE sites "take the complement test with the same block writers", which holds only if a block writer is the membership test with a chosen reduction. As designed there are two writers per algorithm, and the SKIP sites would pick one or write a third.
- **Rules:** "One question, one primitive, from the second caller" (the walk form is the second caller of V's lane test); "Build the general form".
- **Fix shape:** split each V block writer into (i) the lane-membership writer (per algorithm: truffle, bitmap; plus eq-OR and ranges, which have one caller each) and (ii) the reduction (all lanes for V and SKIP; first lane for FIND), and give vany.c's kernel the reduction column. U1 moves V onto it (0 bytes). Then either take V's `bb` table for the q16 bit, or state why the shift is a second spelling, with its measurement (it saves the `bb` load; §4.4 prices only the `ldr q28`).
- **Effort:** small-medium (U1 text; the split is byte-neutral for V). **Blast radius:** §3.2 H1/H5, §4.2, §4.2's op list, §8, window_vform.c.

### AGG-6 CONFIRMED by reading (design; U3, and register row 56): H5's range home, `kit_set_test`, writes C TEXT and (after R-62) a compare SUM. It does not have the contract H5 claims ("the ranges `kit_set_test` writes"), so the w16 writer and its covers() need a ranges primitive extracted from it, which edits generic.c and fires row 56
- **The home at cb806fa9b:** `int kit_set_test(kb *b, const uint8_t set[32], const char *byte)` (generic.c:113-137) walks the set's maximal ranges and PRINTS `(byte >= lo && byte <= hi) || ...` into `b`. It returns only "reads `byte`". No range list or range count leaves it.
- **R-62's addition** (walk_table.md, "The count is the writer's"): "Its loop gets one more output, that sum, and may be asked without a text". The sum is of WRITTEN COMPARES (1 at an edge or for one byte, else 2), which is not the range count.
- **What the walk form needs:**
  - WV-w16's writer emits one `_mm_sub_epi8`/`_mm_min_epu8`/`_mm_cmpeq_epi8` triple per range, so it needs each (lo, hi);
  - its covers() needs the range COUNT against `WV_W16_RANGES` (§4.2 :217).
  Neither can come from the text without parsing emitted C ("A decision is read from its record, never from the emitted text"), and neither is R-62's sum. Re-walking `kit_pos_in` in the writer is "the second walk over ranges" R-62 rules out (walk_table.md), and S5656 (:305) plants exactly the covers()/writer disagreement that two walks allow.
- **So U3** must split `kit_set_test`'s loop into a range enumerator (the data) and its text writer (the existing caller, byte-identical), with R-62's sum and WV's count as readers of the enumerator. That is an edit of generic.c.
- **Register row 56**'s event (architecture.md at cb806fa9b) is "the next change that edits window_text.c or generic.c under a mapped architecture note". §3.7 (:182) disposes it as "H5 reads `kit_set_test`'s ranges, so no fourth chooser. (A) does not edit `wf_frame`: trigger kept". The trigger fires on generic.c, so the disposition is wrong.
- **Fix shape:** H5 names the ranges enumerator as the one source (lo, hi and count), extracted from `kit_set_test` in U1 (0 bytes) or with R-62's sum output if that lands first. §3.7 row 56 then reads "fires at U1/U3 (generic.c edited): considered, ridden or not, trigger X".
- **Effort:** small (text) plus an XS code split. **Blast radius:** §3.2 H5, §3.7 row 56, §4.2 WV-w16, §9.1 or §9.3's file list (generic.c is in neither today).

### AGG-7 CONFIRMED by reading (design; U2; standing question 2): the wrapper is built as a WALK-only row, but D240's rule and row 61 cover every planned search step. E-find's other search rows are the same deviation, and the design neither counts them nor gives them a trigger
- **D240** (decisions.md:10899-10906): "(2) GENERAL RULE: each planned search step is written as its own function". Main's reading: "scalar, table and vector are bodies of that one function". Also: "Places that do not follow the rule today are a noted deviation (architecture.md part 3, row 61), corrected as features touch them".
- **Row 61** (architecture.md at cb806fa9b) reads "known: `wf_b_walk` ... and `pf_walk`, `pf_walk_bounded`; **the full list is not counted**".
- **The other in-statement E-find steps at cb806fa9b**, each one a search renderer row whose find text is pasted into `wf_find_expr`'s one line (window_find.c:254-280):
  - B-memchr: `wf_b_memchr`, window_find.c:71-85, `{ const void *Q = ... memchr(...); if (!Q) break; C = ...; }`;
  - B-pair: `wf_b_pair`, :101-111, the leapfrog;
  - B-hors: `d_hors_head`, :184-201, the probe.
  E-find's FIND slot thus has four rows (window_ren.c:139-154), and the design wraps one.
- **What the design does:**
  - §3.7 row 61 (:183): "corrected at `wf_b_walk` by U2; `pf_walk`/`pf_walk_bounded` stay open";
  - §3.4.6 and §8 (:337) name only E-stmt's walks;
  - B-walk-fn is keyed `REN_PICK(FF_WALK)` with a WALK-specific predicate (§3.4.3).
  The next row 61 correction (a vector or table form of B-memchr's step: a SIMD memchr, or a PAIR SIMD row on E-find) then adds a second wrapper row with its own look-down predicate and deny, the AGG-3 shape a second time.
- **Not argued here:** that U2 should wrap those rows now. D240 says "as features touch them", and each wrap is its own timed byte move.
- **Rules:** "Build the general form" (two callers of one mechanism, never two mechanisms); "Notice siblings of a decision family".
- **Fix shape:** build the wrapper as the frame's slot or column over ANY E-find search row (AGG-3 (a)), with WALK its first and only row in U2. Count row 61's E-find members in §3.7 (B-memchr, B-pair, B-hors) and give each a trigger that can fire ("the first vector or table form of that step", for example R-53 or a PAIR SIMD row on E-find). Effort: small (text; the slot costs the same as the row). Blast radius: §3.4.3, §3.7 row 61, §8.

### AGG-8 CONFIRMED (doc / register; U2, U3): §3.7's register dispositions miss two rows whose events the units fire, and mis-dispose two more. Every row cited is real at cb806fa9b
- **Cited rows checked** (architecture.md at cb806fa9b, register lines 626-681): 6c, 7b, 13, 43, 44, 47, 48, 49, 56 and 61 all exist with the shapes §3.7 quotes.
  - Rightly disposed: 47 (no MF_SITE_ABI event, no MF_D_* bit: the denies are options.def rows), 48 (no public struct), 49 (formhash.c's entry; trigger is library size), 6c/7b/13, and 43 (its status still reads "open" while the window_*.c split is in the tree; "stale" is right, and the register owner should close it).
  - Mis-disposed: **44** (AGG-4: its "left" half, block-open/include report, is not addressed; and AGG-9: vrun.c's spellings) and **56** (AGG-6: generic.c is edited, so the trigger fires).
  - Partly disposed: **61** (AGG-7: its E-find members are not counted).
- **Missing: row 38** "window.c `ren_fused` replaced by the table it second-guesses". Its event: "proposed (A-s4) **the next row added to `ren_fused` or E-find's renderer tables**, or `ofs_fn_serves`'s event". U2 adds B-walk-fn to `ren_search[]` (E-find's search renderer table), and R-62's B-walk-table does too. So row 38's trigger fires at U2 (or earlier at R-62), and §3.7 must say considered/ridden/not, with the trigger kept or moved. It is the row whose subject (B-fn, `ren_fused`, `b_fn_holds`) H3 cites as "the precedent, not the route" (:62).
- **Missing: row 51** "NOTED (ARV-14): vany.c kept in libpcrec with no product caller". Its event is "its routing". H1 makes vany.c's kernel the text of the walk form's level bodies, its first product caller, at U3. So the deviation is CORRECTED at U3, and the row's status should change in U3's landing.
- **Contingent: rows 19 and 46.** Row 19 is one first-row walker; row 46 is REACH from the declared tables. Both are triggered by "the next new declared table". If AGG-1's fix makes the (form, level) relation ONE new table, it fires both. Row 46's (i) asks whether a check wants its REACH, which the U3 plants with reach floors do. If the relation stays per-form arrays, `vs_level_of` (window_vform.c:202) is one of row 19's "remaining hand first-match walkers", and the walk form's walk would be another.
- **PROPOSED rows** (§3.7, :192): (1) "one description of the guarded text kinds", (2) "the near-copy StrBuf bracket pairs", (3) H4's layer axis. (3) carries a trigger (W64). (1) and (2) carry none, and a register row needs its event (D77). K264's repair is the natural one for (1).
- **Fix:** add rows 38 and 51 to §3.7 with dispositions, re-dispose 44 and 56, count 61, add triggers to PROPOSED (1)/(2), and state 19/46 once AGG-1 is decided. Effort: small (doc).

### AGG-9 NOTED (small; each has its register row or is text only)
- **(a) vrun.c's private spelling tables stay while U1 edits vrun.c (row 44).** levels_c.def's header at cb806fa9b says "vany.c's and vrun.c's own spelling tables move here when their files next change for a reason (neon_v.md §4.3, r212 N1-2)". U1 changes vrun.c (§9.1's file list; "vrun, mfind (signature only)", :57). vrun.c's `ops_of[]` (vrun.c:185-192) spells exactly the w16/w32 cells levels_c.def already has (`__m128i`, `_mm_set1_epi8`, `_mm_loadu_si128`, `_mm_and_si128`, `_mm_cmpeq_epi8`, `_mm_movemask_epi8`, levels_c.def:53-72). §3.7 row 44 moves "vany's and this form's" only. NOTED with row 44: U1 moves vrun's too (byte-identical), or says why not. Unit U1.
- **(b) The q16 op list (F18 residue).** §4.2 (:221) lists `vshlq_u8` and two reinterpret cells (`vreinterpretq_u16_u8`, `vreinterpret_u64_u8`). The spelling it relies on also needs `vreinterpretq_s8_u8`, because `vshlq_u8` takes a signed shift vector (`r64des2_evidence/vfind2.c:74`: `vshlq_u8(one, vreinterpretq_s8_u8(sh))`). levels_c.def's rule is "the op's WHOLE C spelling ... no fragment ops", so that is a third reinterpret cell. Moot if AGG-5 takes V's `bb` lookup. Unit U3. Text only.
- **(c) `ren_search_row`'s `define` column is R-62's column.** walk_table.md's row table designs the same column ("define | new column on search rows: the table, at file scope"). §9.2 (:356) lists it as U2's without §9.1's "R-62 landed / not landed" split. NOTED: U2 adds it only where R-62 has not. Unit U2.
- **(d) §8's SKIP trigger** (:338) "a timed loss at one of them" names no measurement that would time a STAY/EDGE/VMSPAN/VMSTRIDE loop. No scheduled rule times DFA stay loops, since U3's rule times E-find sites only. The [CLASS-RUN-SKIP]/R-54 clause can fire. NOTED: D77 asks for the triggering measurement to be named. A cheap one is an `MFROUTED` census by DELEG id over the U3 timing population. Doc.
- **(e) H1's citation lines:** vany.c's contract sentence is at :33-35 and its "reads only [pos, n)" at :41; the unmasked-final-block argument is at :50-56, not :47-52. Doc.

## PROBED-AND-HELD

- **Table census first** (at cb806fa9b):
  - `git grep -P` for file-scope arrays over memfn/src: 69 declarations (`aggregation/tmp/tables_all.txt`), 78 const-array lines including src/gen/memfn_{sites,stamps,targets}.c (`tables.txt`);
  - the 8 memfn/src `.def` files and the 2 src/gen `.def` files;
  - the 14 DELEG_SITE rows (memfn_sites.def; the FIND/SKIP set sites PF, MLINE, STAY, EDGE, VMSPAN, VMSTRIDE);
  - the row-prefix struct families: `ren_key`'s six renderer tables, `kit_table` (fn, arms, wfS, rc, pc, fd, and the window tables), `mf_formdecl` (4 instances: vrun.c:455/:462/:720/:725), `gate_use`/`gate_contract`.
  For each column of the design's general form (loop writer, mask writer, offset, level rows, deny, selector, block bracket, include, token, fit, range source, bitmap/nibble tables, op spellings, wrapper row, define column, identity check) a home was found and read. The findings are where a home exists and the design goes beside it.
- **Held: the pieces that go THROUGH their home:**
  - the selector, `kit_selector` (ofsskip.c:693, its only writer; callers ofsskip.c:821, vany.c:221, window_vform.c:301; the walk form is a fourth caller with its own head/call lines, by kit.h:1264-1277's design);
  - the scalar deny `walk-vector` and the level denies (options.def rows, `span-vector`/`span-vector-q16`'s precedent at :177/:189, MF_B_ANY, layers as stated);
  - the generalised wrap identity check (`tests/memfn/span_vector_identity.py` exists with the per-site declared-shape arm the design generalises; no second copy);
  - the movers floors (`scripts/emit_sweep.py`'s floors table);
  - the trace (`FDROUTE ren=` is the row id);
  - the `levels_c.def` op additions (its header: "Adding an op touches this file alone");
  - the form hash (`formhash.c` `entries[]`, register row 49);
  - the predicate opening (R-62's `ren_x`, reused, not rebuilt);
  - the WALK support row (`wf_support` "WALK ... resumes C++", window_ren.c:225-237, needs no new stream);
  - the `define` column (the stream and fused rows' precedent, window.h:327, :344, and R-62's own; AGG-9 (c)).
- **Held: the homes' claimed contracts and columns:**
  - H1 vany.c (contract :33-35/:41, seam shape :24-35, selector :196-222);
  - H2 `mf_formdecl` columns, exactly as quoted (kit.h:1046-1064);
  - H3 `fn_rows` (ofsskip.c:537-556) and `prefix_holds` (:525-535);
  - H4 (fields.def:168-169; finder.c:46, :80, :715, :900);
  - H5's `vs_tbl_b`/`vs_nib_b` (window_vform.c:149, :103);
  - §3.3's six cites;
  - B-fn (window_ren.c:86 `b_fn_holds`, :208-214 `ren_fused`).
  The mismatches are AGG-1 (H2/H3 walk) and AGG-6 (H5 range contract).
- **Held: no second loop writer** (H1), **no second selector writer**, **no new seam member or MF_SITE_ABI step**, and **no StrBuf change** under (A) (§3.6, §9.4).
- **Standing question 2, triggers that can fire:** E-stmt walks (captures step 4), R-53, [OPT-SIMD-REVWALK], shufti8, the q16 range form, H4's W64. Each names an event or a rule outcome that can occur. Weak: the SKIP sites' "timed loss" (AGG-9 (d)). Missing: E-find's other search rows (AGG-7).
- **Runs:** none. No compiles, no gcc. The findings are by reading code, spec and register at cb806fa9b, which this lens's question permits (homes and tables). Every file:line was re-read, and three citations of my own were corrected after a re-grep. Minimum witness: not applicable (no execution).
- **Not done:** the owner-quote check (the ruling lens's); the soundness of the level loop (vfind2.c, reproduced by the coordinator); the readiness gates per unit (the ready-u* lenses).

## Verdict

Aggregation's question: does building U1-U3 as written add a second mechanism beside a declared one?
- **For the loop writer, the selector and the denies, no.** Rev 2 fixes F3, F8, F11 and F17.
- **For the (form, level) relation (AGG-1, AGG-2), the wrapper's place in `ren_search[]` (AGG-3), the per-site function orchestration (AGG-4), the lane-membership writers (AGG-5) and the range source (AGG-6), yes, or undetermined in a way that defaults to yes.** Each is fixable in text before U1 (AGG-1, AGG-4, AGG-5, AGG-6 are U1-scope moves at 0 bytes; AGG-2 and AGG-3 are U2/U3 text). None needs a ruling. AGG-7 and AGG-8 are text.
- **Readiness from this lens:**
  - U1: not ready until AGG-1 names the relation's table, owner and walk, and states AGG-4/5/6's split in or out of U1's scope;
  - U2: ready with listed text fixes (AGG-3, AGG-7, AGG-8);
  - U3: ready with listed text fixes once U1's answers exist (AGG-2, AGG-9 (b)).



## End
CRITIC COMPLETE
