# The byte loop's vector form: a SIMD row above B-walk (R-64)

**Status: PROPOSED rev 1** (lane r64des2, 2026-12-26), answering design review r390 (`docs/dev/reviews/2026-12-26-r390-memfn-walkvector-design.md`, NOT READY; its "Manager's ruling" binds this revision). Rev 0: lane r64des, commit 03c0d5a0f. Go: D239 (design AND build); this is the design step only. Order (R-64): design, critic r390, this rev 1, a re-check round, the owner's placement question `vector-loop-placement`, build, code critic r391, full cloud suite, then a rule frozen before any timing. No code yet.
Evidence: rev 0's `docs/dev/lanes/r64des_evidence/` (re-used) and rev 1's `docs/dev/lanes/r64des2_evidence/` (new); every number names its command there.

**What rev 1 changes (r390).** The homes come first (§3.2): the helper IS vany.c's kernel generalised, its level rows ARE the (form, level) relation's rows, and its selection is fn_rows' PREFIX walk. Placement is re-worked as FOUR candidates to one depth (§3.4): (A) the owner-ruled selector routing, (B) the in-place expression, (B') the whole replaced line, (C) the kit's own pre-advance STMT line. They are re-decided by BYTES, not finds (§3.5). The recommendation is conditional on main's answer about R-64's NEED (§3.6), so either answer selects without a rewrite. The loop takes vany's shape (§4.3): entry test first, ONE guard, an unmasked final block, priced from gcc-16's assembly of the real E-find loop (§4.4). Answers: the abi (§5), the checks and plants (§6), the units re-cut from the homes (§9), and slugged questions (§10). The per-finding disposition is in `docs/dev/lanes/r64des2_report.md`.

## 1. Goals

| # | goal | who benefits | measurable form |
|---|---|---|---|
| G1 | At a window site whose stop is found by a byte loop, a `-fmemfn-simd` artifact finds the stop faster than the yardstick | a caller who opts into SIMD (D210) and searches text where stops are rare | SIMD-on over yardstick, at most 0.70 on text without a match and 0.90 on natural text, pooled by pattern (the rule fixes the numbers) |
| G2 | No regime gets much slower, R-64's two in particular: stops close together, and short calls | the same caller | no cell over 1.10 on natural text, no mean over 1.03 on packed near misses, and no short-call band (0-15, 16-63 bytes) over 1.05 |
| G3 | The default artifact: **if R-64's NEED stands** (main's text, "the default artifact does not move by a byte"), it does not move by a byte. **If main lifts it**, it moves only by (A)'s one-time byte move (D155 item 6's amendment), and no scalar cell loses (D201 add. 2's reading: a census, then a short timing of the movers) | every caller who does not opt in (D210) | NEED: the identity sweep at `-fno-memfn-simd`, 0 movers over the corpus and the bench patterns. Lifted: the movers manifest equals the census of §3.5, and the movers' OFF timing shows no cell over 1.03 |
| G4 | The choice can be found in the tables, with its condition, its deny and its measured basis, in the homes that already exist | the next kit worker | one row in `ren_search[]`, level rows in the (form, level) relation, one deny per level, `MEMFN_FORMS` tokens. No second loop writer and no second level table |

In a conflict G3 beats G2, G2 beats G1, and G4 beats size. **Not goals:** a SIMD default (D210); the choice of WALK itself (R7w); the scalar row (R-62/D238, which keeps its own rule); E-stmt's walk arms (`vector-loop-groups`, §10); K249; reopening the set-FIND default question (`walk_vs_v1_record.md`, about the default for an unknown subject; this form is opt-in, and its dense-text losses are exactly what G2's regimes test).

## 2. Why no form is taken today

**The premise test re-run at 7fa61bcd2** (`r64des_evidence/premise.sh WORKTREE OUTDIR`, build `make CC=gcc-16`, output `r64des2_evidence/premise_7fa61bcd2.out`): each of the six R-64 patterns, with groups and with `--no-captures`, at the default and at `-fmemfn-simd=x86-64`, `x86-64-v3` and `armv8-a`, with `--features all`. **48 of 48 artifacts stamp `MEMFN_FORMS "none"`.** The control is live: `\d{30}` stamps `span-vector@q16` at armv8-a and `span-vector@w32` at x86-64-v3 (`build/pcrec -p rx --features all --no-captures -fmemfn-simd=T -o OUT --pattern '\d{30}'`).

The cause is rev 0's, unchanged, and r390 held it (36 trace compiles):
1. The FIND has no SIMD row. fd row R7w picks WALK. On E-find the only renderer row keyed by WALK is B-walk (`window_ren.c` `ren_search[]` `RB_WALK`), whose text `wf_b_walk` (`window_find.c:88-94`) is scalar.
2. The byte-table instructions serve the CHECK only (the V span, `window_vform.c`).
3. At target `x86-64` there is no byte table (SSE2 only).

With groups, four of the six reach E-stmt's composer arms, not B-walk (rev 0 §2's table, held by r390). The row reaches 2 of the 6 as written and 5 of the 6 without groups.

## 3. ARCHITECTURE

### 3.1 The conflict, restated (r390 F1, F2, F12)

B-walk's text is a piece in the middle of ONE line. The kit writes the line: E-find's whole search is the statement expression `wf_find_expr` builds (`window_find.c:254-280`), inside the statement frame `wf_frame` (`window_text.c:262-303`). Between the SIMD-off text (OFF) and the SIMD-on text (ON), the contract admits whole bracketed lines plus **two asides**:
- the replaced call line, one `return <fn>__body(..);` per selector (`docs/spec/limits.md` §8.3¶1; C18 (c), `tests/memfn/simd_floor_check.py`);
- the moved header line, a compound part's `#include` moved ahead of the region (`docs/spec/match_api.md` §6.3.10¶15; `tests/memfn/target_text.py` `moved_headers_aside`).

pcrec's StrBuf refuses a bracket opened or closed mid-line (`src/core/sb.c:248-272`). It already counts one mid-line scaffold byte (`pcrec_sb_scaffold_putc`, sb.c:309-321). The brackets are length accounting only: they write no `#if` (sb.c:245-272; `pcrec_memfn_sink_simd_open`, `src/gen/memfn_sites.c:415-423`).

**The bar is R-64's NEED, not D239 or D210** (r390 F1, the kit manager's ruling). D210 bars SIMD from the default artifact, and every candidate below is opt-in. D239 restates D210. The only "does not move by a byte" text is R-64's NEED, main's, and main has been asked whether it stands. **The owner's own rulings prescribe (A)'s shape:**
- D155 item 6's AMENDMENT: "The SIMD-off artifact routes through the helper too — a one-time, measured byte move and abi event — so the floor rule stays exact."
- D201 add. 2: "the function goes inline so it's just code organization? If that's true I don't have a problem with that."
- D201 add. 5: "Policy is inline wrappers where possible."
- And the kit already ships that shape at this very site. B-fn (`ren_fused[RF_FN]`, `window_ren.c:207-214`) is the E-find route for PAIR whose whole search is a file-scope function at EVERY layer. Its SIMD-off text is the function's, by D155 (the `b_fn_holds` comment, `window_ren.c:77-85`).

**Pre-existing drift (r390 F12, main's K entry, whatever the placement):** the replaced call line is not compensated in the quoted lengths today. At 56149479f, `\d{30}` quotes 18966 bytes at OFF and at x86-64 but 18929 at armv8-a and 18931 at x86-64-v3, so limits.md §8.3¶1's last sentence ("every figure ... is the SIMD-off figure") does not hold. Main has been asked for the K entry. This note depends on it in one place: (A) and (B') add replaced pieces, and their lengths are exact only once the replaced-piece accounting is (§3.4, (B') "the general form").

### 3.2 HOMES (r390 F8-F11, F16): decided before any unit

**H1, the loop writer: ONE, vany.c's kernel generalised (F8).** `mf_kernel_find_any` (`memfn/src/vany.c`) already has the helper's contract word for word: "the least i in [pos, n) with subject[i] a member, else n; reads only [pos, n)" (vany.c:33-35). Its text has the seam's shape: `<fn>__body`, one `<fn>__<stamp>` per admitted level, each falling to the next lower one, and a `kit_selector` selector (vany.c:24-35, :196-222). Its loop is the one this form needs:
- the entry test sends `pos >= n || n - pos < VW` to the fall-through first;
- whole blocks while `n - i >= VW`;
- ONE overlapped final block at `n - VW`, **unmasked**, by vany.c:47-52's derivation: its lanes below i lie in the last whole block, which held no member.

It differs from rev 0's helper in one column only: the BLOCK MASK. vany has eq-OR of K <= 3 distinct members; this form needs bitmap (q16), truffle (w32) and ranges (w16). vany's own header names the open question this answers: "A K past 3 is the set-find's territory ... How a priced choice later offers it is an open question" (vany.c:16-22, :74-76). **Decision:** vany.c becomes the set-find kernel, one loop writer with a mask-writer column (eq-OR, bitmap, truffle, ranges). `mf_kernel_find_any` stays its stand-alone entry, byte-identical (checked by `memfn/tests/run_g2_any.py`, unchanged). The walk-vector row renders the same kernel with the site's names. There is no second loop. R-53 (multi-position byte-set find at k = 1) is the same kernel's next client (§8).

*Why the STOP RULE does not fire.* The brief's stop rule asks whether R-64 is better served by extending an existing kernel than by a new row. Both are needed, and neither replaces the other. No row today renders WALK at a level on E-find (§2), so selection needs the `ren_search[]` row. vany is unrouted (vany.c:16-22), so the text needs the kernel. The request's shape, "a vector form of the window search's byte loop", is kept: a row whose text is the generalised kernel. The manager may read it otherwise; the reply says so.

**H2, the level rows: the (form, level) -> writer relation, built first (F9).** neon_v.md §4.8 names the family of four spellings of "which levels does form F serve, by what writer": vany's `vany_levels`, vrun's and mfind's `mf_formdecl` rows, and V's level table. Its D77 trigger is "the first form OTHER than V that gains a second family's level ... or a fifth member of the family". This form fires both clauses: it would be the fifth member, and it serves q16 and w16/w32. Rev 0's level table was a narrowed `mf_formdecl` with no `insn` (so no G2 forbid/objdump leg) and no `guarded_max` (so a bound set by measurement). **Decision: build the general form first (unit U1).**
- The relation is `mf_formdecl` (`memfn/src/kit.h:1046-1064`: `opt, form, level, over, rungs, insn, reach, guarded_max, applies, render`), with `applies`/`render` over a form-typed input (`const void *`, as the renderer rows' predicates read `ren_x`) in place of ofsskip's `fn_in` alone.
- It has §4.8's one absent-row semantics: a level a form has no row for is not served, and the form renders its body.
- Its members move into it in U1, each byte-identical: vrun, mfind (signature only), vany (its `ops_of[]`/`vany_levels` become two rows), and V (its level table's rows, with §4.8's per-(form, level) fact columns).
- Spellings move to `levels_c.def`'s vocabulary cells (§4.8's smaller note; register row 44).
- The walk-vector form joins in U2 with three rows, each carrying `insn` and `guarded_max`.

**H3, the selection walk: fn_rows' PREFIX, reused; B-fn not the route (F10).** "SIMD rows above a scalar row, the row below's text called by name" already exists as `fn_rows[]` BODY/PREFIX (`memfn/src/ofsskip.c:537-556`). Its walk is `prefix_holds` (ofsskip.c:525-535): REACH, OVER and APPLIES, plus the deny and gate tests of `kit_walk`. **Decision:** the form's level rows are PREFIX rows whose OVER names the scalar search rows (`B-walk`, and `B-walk-table` where R-62 lands). They are walked by `prefix_holds`, generalised to the typed input in U1. The `__body` is the OVER row's own text, called by name, so it cannot drift from the scalar row.
- *B-fn (RF_FN) is not the route.* It replaces the WHOLE search (find, check and resume) with the offset-skip function. It holds only where the plan IS that function's predicate with a PAIR body (`b_fn_holds`, window_ren.c:86-98). A "B-fn-walk" would move all of E-find's text into a function at OFF, a larger (A), over the subset of plans `translate`/`legacy_ok` accept.
- B-fn is cited instead as the precedent that (A)'s shape already ships on E-find.

**H4, the finder's SIMD-layer axis: kept dead, with a register row (F11).** `fields.def:168-169` (L_W16, L_W32), the LINER templates (V1 at OFF, W64 at W16/W32; finder.c:46) and `fd_w64_built` (finder.c:80) declare a layer axis for the FIND's PICK. Both askers set `q.ff.layer = CL_L_OFF` (finder.c:715, :900), so the axis is dead, and it has no q16 class. This form does not change the pick: WALK stays WALK at every layer, and the form renders it at a level, as the V span renders a stretch (D147's layers). **Decision:** the axis is not this form's key, and is kept dead. PROPOSED register row: "the finder's layer axis (L_W16/L_W32, LINER, `fd_w64_built`) is declared and unread; trigger: the first SIMD form that changes the PICK at a layer (W64), which must also add a q16 class". Retiring it is the kit manager's call.

**H5, the set-to-table step: one source (F16).** The set-to-table step has five homes (r390 AGG-7).
- The ranges writer (w16) and its covers() read the ranges `kit_set_test` (`memfn/src/generic.c`) writes, which is R-62's one range source (walk_table.md: "No second walk over ranges is written"). They are never a second range walk.
- The bitmap and the truffle tables come from ONE shared function per algorithm, moved out of `vs_tbl_b`/`vs_nib_b` (`window_vform.c`) in U1, byte-identical for V.
- A C-table site (pcrec offers a table, `w->table[stop_ix] != 0`) takes the row when its stop's set is the plan's position set. U3's population count names how many sites that is.

### 3.3 Who writes the statement (r390 F3)

| text | writer (file:line) | sink path |
|---|---|---|
| E-find's statement expression (the B piece in it) | the kit: `wf_find_expr` window_find.c:254-280, `wf_find_b` :124-132 | the USE sink pcrec passes, `pcrec_memfn_use` memfn_sites.c:999-1004, over the function body's StrBuf |
| the statement frame (`result = (...)`, the NOP guard, the on_miss test) | the kit: `wf_frame` window_text.c:262-303 | the same |
| file-scope text (helpers, selectors, tables) | the kit: E-find's define `wf_find_define` window_find.c:297-312 | the DEFINE sink |
| the brackets | pcrec: `pcrec_sb_simd_open/_close` sb.c:248-272, offered by both sinks (memfn_sites.c:474-475) | — |
| the cover host (the hooks `s`, `n`, `lo`, `result`) | pcrec: `pcrec_cover_site` known.c:738 (rev 0's map missed it) | — |

So rev 0's "(C): pcrec's emitter places it (emit_dfa.c, memfn_sites.c's use writer)" was wrong. There is no pcrec use writer. The kit writes the statement, and its own line can precede it.

### 3.4 The four placements, each worked to the same depth

The B piece today is `while (C + d < N && !(TEST)) C++;`. The call that replaces it is `C = <fn>(S, N, C + d) - d;`, where `<fn>` is the H1 kernel's selector. The `- d` and `+ d` are dropped at d = 0. **Answer identity of the call:** where `C + d >= N`, the kernel returns N (vany's "else n"), so C becomes N - d, which is at least the old C. BOUND (`C + chi < N`, chi >= d because the stop is core) then breaks, and the miss is returned as before. Elsewhere C becomes the least candidate at or past C whose stop holds, which is the while loop's C. Inside the loop, C + d never wraps: d < 0 is a core offset, and RAISE has put C + d at or past 0 (window_find.c:24-27, :39-41). r390's soundness lens held (B) and (C) spliced into 143 + 38 artifacts with 0 mismatches over about 107M calls. Rev 1's splices are checked again over four texts for every placement (`a_census.py`, §3.5).

**(A) The selector routing at every layer: the owner-ruled shape.**
- *Who writes what:* the kit alone.
  - `window_find.c`: a find function for the row, writing the call at every layer.
  - E-find's define writes the kernel's text: `__body` (the OVER row's text), the level helpers (bracketed, ON only) and the selector. At OFF the selector calls `__body`; at ON its one call line is replaced, which is the EXISTING aside.
  - `window_ren.c`: the row. `options.def`: the denies.
  - pcrec: nothing in `src/`.
- *Owner rule:* KEEPS D155 item 6's amendment literally and D201 add. 2/5. B-fn is the shipped precedent on this frame.
- *Default artifact:* moves at every E-find WALK site, once. Measured (`a_census.py`, §3.5):
  - **+268 bytes** of source a site on average (from -235 to +323; the negative ones are long tests whose many `rx_mf1_s[rx_mf1_c + k]` reads shorten to `s[i]` inside `__body`), and machine code changes on **139 of 143** (gcc-16 -O2, objdump of off against a0);
  - the cause, read from the `\d{8}` assembly (`asm_d8/d8.off.dis` against `d8.a0.dis`): gcc no longer joins the walk with the candidate loop, so a stepped byte costs 8 instructions in place of 11. That is R-62's "own cursor" effect (walk_table.md) at every WALK site, a scalar change that only a timing judges (D201 add. 2's reading: a census, then a short timing of the movers in a window the owner clears).
  - Under D207, this is a PROGRAM change. It is no abi step beyond F6's stamp values (§5), whatever D155 item 6 (which predates D207) says.
- *Contract:* none changes. C18 (c) and limits.md §8.3¶1 stand. They are exact once main's K entry fixes the replaced line's accounting (§3.1).
- *Seam:* none. No `MF_SITE_ABI` step, no sink member.
- *Coverage:* every trip, near misses included.
- *Denies:* one per level plus the wrapper's form-wide `walk-vector`, live at both layers (D201 add. 3(b)'s precedent, `span-vector`).
- *Main's NEED:* breaks it. (A) is a candidate only if main lifts it.
- *D212 add. 1 (F5):* no pcrec hunk, so the kit's work is outside the hold (D212 add. 1's scope ruling).

**(B) One replaced inline expression (a mid-line piece).**
- *Who writes what:* the kit writes the call in place of the piece at ON, and the OFF piece at OFF. It needs a sink callback `simd_inline(u, level, off, on)` (memfn.h).
- *pcrec:*
  - `src/core/sb.c`: a mid-line counted span; today it refuses mid-line brackets.
  - `src/core/internal.h`: the StrBuf records.
  - `pcrec_sb_splice` (sb.c:335): it would drop a new counter.
  - `src/core/compile.c`: every length reader.
  - `src/gen/emit_compound.c:66-70`: it rebuilds a StrBuf field by field.
  - `src/gen/vm_stmt.c` `vm_floor_add` (:772): it assumes whole-line records.
  - `src/gen/memfn_sites.c`: the sink member. `src/gen/memfn_stamps.c`.
- *Owner rule:* AMENDS D155 item 6 / add. 2's floor rule. Its ON text lacks the OFF piece, so SIMD-on is not SIMD-off plus guarded text (r390 F2).
- *Default artifact:* 0 bytes.
- *Contract:* limits.md §8.3¶1 (a third kind of difference) and §8.3¶3 (a bound row per token); match_api.md §6.3.10¶8 and ¶9; tuning.md §2.43¶4.
- *Seam:* one appended sink member, so an `MF_SITE_ABI` step (§9's role table). The callback as specified is not text-round-trippable (r390 AGG-9).
- *Checks:* C18 (b) and (c), the `nbytes` arithmetic, the exclusivity lint, (d) `routing_shape.py`, `simd_guarded_check.py`, `target_text.py`, `span_vector_identity.py`, the libc census, `tests/memfn/d27_region/lib/d27.py` (a blinded author's file, re-cut, never edited alone), and about 14 mech rows that read selector or bracket text.
- *Coverage:* every trip.
- *Verdict:* **dominated by (B')**, which has the same coverage, keeps the brackets line-level, and needs no third arithmetic.

**(B') The whole-line replacement (the replaced-line kind generalised).**
- *Who writes what:* the kit renders the statement line TWICE into its own buffers. The OFF line carries the B piece; the ON line carries the call. It hands both to one appended sink member, `simd_replace(u, level, off_line, on_line)`.
  - pcrec writes the ON line and counts the OFF line's length as the decided length. One replaced-piece primitive in StrBuf: guarded += len(on), and a `simd_replaced_off` counter += len(off), so decided = uncut - guarded + replaced_off.
  - The existing replaced call line is the same primitive's first client. **That is the general form of r390 F12, and it fixes the pre-existing drift in the same change.**
- *pcrec files:* (B)'s list except the mid-line bracket in sb.c. `vm_floor_add` holds, because the record stays whole-line.
- *Owner rule:* AMENDS the floor rule as (B) does, but in the kind the contract already admits (a replaced line). The amendment reads "a replaced line per site, the OFF and ON lines differing only in the declared piece".
- *Default artifact:* 0 bytes.
- *Contract:* limits.md §8.3¶1 (the replaced-line kind widens from "call line" to "line") and ¶3; match_api.md §6.3.10¶8 (`SIMD_GUARDED_BYTES` counts the ON line's DELTA over the OFF line, so the form's guarded size stays a fixed overhead and does not grow with the window test, as D155 add. 2's revisit clause requires) and ¶9; tuning.md §2.43¶4.
- *Seam:* one `MF_SITE_ABI` step. Every `mf_sink` filler offering brackets either implements the member or leaves it NULL, and the row's predicate declines on NULL:
  - `memfn/src/formhash.c` (both sinks: without the member its hash is blind to the vector piece, the K35 shape, so it implements it);
  - the seven G2 generators (`g2_any_gen.c`, `g2_mfind_gen.c`, `g2_pctx_card.c`, `g2_pctx_gen.c`, `g2_pres_gen.c`, `g2_simd_gen.c`, `g2_vspan_gen.c`);
  - `tests/memfn/targets_check.c`, `tests/memfn/arm_fixtures.c`, and pcrec's witness sink (memfn_sites.c:440-459). Found by `git grep -l -E 'simd_open *=|\.simd_open\b' -- '*.c'`, 12 files.
  - It is text-round-trippable: both lines are text.
- *Checks:* (B)'s list, with C18 (c)'s leg written as "a replaced line differs from its OFF line in exactly one declared piece whose ON side calls a selector of an admitted level".
- *Coverage:* every trip.
- *D212 add. 1 (F5):* `src/` hunks, so main says whether D239 covers them or the placement question carries a hold exception.

**(C) The pre-advance line, the kit's own STMT text (no new seam).**
- *Who writes what:* the kit alone, in `wf_frame` (window_text.c:262-303). At an ASSIGN frame whose `result` hook IS the `lo` hook (textually equal, no `result_decl`), with d >= 0, it writes ONE bracketed line at line start ahead of `result = (...)`, inside NOP's nonempty guard: `lo = <fn>(s, n, lo + d) - d;`.
  - Why that is safe: ASSIGN overwrites `lo` with the statement's value in the next line, so the old value is dead. The line is inside the nonempty guard, so a statement the frame skips is not touched.
  - The expression that follows is unchanged and starts at the first stop: no candidate lies before the first byte of the stop set at offset d.
  - The helper and selector come from E-find's define. The hook fact is read from the hooks the kit already receives, so no new hook is needed.
  - Population: every E-find artifact of the 143 has the frame `scan_position = ({ ... lo = scan_position ...})` (`a_census.py`: 143 of 143 spliced).
- *F0, d < 0:* the line runs BEFORE RAISE, so `lo + d` can wrap at lo < -d. **(C) declines d < 0** (no artifact of the population has one: `stopsets.tsv` stop_at is +0 on 135, +1 on 4, +2, +3, +9 on 4; r390's 143 + 75 probes, 0). The helper's entry test checks `pos >= n` first (H1's shape).
- *pcrec:* nothing in `src/`. The use sink already offers line-start brackets inside a body (memfn_sites.c:474-475), and StrBuf admits a bracket at line start anywhere.
- *Owner rule:*
  - KEEPS the floor rule literally: SIMD-on = SIMD-off + guarded lines (D155 item 6, add. 2).
  - KEEPS add. 3's standing rule "NO `#if`/`#ifdef` in the code the kit emits into a function BODY": the line is a plain call, and its bracket writes no directive.
  - It departs from item 6's AMENDMENT literally. That amendment says the body makes one plain call AND the SIMD-off artifact routes through the helper too, and under (C) the call exists at ON only. Add. 3 made item 6's shape "a GUIDELINE" and allowed "composable lower-level pieces into the body".
  - **Main's reading is asked (r390 COORD-1): is a body-level, ON-only plain call line consistent with item 6 as add. 3 relaxed it?**
- *Default artifact:* 0 bytes.
- *Contract:* limits.md §8.3¶1 gains "a whole bracketed line inside a function body, a plain call to a file-scope selector" among the guarded line kinds. Its OFF length is unchanged (insertion only).
- *Checks:* C18 (c) gains the leg "a SIMD FUNC with no OFF call line (its whole text inserted) replaces nothing". The exclusivity lint admits a bracketed body line that holds no directive. (d) `routing_shape.py` holds as is. `simd_guarded_check.py` holds as is (insertion only).
- *Seam:* none. No `MF_SITE_ABI` step and no sink member.
- *Coverage:* the FIRST trip of each call only (§3.5).
- *D212 add. 1 (F5):* pcrec hunks are a check and a spec sentence, none in `src/`. Main states whether D239 covers them.

### 3.5 What separates them, by BYTES (r390 F4)

`r64des2_evidence/bytes_per_call.py PCREC WORKTREE r64des_evidence/stopsets.tsv OUTDIR` (a count, no timing; output `bytes_per_call.tsv`, summary `bytes_summary.py` -> `bytes_summary.txt`). The 143 byte-loop patterns, compiled as rev 0 did. The only edit to the emitted C wraps the B piece to record each TRIP's length L, the bytes it stepped over. A vector at width 16 takes a trip in blocks only where L >= 16; a shorter trip is the entry test plus the scalar body (H1's shape). Texts:
- rev 0's five, at 64 KiB, as an iterator from each match's end;
- gap8, gap24 and gap100 (one stop every k bytes: r390's intermediate spacings);
- SHORT calls: 3000 fresh calls at position 0 on random prose slices of 0-15, 16-63 and 64-255 bytes.

**Table 1: bytes stepped over, pooled over the 143 patterns** ("reaches" = bytes in trips of L >= 16 that the placement vectorizes):

| text | bytes | first trip % | later trips % | (C) reaches % | (A)/(B)/(B') reach % | difference % |
|---|---|---|---|---|---|---|
| prose | 6,624,858 | 68.6 | 31.4 | 41.5 | 67.9 | 26.3 |
| C source | 6,758,180 | 68.7 | 31.3 | 43.2 | 69.8 | 26.7 |
| CSV | 6,204,755 | 75.5 | 24.5 | 50.8 | 61.2 | 10.4 |
| no stop | 9,371,621 | 100.0 | 0.0 | 100.0 | 100.0 | 0.0 |
| dense (alternating) | 4,365,701 | 73.0 | 27.0 | 0.0 | 0.0 | 0.0 |
| gap8 | 7,560,050 | 74.5 | 25.5 | 0.0 | 0.0 | 0.0 |
| gap24 | 8,287,956 | 74.5 | 25.5 | 74.5 | 100.0 | 25.5 |
| gap100 | 8,566,820 | 74.5 | 25.5 | 74.5 | 100.0 | 25.5 |
| short 0-15 | 1,721,236 | 96.8 | 3.2 | 0.0 | 0.0 | 0.0 |
| short 16-63 | 7,216,806 | 88.1 | 11.9 | 78.3 | 85.2 | 6.9 |
| short 64-255 | 22,703,967 | 70.1 | 29.9 | 67.1 | 92.2 | 25.2 |

**Table 2: the trip-length histogram.** Each later trip is one helper call under (A)/(B)/(B'); there is one first trip per call.

| text | later trips | L = 0 | 1-15 | 16-31 | 32-63 | 64+ | later trips with L < 16 | calls whose first trip has L < 16 |
|---|---|---|---|---|---|---|---|---|
| prose | 397,717 | 265,852 | 111,638 | 6,773 | 5,724 | 7,730 | 94.9 % | 98.2 % |
| C source | 354,732 | 245,053 | 93,691 | 6,143 | 3,690 | 6,155 | 95.5 % | 98.0 % |
| CSV | 705,140 | 444,381 | 245,241 | 8,788 | 6,028 | 702 | 97.8 % | 97.5 % |
| dense | 1,177,697 | 5 | 1,177,692 | 0 | 0 | 0 | 100 % | 100 % |
| gap8 | 275,234 | 5 | 275,229 | 0 | 0 | 0 | 100 % | 100 % |
| short 0-15 | 63,260 | 44,422 | 18,838 | 0 | 0 | 0 | 100 % | 100 % |
| short 16-63 | 313,465 | 202,174 | 93,914 | 11,243 | 6,134 | 0 | 94.5 % | 62.4 % |

The figures agree with r390's premise lens (31.4 % later bytes on prose; 26 % on prose and source, 10 % on CSV, 0 on dense). New figures:
- **What no placement reaches:** about a third of natural-text bytes lie in trips shorter than one block (prose 32.1 %, 100 - 67.9), as does every byte of dense, gap8 and the 0-15 band. Those regimes can only cost.
- **Per pattern:** 96 of 143 patterns have no later-trip bytes on any text, because every find is a match (one-position windows). For them (C) reaches exactly what (B') reaches.

**The checkable (C) condition (r390 F4):** a (pattern, text) cell is SERVED BY (C) when its later-trip bytes in trips of L >= 16 are at most X % of its stepped bytes. Measured (Table 3 of `bytes_summary.txt`):
- X = 5 %: 326 of 429 natural cells (prose, source, CSV);
- 98 of 143 patterns meet it on every natural, gap and dense text;
- X = 1 %: 96 of 143;
- X = 10 %: 103 of 143.

The other 45 to 47 patterns are the near-miss kind (`\d{8}`, `([.!?])\s`), where (B') adds what (C) leaves.

**(A)'s default move, counted** (`r64des2_evidence/a_census.py PCREC splice.py stopsets.tsv OUTDIR WORKTREE`, output `a_census.tsv`; `splice.py` writes off, a0 (A at OFF), b (the call at q16) and c (the pre-line at q16) into each real artifact). Results:
- source bytes added a site: +268 on average (from -235 to +323);
- machine code changed: **139 of 143** (the 4 unchanged: `\W+?(?:\b){0,2}`, `-*?(?:\b|\B)\W`, `(*UCP)\s`, `(*UCP)[[:upper:]]`);
- off/a0/b/c answer-identical on prose, dense, gap24 and none: **143 of 143** (a check of the splice, not a soundness proof; r390's soundness lens is that).

### 3.6 Recommendation, by main's answer on the NEED (slug `vector-loop-placement`)

**If main keeps R-64's NEED: (C) now, and (B') when one timing cell says so.**
- (C) has no seam, no pcrec `src/` hunk and no `MF_SITE_ABI` step. It keeps the floor rule literally, and it reaches 41.5 / 43.2 / 50.8 % of natural-text bytes against (B')'s 67.9 / 69.8 / 61.2 %. It serves 98 of 143 patterns completely (X = 5 %).
- (B')'s extra 26 points on prose and source belong to the 45 near-miss patterns, and they cost one entry test a later trip, 94.9 % of which gain nothing (Table 2).
- The rule's run can time (B') as a HAND-SPLICED arm before its seam exists (D238's method: hand-edited emitted C, the kit held to the timed text).
- **The cell that would overturn (C):** on the judged half, (B') beats (C) by at least 0.05 pooled on natural text, AND (B') holds G2 on dense, gap8 and the 0-15 band (no mean over 1.03; no band over 1.05). If it does, (B')'s seam unit is built as the second step. If (B') fails G2 there, (C) stands alone.
- (B) is not recommended at any answer, because (B') dominates it (§3.4).

**If main lifts the NEED: (A).**
- It is the owner-ruled shape (D155 item 6's amendment, D201 add. 2 and add. 5), the shape B-fn already ships on this frame, and a kit-only change with no contract or seam change.
- It reaches (B')'s 67.9 % of bytes.
- Its cost is G3's lifted form: the census of §3.5 names the movers, and they take a short OFF timing in a window the owner clears. Any loser keeps today's text through a selector row (D201 add. 2's reading).
- **The cell that would overturn (A):** an OFF mover whose scalar cell is over 1.03 against today's OFF on any text. Then (C) is the fallback for that pattern population, or for all of it if the losers are not separable by a row condition. The census's reading (8 instructions a stepped byte in place of 11 on `\d{8}`) predicts no loss, but only timing decides (D233).
- **With R-62:** if R-62 lands first, (A)'s `__body` is B-walk-table's text where that row holds (H3's OVER). R-62's own cursor and (A)'s wrapper are then the same structural fix, and the OFF move is smaller.

**Why the recommendation changed from rev 0's (B).** By bytes, (B)'s advantage holds on natural text (26 points), but (B') delivers it with less contract change. By seam, (C) costs nothing in pcrec at all, which rev 0 had wrong (it gave the line to pcrec's emitter, r390 F3). And rev 0's "finds per call at most about 1.05" is replaced by the X-% bytes condition, which is measured per cell and checkable.

### 3.7 Ride-along register and roadmap triggers (r390 F15)

Register (`docs/dev/guide/architecture.md`'s ride-along register):

| row | what | disposition |
|---|---|---|
| 44 | the per-level emission unit (spelling half, one selector writer) | **rides**: H2's U1 builds it. vany's and the new form's spellings go to `levels_c.def`. Selectors stay `kit_selector` (one writer) |
| 47 | one deny mechanism at the seam (fires at the next `MF_SITE_ABI` event) | (B')/(B) only: the step fires it. Considered and NOT bundled, as main ruled at R-55 LC-1a. (A)/(C): no event |
| 48 | the renderer interface leaves the public structs | (B')/(B) add a public sink member: noted, not bundled. (A)/(C) touch no public struct |
| 49 | formhash.c kept in libpcrec with no product caller (noted) | stands. U3 adds the form's hash entry; under (B') formhash's sinks implement `simd_replace` |
| 56 | the membership family's choosers over `kit_set_test` | H5 reads `kit_set_test`'s ranges, so no fourth chooser. (C) edits `window_text.c` (`wf_frame`), which fires the trigger: the XS unit (byte identity) is considered and rides only if U-C already edits that function; else trigger kept |
| 6c | noted deviation: compile.c length readers on emitted text | (B')/(B) add a counter to that path (the deviation widens by one field, noted). (A)/(C): none |
| 7b, 13 | the artifact as typed parts; three string protocols | (B) would be a fourth string protocol (a mid-line piece), one more reason it is not recommended. (B') is a replaced line, the existing protocol. (A)/(C): none |
| 43 | KIT-WINSPLIT | stale: winsplit landed. No action |

Roadmap triggers:
- **[MEMFN-ENTRYSINK]**'s first clause is MET under (A)/(B)/(B'): gcc-16 reloads the table (`ldr q28`) at each find inside E-find's `for (;;)` (§4.4). Its second clause (a measured gain from a hoisting hand twin) is the rule's: the hoisted arm uses the E-find search row's existing LOOP STATE column (`b_pair_state`'s precedent, window_find.c:116-121), an in-kit statement-scope slot that needs no new sink. Under (C) the load is once per call, and the trigger is not met.
- **[SIMD-SIZE-PARITY]**: not met under (C) (insertion only, all guarded). Under (A)/(B') it depends on the replaced-piece accounting, so (B')'s primitive, or main's K entry, keeps it unmet.
- **[PILOT-SIMD]**: not met (its trigger is the pilot's verdicts).

PROPOSED rows (the register's owner adds them):
1. one description of the guarded text kinds (inserted line, replaced line, moved header) that C18, limits.md §8.3¶1 and StrBuf all read;
2. a sink-capability check: a row whose text needs a sink member declines where the member is NULL, one predicate for every such member;
3. the near-copy StrBuf bracket pairs (simd/scaf open-close) as one bracket primitive;
4. H4's finder layer axis.

### 3.8 Seams and owners

| candidate | kit | pcrec (main) | shared, landing with its reader |
|---|---|---|---|
| (A) | everything | nothing | the denies' spec rows; F6's abi ritual (§5) |
| (C) | everything in `memfn/src` | C18 (c)'s leg, limits.md §8.3¶1's sentence | F6's abi ritual |
| (B') | the row, the two-line render, the member's kit side | sb.c's primitive, the length readers, the sink member's host side, the spec hunks | the `MF_SITE_ABI` step, F6's abi ritual |

## 4. The design (the same under every placement)

### 4.1 The helper: H1's kernel at the site

`<H>wv<j>__body`, `<H>wv<j>__<stamp>` per served and admitted level, and the selector `<H>wv<j>`, all `static inline __attribute__((always_inline)) size_t f(const unsigned char *subject, size_t n, size_t pos)`. It **returns the least i in [pos, n) with subject[i] in the stop set, else n, and reads only [pos, n)** (vany's contract; rev 0's "else max(Q, N)" is dropped, see §3.4's identity argument). `__body` is the OVER row's scalar text (B-walk's TEST, or R-62's table) over [pos, n). Under (A), OFF calls the selector, which calls `__body`. Under (B'), (B) and (C), OFF never calls it.

### 4.2 The stop-set classification and the level rows

Rev 0's census stands (`r64des_evidence/stopsets.py`, `stopsets.tsv`, 143 sets read back from the emitted B-walk line; `exact_selftest.py` 22,312 sets). As rows of the (form, level) relation (H2), first match widest first, each `mf_formdecl` with `insn` and `guarded_max`:

| row | level | mask writer (H1) | covers | deny | lands as |
|---|---|---|---|---|---|
| WV-w32 | `LV_X86_W32` | eq-OR where the set has at most 3 members (vany's), else truffle (`vs_nib_b`'s tables, shared, H5) | always | `walk-vector-w32` | CANDIDATE (D155 Q-R9-2) |
| WV-w16 | `LV_X86_W16` | eq-OR where at most 3 members, else ranges (`kit_set_test`'s ranges, H5) | eq-OR, or at most `WV_W16_RANGES` ranges (4, UNMEASURED, labelled; `vector-loop-sse2-row`) | `walk-vector-w16` | CANDIDATE |
| WV-q16 | `LV_A64_Q16` | bitmap (`vs_tbl_b`'s bitmap, shared, H5), the bit by `vshlq_u8` | always | `walk-vector-q16` | CANDIDATE, not ACCEPTED until D147 add. 8.2 (`vector-loop-mac-verdict`) (r390 F29) |

No row covers the set: the form is not served, and the OVER row renders (§4.8's absent-row semantics). **U2's op list for `levels_c.def` (r390 F18):**
- q16: the variable shift (`vshlq_u8`, the bit), `vshrn_n_u16` with its two reinterpret cells (`vreinterpretq_u16_u8`, `vreinterpret_u64_u8`), the 64-bit lane get, `vtstq_u8`, `vqtbl2q_u8` (exists for V).
- w16: `_mm_sub_epi8`, `_mm_min_epu8`, `_mm_cmpeq_epi8`, `_mm_set1_epi8` (exists), `_mm_movemask_epi8`.
- w32: the truffle cells V already has, plus `_mm256_movemask_epi8` and its 16-lane tail.
- Adding an op touches that file alone.

### 4.3 The loop: vany's shape, one guard (r390 F20, F22)

    if (pos >= n || n - pos < VW) return <next level down, else __body>(subject, n, pos);
    <the level's table vectors>
    size_t i = pos;
    for (; n - i >= VW; i += VW) { m = BLOCK(subject + i); if (m) return i + first(m); }
    if (i == n) return n;
    m = BLOCK(subject + (n - VW)); return m ? n - VW + first(m) : n;

- **One guard.** The entry test is the only bound. Below it, n - pos >= VW, so at least one whole block ran and the final block's start n - VW >= pos. The final block is UNMASKED: its lanes below i lie in the last whole block, which held no member (vany.c:47-52).
  - Rev 0 had BOTH a mask shift and a `N - VW >= q0` condition. Each made the other redundant: S5652 and S5650B were equivalent mutants (r390 F22).
  - Rev 1 keeps the entry test alone, and it is the one planted (S5650, §6).
- **Lead-in arm.** L = 1 tests the byte at pos scalar before the entry test, so a stop at the very next byte returns at once (R-64's "stops close together"). It is a rule arm (§7), not built by default.
- **Stride:** the level's width. w32 renders 16-lane blocks for its tail half where n - i < 32 (`vs_nib_b`'s B = 16 inside the region).
- **First lane:** NEON `shrn` by 4 of the 0xFF lanes gives a 64-bit mask, then `ctz >> 2`. On x86, `movemask` (complemented for truffle's zero test), then `ctz`.
- **Checked (`r64des2_evidence/vfind2.c`, this shape, plant switches; r390 F21).** The harness puts the subject between a `PROT_NONE` page directly before its first byte and one directly after its last. Every byte below the entry pos is overwritten with a MEMBER (a lane read below pos that reaches the answer is a wrong answer). Every (set, text, n 0..3·VW+1, pos 0..n+1) cell, 400 sets of 1-4 ranges, 12 densities, 12,720,000 cells per level:

| level (how run) | base | PLANT 1 (entry `VW - 1`) | PLANT 2 (block bound `VW - 1`) | PLANT 3 (highest lane) | PLANT 4 (bit / range / flip) |
|---|---|---|---|---|---|
| q16 bitmap (gcc-16, native) | 0 mismatches | SIGBUS (guard page) | SIGBUS | 4,921,339 | 3,464,855 (`x >> 5`) |
| w16 ranges SSE2 (clang x86_64, Rosetta) | 0 | SIGBUS | SIGBUS | 4,921,339 | 5,136,467 (one range dropped) |
| w16 truffle SSSE3 (Rosetta) | 0 | SIGBUS | SIGBUS | 4,921,339 | 4,257,309 (0x80 flip dropped) |

  **Unchecked until G2 at U4 (r390 F21, DOC):** the w32 AVX2 loop (Rosetta has no AVX) and its 32-to-16 tail, which can only be checked on the amd64 cloud. The helper has no offset axis: `d` is the call site's, and it is a G2 window case (d = 0 and d > 0; d < 0 under (A)/(B') only).

### 4.4 The loads and the short call, as gcc-16 emits them in the real loop (r390 F19, F20)

Read from `\d{8}` spliced (`splice.py`, `gcc-16 -O2 -c`, `objdump -d`; `r64des2_evidence/asm_d8/`). The loop named is **E-find's `for (;;)` in `rx__search`**, the loop whose head is the find.

| cost | OFF (today) | (A) at OFF | (B)/(B')/(A) at q16 | (C) at q16 |
|---|---|---|---|---|
| a stepped byte, scalar | 11 instructions (gcc joins the walk with the candidate loop: `d8.off.dis` 0x10-0x28, 0xc4-0xd0) | 8 (`__body`'s own loop, `d8.a0.dis` 0x14-0x30) | 8 in `__body` (short trips) | 8 in `__body` on the first trip, 11 in later trips (the expression's own walk) |
| 16 stepped bytes, vector | — | — | 13 instructions (`d8.b.dis` 0xc0-0xf0: 0.81 a byte) | the same, first trip only |
| per helper call (a find) | — | 3 (`cmp, b.hs/b.eq` into the loop) | **5 before any block** (`cmp, b.hs, sub, cmp, b.ls`; 0xa0-0xb0), then on the long path `ldr q28` + `movi` (0xb4-0xb8) | 5, once per CALL (`d8.c.dis` 0x80-0x94) |
| per call | — | — | 4 hoisted to the function entry (`movi` x2, `adrp`, `sub`; 0x88-0x94) | `movi` x3 + `adrp` + `ldr q28` on the long path only (0x98-0xa8) |

- **F19:** the table load IS inside E-find's `for (;;)` under (A)/(B)/(B'): `ldr q28` once per find on the long path, at 0xb4. The `vshlq` spelling removed the bit table's load (no second `ldr`), not the bitmap's.
  - Priced: one L1 load per find, issued beside the block load it pairs with (both feed `tbl`), so one instruction and no added latency in the model. Timing decides.
  - The hoist is the rule's hoisted arm (§3.7, [MEMFN-ENTRYSINK]).
  - Under (C) the load runs once per call, outside the loop.
- **F20:** a call shorter than one block costs the entry test's 5 instructions and then the scalar body, not "one compare". Rev 0's shape added the lead-in, the while compare, three final-block compares and a 32-byte table load. vany's shape tests `n - pos < VW` first, so the table load and the broadcasts are never reached on a short call ((C) at 0x94; (B) at 0xb0).
- **Regimes priced (instruction model, not timing):**
  - prose, (B') over (C): it saves about 1.74 M later bytes x (8 - 0.81) and costs about 0.38 M short later trips x 5 (Table 2). (B') is ahead by about 10 M instructions per 6.6 M bytes.
  - dense / gap8: no bytes saved, and 5 more instructions a find against (C). Every find there is a later trip.
  - short 0-15: both placements pay 5 a call for nothing.
  - These are the cells §7 judges.

### 4.5 The hand-off after a near miss

A stop that fails the window's TEST resumes by today's stream row (S-restart, `C + 1`), and the loop head calls the helper again at `C + 1 + d` under (A)/(B)/(B'). Under (C) the expression's own walk takes over after the first trip. Nothing is carried between calls, so there is no mask state and no stale positions (`walk_vs_v1_record.md` §6). R-62's own cursor comes for free under (A)/(B)/(B'), because the helper's return value is a new cursor (§4.4's 8 against 11).

### 4.6 The row

In `ren_search[]` (`memfn/src/window_ren.c`): `RB_WALK_VECTOR`, id `B-walk-vector`, key (E-find, `REN_PICK(FF_WALK)`), **first among the WALK rows**.

| column | value |
|---|---|
| predicate | `walk_vector_holds(x)`: `x->b` non-NULL (a plan exists); a level row of the relation holds for this site by `prefix_holds` (H3: the deny, the gate, REACH, OVER = the row below that would render, APPLIES = the level row's covers over the stop's set); the sink offers what the placement needs (brackets; under (B') `simd_replace` non-NULL); under (C) also the frame fact (ASSIGN, `result` = `lo`, d >= 0) |
| find | `wf_b_walk_vector`: the call (A, B, B'), or the OVER row's piece unchanged at the find and the pre-line in `wf_frame` (C) |
| define | the kernel's text (H1) for the site; the shared tables (H5) |
| libc | 0; head and skip as B-walk's |
| basis | "R-64 (D239): opt-in vector find; landing rule frozen before its timing" |

**The predicate opening is R-62's, reused, not rebuilt** (walk_table.md, "How the frame's rows come to take a predicate"):
- one context `ren_x { const mf_site *s; const wf_bx *b; }`;
- a plan predicate answers 0 when `b` is NULL, so `wf_renders` still sees WALK renderable through the unpredicated B-walk below;
- `wf_ren_check`'s refusal becomes the rule "a predicated E-find row has below it a row with the same keys and no predicate".

*R-62 lands first:* the order is B-walk-vector, B-walk-table, B-walk, and this build adds only its row. *R-62 does not land:* U1 builds R-62's opening exactly as walk_table.md designs it, with no table row. At `-fno-memfn-simd` no level is admitted, so the predicate fails and the row below renders the same bytes under (B'), (B) and (C). Under (A) the wrapper renders at OFF by design.

### 4.7 Deny rows, trace and stamps (r390 F17)

- `memfn/src/options.def`: **one deny per (form, level)** (D155 item 7 as neon_v.md §5 reads "width"; vrun-w16/w32 are the precedent): `walk-vector-w32`, `walk-vector-w16`, `walk-vector-q16`. Each is `MF_L_SIMD` and inert at `-fno-memfn-simd`. Denied, the level row is skipped and the next one (or the OVER row) renders. **Under (A) only**, a form-wide `walk-vector` at the scalar layer un-wraps the site at every layer and target (`span-vector`'s precedent; D201 add. 3(b): "the wrap's deny is live at both layers").
- Stamp: `<P>_MEMFN_FORMS` gains `walk-vector@q16`, `@w16`, `@w32`. These are new stamp VALUES, so an `rx_info.abi` event (§5). `<P>_SIMD_GUARDED_BYTES` counts the new bytes (under (B'), the replaced line's delta). `MEMFN_LIBC` does not move. Each level row's `guarded_max` bounds its bytes by construction (H2; limits.md §8.3¶2), replacing rev 0's bound set by measurement.
- Trace: `FDROUTE ... row=R7w ren=B-walk-vector`. `tests/memfn/renderer_rows.tsv` gains (R7w, B-walk-vector, E-find, witness `[A-Za-z0-9]`), and its D1w row likewise (`vector-loop-one-member`).

## 5. The standing questions

1. **Measurement regime: relevant.** Every number here is a count, a simulation or emitted-assembly reading (no timing, by brief).
   - Tables 1-2 are per-trip byte counts on 64 KiB iterator texts and on fresh short calls.
   - §4.4's instruction counts are gcc-16 -O2 on the M1 Max for one pattern (`\d{8}`). Another compiler, or a pattern whose window test is longer, moves the absolute numbers, not the per-trip structure.
   - Regimes that could flip the choice: packed near misses and short calls ((B')'s per-find entry cost, §4.4) and natural text with near-miss patterns ((C)'s missing 26 points). The rule times exactly these (§7).
   - Box and compiler: Zen 4 gcc 15.2 for the x86 verdict; the Mac M1 Max gcc-16 for q16 (verdict grade by `vector-loop-mac-verdict`).
2. **Independent control: relevant.**
   - *Answers:* G2 compares the row's text against the scalar walk's semantics written in the reference (`memfn/tests/g2/` `g2_win_run.c`'s own decision, never another kit output), over a GENERATED predicate space:
     - stop sets by density, by range count (R_MAX and R_MAX + 1 included, with a counted floor of R_MAX + 1 sets: r390 F23), and by member count (3 and 4, the eq-OR edge);
     - offsets d = 0 and > 0 (and < 0 under (A)/(B'));
     - subjects of 0..3·VW+1 bytes between two guard pages, every entry lane, the poison below the entry (§4.3's harness, as the D27 author's brief: r390's recommendation).
     - The census sets of §4.2 are read from the emitted C, not from the kit.
   - *Population:* the movers manifest comes from pcrec's compile, OFF against ON and default against each deny, counted with a K35 floor.
   - *Reach:* each plant's witness is a named pattern whose ON artifact stamps `walk-vector@<stamp>`, checked by `REACH_ONLY=1`.
3. **What moves when data is regenerated: relevant, small.**
   - `WV_W16_RANGES` is a labelled constant. A re-measure that moves it moves the x86-64 ON text of the sets at the edge (program text: no abi step, D207).
   - The rule's verdict may delete a level row: an ON byte move and the loss of one `MEMFN_FORMS` value, so an `rx_info.abi` event (D207: a stamp value-set change).
   - **The `abi` (r390 F6):** the three new `MEMFN_FORMS` values are a stamp value-set change, so an `rx_info.abi` bump AT EVERY PLACEMENT, (A) and (C) included (rev 0's "not an abi event" was wrong). The number is the next at landing, never a literal. D76/D94's ritual applies: every reader of the current number, found by grep at landing, then the suites that count (registry, codegen, rxtsource). Readers to find: `src/gen/emit_dfa.c` `PCREC_ARTIFACT_ABI`; `docs/spec/match_api.md`'s prologue and field table; `tests/codegen/run_codegen_tests.sh` `ABI_EXPECT`; the (B) identity pin; `abi_changelog.md`. U3 carries it.
   - Under (B')/(B) the seam also steps `MF_SITE_ABI` (the kit's seam number, not `rx_info.abi`).

## 6. Checks and sabotage

- **Identity at OFF (G3), the build's control:** `emit_sweep` OFF against the parent, every axis arm of integration.md §17.1 included. NEED kept: 0 movers. NEED lifted, (A): the movers equal §3.5's census population, counted.
- **ON:**
  - G1 alpha at both layers (D147);
  - C18 with the placement's leg (§3.4), run at EVERY `--list-cpu-targets` row (r390 F26's net);
  - C9 cross-target syntax; `simd_guarded_check.py`;
  - UBSan/ASan over the ON artifacts of the corpus;
  - the corpus with and without each deny (`make test-axes`'s memfn arm, `tests/axes/memfn_arm.py` DIFFER rows with a floor and a witness: w16/w32 on the amd64 cloud);
  - **the asm check names its loop (r390 F19):** in `rx__search`, E-find's `for (;;)` (the loop whose head is the find) holds no table load under (C), and exactly one per find under (A)/(B'), counted over the six patterns' armv8-a objects.
- **Where each runs (r390 F23):**
  - q16 plants and G2's q16 leg run on the MAC (`-fmemfn-simd=armv8-a`), because the x86 cloud cannot see them (S5654 at q16: 8.5M mismatches on the Mac in r390, invisible on amd64).
  - WV-w16 renders only at `-fmemfn-simd=x86-64`, which G2 runs on the amd64 cloud, with the counted floor of R_MAX + 1 sets.
  - So "one cloud mechrows run" becomes two: the cloud for x86 rows, and a Mac run for q16 rows (BOILERPLATE's row rules).
- **Sabotage plants (ids S5650-S5689; named here, added at the build):**

| id | plant | net (and where) |
|---|---|---|
| S5650 | entry test `n - pos < VW` -> `< VW - 1` (THE guard, alone; r390 F22) | G2's READS layout L, the guard page below the subject, with a reach floor: cells with n - pos = VW - 1, counted. Prototype: SIGBUS at every level (§4.3) |
| S5651 | whole-block bound `n - i >= VW` -> `>= VW - 1` | G2 guard page after the subject; ASan. Prototype: SIGBUS |
| S5653 | truffle without the 0x80 flip | G2 wrong answer on a set with members of 128..255 (cloud). Prototype: 4,257,309 |
| S5654 | q16 bit `x & 7` -> `x >> 5` | G2 q16 leg (Mac). Prototype: 3,464,855 |
| S5655 | first lane by the highest lane | G2 (every level). Prototype: 4,921,339 |
| S5656 | w16 covers() admits R_MAX + 1 ranges, writer writes R_MAX | G2 at x86-64 (cloud), the R_MAX + 1 floor |
| S5657 | `walk-vector-w32` / `-w16` deny unread | `tests/axes/memfn_arm.py`'s DIFFER class: its floor and witness (cloud). **Not** "ON default = ON denied", which an unread deny passes (r390 F24 found it inverted) |
| S5662 | `walk-vector-q16` deny unread | a pins cell like S4506's (`tests/memfn/span_pins.py`'s deny cell at armv8-a: wants 0 selectors and 0 level helpers), run by C18 on the Mac (r390 F24) |
| S5658 | the predicate ignores the art's levels (fires at OFF) | the OFF identity sweep (NEED kept); C18's exclusivity lint |
| S5659 | `- d` dropped from the call | G2 window cases at d > 0 |
| S5660 | `wf_ren_check`'s below-row rule deleted | **one test fixture in U1** feeding `wf_ren_check` a violating table (a predicated E-find row with no unpredicated row of the same keys below), shared with R-62's twin row (walk_table.md's "the check of a predicated row without its unconditioned row deleted"). Today nothing feeds it one, so the plant would be equivalent (r390 F25) |
| S5661 | the `MEMFN_FORMS` token not written | `tests/memfn/simd_guarded_check.py` (the stamp against the counted guarded text) and C11's movers half (integration.md §18.2), with reach counts: the witness patterns' ON artifacts, counted (r390 F27) |
| S5663 | (C) only: the pre-line written at d < 0 | G2 window case d < 0 behind a lookbehind, subject entry 0: guard page below (r390 F0) |
| S5664 | (C) only: the pre-line written outside NOP's nonempty guard | G2 frame case lo > n (the statement skipped): the caller's `lo` must be unchanged |

  S5652 (rev 0's dropped final-block condition) is withdrawn with the condition. rev 0's S5650 (the shift) is withdrawn with the shift. r390 showed both were equivalent alone.
- **PLAN (r390 F26):** a plant row "the level predicate admits WV-w32 at target x86-64". Its net is C18's exclusivity lint ("no helper of an unadmitted level appears") at every `--list-cpu-targets` row. The id and the row are added at the build, with that net named.

## 7. The timing rule's SHAPE (the rule itself is frozen in a later step)

- **Yardstick:** R-62's scalar row where it landed, else today's B-walk, as the OFF artifact. Both layers are reported (D147). Under (A), the OFF movers are ALSO judged against today's OFF (G3's lifted form).
- **Arms:** at each admitted level, V-L0 and V-L1 (the lead-in). Under the NEED, also (C) against a hand-spliced (B') (§3.6's overturning cell). Under (A)/(B'), a hoisted-tables twin ([MEMFN-ENTRYSINK]'s measured gain). The rule picks between arms before the run by a stated criterion, never after.
- **Patterns:** new ones, not used by the findwhy or loopmend nights, halved by hash (a choosing half and a judged half). They cover every written-compare band (1, 2, 3, 4, 5-8, 9+) and both window kinds: one-position (the 96 of 143 for which (C) = (B')) and near-miss (the other 47), plus R-64's six (`--no-captures` where they do not reach B-walk as written).
- **Texts:** no match; natural (prose, C source, CSV, a web log); packed matches; **packed near misses, alternating stops and gap8** (stops close together: every find a later trip under (B')); gap24 and gap100; **short calls: 0-15, 16-63, 64-255 bytes**, each cell a fresh call.
- **Judged:** pooled ratios by text kind (G1); worst-cell caps, the near-miss mean and the short-call bands (G2); per level and box (x86 verdicts on Zen 4; q16 per `vector-loop-mac-verdict`). Any losing cell carries its cause read from the emitted C, checked by one change (D233), and whether the same loss exists on another route today.

## 8. What is not in rev 1, with triggers (D77)

- **The SKIP ADVANCE sites** (STAY, EDGE, VMSPAN, VMSTRIDE; `memfn/src/memfn_sites.def:67-74`) take the complement test with the same block writers (r390 F8). Trigger: a timed loss at one of them, or [CLASS-RUN-SKIP]/R-54's per-state skip choosing a SIMD verdict.
- **R-53** (multi-position byte-set find, k = 1): H1's kernel is its text. Trigger: R-53's scalar form measured against its losses first (D210), then a SIMD request.
- **[OPT-SIMD-REVWALK]** (the scan edge's reverse class-run walk): a backward set-find, the kernel's mirror. Trigger: that row's own design step (it is filed after U3, owner 2026-12-09).
- shufti8 at w32 (about 8 ops against truffle's 11-17). Trigger: the rule shows w32 short of G1 on the census sets.
- A range form at q16 for one range (2 ops). Trigger: a q16 cell short of G1 where the set is one range.
- E-stmt's walks (`vector-loop-groups`). Trigger: the owner's yes to a second table, or pcrec dropping cover's C1.
- The writer's other callers (`generic.c`'s loops, `ofsskip.c`'s `set_at`), R-62's "out" list. Trigger: a loss traced to one of them.

## 9. Build units, re-cut from the homes (§3.2), in order

| unit | what | files (found by the grep named) |
|---|---|---|
| U1 (kit; no mover) | the (form, level) relation (H2): `mf_formdecl` over a typed input, vrun/mfind/vany/V moved in, `prefix_holds` generalised (H3); vany.c's mask-writer column (H1); the shared bitmap/truffle table functions (H5); R-62's predicate opening if R-62 did not land; the `wf_ren_check` fixture (S5660) | `memfn/src/kit.h`, `ofsskip.c`, `vrun.c`, `vany.c`, `window_vform.c`, `levels_c.def`, `window_ren.c`, `window.h`, `window_frame.c`; `tests/memfn/decider_census.py`/`.tsv` (`git grep -l wf_ren_check`). Check: identity sweep OFF and ON at every target, 0 movers; `run_g2_any.py`, G2-V, G2-N unchanged |
| U0 (main; (B') only) | the replaced-line primitive and its seam (§3.4 (B')), which also fixes the §3.1 drift | **moves:** `memfn/include/memfn.h` (`MF_SITE_ABI` define + history line, the member); `src/core/sb.c`, `src/core/internal.h`, `src/core/compile.c`, `src/gen/emit_compound.c`, `src/gen/memfn_sites.c`, `src/gen/memfn_stamps.c`; the 12 sink fillers (`git grep -l -E 'simd_open *=|\.simd_open\b' -- '*.c'`); spec limits.md §8.3¶1/¶3, match_api.md §6.3.10¶8/¶9, tuning.md §2.43¶4. **Re-cut:** `tests/memfn/d27_region/lib/d27.py` (blinded). **Checks moved:** `tests/memfn/simd_floor_check.py` ((b), (c), nbytes, exclusivity), `simd_guarded_check.py`, `target_text.py`, `span_vector_identity.py`, `routing_shape.py`, the libc census, the ~14 mech rows reading selector/bracket text (`git grep -l -E 'simd_open|__body\(' -- tests/mech`). **Read and held** (read `MF_SITE_ABI` by name, recompile only, no literal pin: `git grep -n MF_SITE_ABI -- '*.c' '*.h'` less comments): `memfn/src/compose.c`, `formhash.c`, `presence.c`, `window_ask.c`, `window_legacy.c`, `src/gen/memfn_sites.c`, `memfn/tests/g2/` (9 files, `g2_gen.c`'s ±1 cases relative), `tests/memfn/` (`arm_fixtures.c`, `d27_frame/d27_frame.c`, `mass_check.c`, `policy_check.c`, `proof_check.c`, `proven_check.c`, `run_decide_check.c`) |
| U0' (main; (C) only) | C18 (c)'s inserted-SIMD-FUNC leg, the exclusivity lint's body-line admission, limits.md §8.3¶1's sentence | `tests/memfn/simd_floor_check.py`, `docs/spec/limits.md` |
| U2 (kit) | the walk-vector form's three level rows (`insn`, `guarded_max`), its mask writers, the `levels_c.def` ops (§4.2's list, r390 F18) | `memfn/src/levels_c.def`, `levels.c`, `vany.c` (or its successor's name), `memfn/src/CLAUDE.md`, `Makefile` (`KITSRCS`) if a file is added, its `PROVENANCE.md` row |
| U3 (kit + main's abi ritual) | the row, its find and define, the placement's text (`wf_frame` under (C)), the denies, stamp, trace, with every pin in the same commit (Q36); the `rx_info.abi` bump (§5) | `memfn/src/window_ren.c`, `window_find.c`, `window_text.c` ((C)), `options.def`, `formhash.c`; `tests/memfn/renderer_rows.tsv`, `purity_rows.tsv`, `simd_accept.tsv`, `stamp_mover_census.py`, `rows_check.py`, `span_pins.py` (the q16 deny cell); `tests/axes/memfn_arm.py`, `tests/ci/cloud_axes_shards.tsv`; `docs/spec/registry.md`, `tuning.md`, `match_api.md`; the abi readers (§5's grep). `SIMD_GUARDED_BYTES` readers by role: writers `src/gen/memfn_stamps.c`, `stamp_kinds.c` (move); contract `docs/spec/limits.md`, `match_api.md`, `tuning.md` (move); recounting checks `tests/memfn/` (8), `tests/codegen` (3), `tests/cli`, `tests/resource`, `tests/mech/sabotages` (3) (read and held; re-pinned where they pin a count); design records and studies (never edited) (`git grep -l SIMD_GUARDED_BYTES`) |
| U4 (kit) | G2: the generated space of §5.2 at each level; the q16 leg on the Mac; w16 at x86-64 on the cloud with the R_MAX + 1 floor | `memfn/tests/g2/g2_win_gen.c`, `g2_win_run.c`, `memfn/tests/run_g2_win.sh` (`git grep -l B-walk`) |
| U5 (kit) | the sabotage rows of §6 and their reach; two runs (cloud x86, Mac q16) | `tests/mech/sabotages/`, `tests/ci/cloud_population.sh` |
| U6 | the rule, frozen; then the timing | `docs/dev/lanes/<lane>_rule.md` |
| U7 (r390 F28) | D239's landing gates: code critic r391 on U1-U5, then the full cloud suite on the landing sha | — |

Under (A): no U0 or U0'; U3 renders the call at every layer, and the OFF census plus the OFF movers' timing precede the landing (G3's lifted form). Under (B'): U0 lands and is reviewed by main before U3. Under (C): U0' lands with U3. In every case U1 and U2 come first.

## 10. Open questions (each with a slug and a recommendation)

- **`vector-loop-placement` (the owner, after main answers the NEED):** where the vector call sits. **Recommendation (§3.6):**
  - NEED kept: (C) now, with (B') as a second step only if the rule's hand-spliced (B') arm beats (C) by at least 0.05 pooled on natural text while holding G2 on dense, gap8 and the 0-15 band.
  - NEED lifted: (A), the owner-ruled shape, conditional on the OFF movers' short timing (no cell over 1.03).
  - (B) at neither.
- **`vector-loop-need` (main):** does R-64's NEED ("the default artifact does not move by a byte") stand, given that the owner's rulings prescribe (A)'s shape (§3.1)? **Recommendation:** main decides. The note selects either way (§3.6).
- **`vector-loop-hold` (main, r390 F5):** does D239 cover the pcrec hunks? (A) has none. (C) has a check and a spec sentence. (B') has `src/` hunks under D212 add. 1's optimization hold, where add. 4 is the precedent for an owner exception. **Recommendation:** main states it for (C)'s and (B')'s hunks before the placement question, so the owner is asked once.
- **`vector-loop-body-line` (main, r390 COORD-1):** is (C)'s body-level, ON-only plain call line consistent with D155 item 6 as add. 3 relaxed it? **Recommendation:** yes. Add. 3 keeps only "no `#if` in the body", and the bracket writes none.
- **`vector-loop-drift-k` (main, r390 F12):** the pre-existing limits.md §8.3¶1 drift as a K entry. **Recommendation:** file it whatever the placement. Under (B') its fix IS U0's primitive.
- **`vector-loop-mac-verdict` (the owner):** the verdict grade of the q16 cells. D147 add. 8 refuses aarch64 SIMD-on forms without Mac readings admitted as verdict-grade, and add. 8.1 admitted them for NEON V's cells only. **Recommendation:** ask for an 8.2 on 8.1's terms for walk-vector-q16. Until then q16 lands as CANDIDATE (D155 Q-R9-2) behind the OFF switch, not ACCEPTED (r390 F29).
- **`vector-loop-sse2-row` (kit):** the w16 row at `-fmemfn-simd=x86-64`. **Recommendation:** build it (eq-OR at most 3 members, or ranges at most 4: 119 of 143 census sets at ranges <= 4), the 4 labelled UNMEASURED, and let the rule keep or delete the row.
- **`vector-loop-floor` (kit):** a compare floor such as R-62's 4. **Recommendation:** none at rev 1. Every set is exact, and the rule reads every band.
- **`vector-loop-one-member` (kit):** D1w (one-member WALK) sites. **Recommendation:** no special case. eq-OR at K = 1 is vany's kernel, U3 counts the population, and the rule reads it.
- **`vector-loop-groups` (main):** E-stmt's walk arms (`pf_walk`, `pf_walk_bounded`), where four of R-64's six land with groups. **Recommendation:** not in this build (a second table). Trigger: the owner's yes, or pcrec dropping cover's C1.
- **`vector-loop-layer-axis` (kit manager, H4):** retire the finder's dead layer axis, or keep it dead with the register row. **Recommendation:** keep it dead with the row (its trigger is W64).

## 11. Evidence

Rev 0 (`docs/dev/lanes/r64des_evidence/`, re-used): `premise.sh`, `stopsets.py`/`.tsv`, `exact_selftest.py`, `vfind_proto.c`, `sse2_ranges.c`, `finds_per_call.py`/`.tsv`, `sitemap.sh`/`.txt`.
Rev 1 (`docs/dev/lanes/r64des2_evidence/`):
- `premise_7fa61bcd2.out` (48 of 48 at this lane's base);
- `bytes_per_call.py`, `bytes_per_call.tsv` (1,573 cells), `bytes_summary.py`, `bytes_summary.txt` (Tables 1-3);
- `splice.py` (the four placements into a real artifact) and `a_census.py`, `a_census.tsv` ((A)'s OFF census and the splices' answer check);
- `asm_d8/` (`\d{8}`'s off, a0, b and c disassembly, gcc-16 -O2);
- `vfind2.c` (vany's shape with plant switches, both-side guard pages, q16 native and w16 under Rosetta).
