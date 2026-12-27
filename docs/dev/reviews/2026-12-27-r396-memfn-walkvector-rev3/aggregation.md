# CRITIC aggregation: r396 memfn-walkvector-rev3

## Per-id status

- R2 (aggregation half, one-table/one-walk shape): PARTLY. Settled: ONE table (§3.2 H2: `formlevels.def` -> `mf_formlv[]`, `FLV_*` from the same lines), owner levels.c, a member x column table with a NULL rule, and §4.8's fact columns taken. Open:
  - V's own walker is not a SMALL deviation, and its stated reason (MF_TRACE, a decline) fails by reading (AGG-1);
  - row (4)'s vany trigger collides with row 51 (AGG-2);
  - the WV ladder has no named walker, since `fn_rungs` is static over `fn_table` (AGG-4b).
- R5: PARTLY. Settled (§3.2 H3, §3.4.3):
  - a slot walked AFTER `ren_find`, by `kit_walk`, with `opt` `walk-vector`;
  - the plan holds both rows (`wf_plan.fn`/`wf_fx.fn`);
  - no look-down predicate, and `fn` placed last for S2982.
  Open: the `fn` column restates the row key, and the WV `over` is a third spelling (AGG-3); the one-accessor comment goes false unstated (AGG-4a).
- R6 (aggregation half, one-writer shape): PARTLY (nearly FIXED). One block writer and one token writer for FUNC/V/vany (H6). The render diff parent vs r6 is EMPTY, and the r6 identity sweep reads `default`, `x86-64-v3` and `armv8-a` DONE rc=0 (RD/sweep_r6/STATUS; `x86-64` not yet recorded when read). The fit test waits for its second caller at U3 (D77-correct). Residue: vany keeps a private include report (AGG-5).
- R8: FIXED. §3.2 H5: V's `bb` lookup is THE q16 bit (the `vshlq_u8` spelling is dropped), and the membership-writer / reduction split is stated. No other `vqtbl`/`vtstq`/`vshlq`/`_mm*_shuffle_epi8` spelling exists outside levels_c.def (grep of src, memfn/src, lib, cli: one file). A sibling note on mfind's K = 1 eq mask is under AGG-8 (not blocking).
- R10: FIXED (one-range-source shape). §3.2 H5: `kit_set_ranges` is the enumerator, and `kit_set_test` becomes its text writer. There is no other range enumerator in memfn/src (the 256-loop census: generic.c:116 is the only maximal-range walk). Residues: home and prefix (AGG-8); R-62's walk_table.md:23-25 still says "Its loop gets one more output" of kit_set_test, a hand-off rev 3 covers only for "R-62 lands first".
- R11: PARTLY. §3.7 row 61 COUNTS B-memchr, B-pair and B-hors with triggers, but the stated join (`fn` column, "one value each") fits only WALK: memchr/pair `break` and carry state, and B-hors has no find. B-pair's trigger is already met through B-fn, and it collides with row 38 (AGG-6).
- R12 (only the rows the changed homes touch):
  - 19 PARTLY: "fires at U1, considered", deferring to row (4), whose V half fails AGG-1.
  - 38 FIXED: added, fires at U2 and R-62, "considered, not ridden, trigger kept" (row 46's precedent shape). The B-pair join reopens it later (AGG-6).
  - 44 FIXED: rides at U1, with the left half conditioned on the 0-byte rule (which held so far: R6).
  - 46 FIXED: considered, with a reason.
  - 51 PARTLY: CORRECTED at U3, but that makes row (4)'s vany trigger fire (AGG-2).
  - 56 OPEN: the disposition describes the wrong row, the real event fires at U1, and U3 adds an index writer (AGG-7).
  - 61 PARTLY: counted (AGG-6 on the join). Its gate-column sentence cites "main ... requests.md (r395 items), item 1" and "main corrected register row 61's gate column". At the freeze, `RD/R/subject/requests.md` has no "r395 items" (grep: none), and architecture.md:681 still reads "S-M each, an abi event, timed". The record is main's and owed (COMMON's quote); the subject should cite the message, not a record that does not exist yet.
  - PROPOSED 1: trigger "K264's repair", a real event. 2: "the next bracket kind StrBuf gains, or the next edit of either pair", real. 3: W64, real. 4: the V trigger is real (neon_v.md §14 F-4 exists); the vany trigger collides (AGG-2), and the row itself is not SMALL as written (AGG-1).

## Findings

### AGG-1 (CONFIRMED by reading, design/maintenance, effort S, blast radius U1 + register row (4)): the V half of H2's "own walker" deviation is not SMALL, and the reason the doc gives for it does not hold
- **Where:** rev 3 §3.2 H2 "ONE walk, and the noted deviation", the member x column table's `walker` row, §3.7 PROPOSED row (4), §10 `vector-loop-v-vany-walkers`.
- **The rule it is weighed against:** architecture.md (40db0b691) Judgement (e): "NOT COVERED: a second permanent mechanism; ... a deviation that is not small. SMALL means it touches one site, adds no new reader of another unit's structure, and changes no seam", and tier 2 "One question, one primitive": "A small, local second walk is still a second mechanism." (The doc attributes "one walk" to neon_v.md §4.8. `git show 2e22f02c9:docs/design/memfn/neon_v.md | grep -n -i 'one walk'` prints nothing. The rule is architecture.md's.)
- **Not small by the register's own test:** it is TWO sites (window_vform.c `vs_level_of`, vany.c's level loop in `mf_kernel_find_any`). After U1, both walkers read rows of `mf_formlv[]` (levels.c's structure). Today each reads a file-local table (`v_levels[]` window_vform.c:195, `vany_levels` vany.c:111). So U1 gives each a NEW reader of another unit's structure.
- **V's stated reason fails by reading:**
  - (1) "a contract plus trace would add MF_TRACE records": gate.c:27-29 says "MF_TRACE (off by default) is a scratch-build switch ... Nothing it writes reaches an artifact". The records are a trace-build fact, not a byte.
  - (2) "could decline V at an INLOOP-policy site (vrun's SIMD contract serves NONE and SIZE only)": that holds only if V's level rows borrow vrun's contract. V's own span rows are ALREADY `kit_walk` rows at the same define phase, with their own contracts: `wf_spanrows[]` S_VWIN/S_VSCAN carry `ct_s_vwin`/`ct_s_vscan` (`WF_CT_S`, window_span.c:89-99, walked by `kit_walk(&wf_spantable, ...)` at :191). A V level row carrying a contract that serves what V's chosen span row served cannot decline where that span row was CHOSEN.
  - (3) "V's x86 row has no deny": `kit_row_denied` already handles a NULL `opt` (compose.c:79, `t->opt && ... kit_opt_denied(.., t->opt(i))` with `kit_opt_denied` of NULL as today's `!r->deny ||` test).
  - So for V the general form (a `kit_walk` over V's rows) looks reachable at 0 artifact bytes. (SUSPECTED for the 0 bytes until built: the level-admission test moves from `art->levels >> lv` into the contract's target field, and that needs its own check.)
- **vany's half is defensible:** it has no site and no `mf_art` (`mf_kernel_find_any` takes a target), and `walk_row` dereferences the contract (`gate_check(c, ..)` -> `uses_at(c, ..)`). So the only gap there is the trigger (AGG-2).
- **Fix (text):** either move V under `kit_walk` in U1 (its rows carrying V's span-row contract), or keep it and write row (4) honestly: two sites, new readers of levels.c's table, an implement-then-replace (Judgement's own allowance), with the trace/decline sentence corrected. Drop the "neon_v.md §4.8 'one walk'" citation.

### AGG-2 (CONFIRMED by reading, doc/design, effort XS, blast radius register rows 51 and (4)): PROPOSED row (4)'s vany trigger is an event the doc says happens at U3, where U3 keeps vany's walker
- §3.7 PROPOSED row (4): "Trigger, vany: its routing (row 51's event)".
- The same table's row 51 says "**CORRECTED at U3:** the walk form's level bodies are vany.c's kernel, its first product caller. The row's status changes at U3's landing. vany's own entry stays unrouted".
- So by the doc's own row 51, "row 51's event" happens at U3. That fires row (4)'s vany trigger at U3. Yet U3 keeps vany's walker: "V and vany keep their own walkers", and U3's files do not touch it.
- Either the trigger fires and is not carried (a trigger that does nothing), or "routing" means routing vany's OWN entry, `mf_kernel_find_any` reached by a pcrec site. That is a different event, and it is not row 51's once row 51 is corrected at U3.
- **Fix:** state row (4)'s vany trigger as its own event ("a pcrec site reaches `mf_kernel_find_any`'s own entry, or vany's entry gains a deny"). Or say what U3 does with vany's walker when row 51 is corrected. The V trigger "its next level row or an x86 deny (neon_v.md §14 F-4)" is a real event: F-4 exists, with trigger "the dev box's x86 V development" (neon_v.md:1584-1586).

### AGG-3 (CONFIRMED by reading, maintenance/design, effort S, blast radius U2 + U3 + R-62's row): the new `fn` column is a narrowed copy of the search row's key, and the level rows' `over` list is a third spelling of the same fact
- **The fact:** "this function serves B-walk and B-walk-table". Rev 3 spells it three times:
  - (1) the rows' existing key: `RB_WALK` is `{ E_FIND, REN_PICK(FF_WALK), "B-walk", NULL }` (window_ren.c:146), and R-62's row is "E-find, `REN_PICK(FF_WALK)`, id `B-walk-table`" (`git show a7144654c:docs/design/memfn/walk_table.md`:17);
  - (2) the new `fn` column, `REN_FN_WALK` on exactly those two rows (§3.4.3, H3 item 3);
  - (3) the WV level rows' `over = { "B-walk", "B-walk-table" }` (H2 table, §4.2).
- (2) is a function of (1) on every row: E-find plus the WALK pick. E-stmt's WALK rows have frame E_STMT. The plan already holds the pick (`wf_plan.pick`, window.h:224, "B: the FIND slot's pick"). architecture.md "One table per slot": "mapping it onto a smaller enum or keying rules on a label instead of on facts drops rows silently".
- **Failure scenario (main's PREFERRED order, branch 1):** R-62 lands first, so `B-walk-table`'s positional initializer is written before the `fn` column exists. U2 then adds `fn` LAST (§3.4.3: positional, last). A row that omits a trailing positional member gets 0. If `REN_FN_NONE` is 0 (the natural "none") and U2's edit misses that row, every B-walk-table site renders unwrapped, with no refusal. And since (3) still lists `B-walk-table`, the WV rows' OVER would admit a body that is never there. No check named in §6 ties (1)-(3) together.
- **Fix (one spelling):** `fn_walk_holds` reads the chosen row's key or the plan's pick (`w->pick == FF_WALK`, frame E-find, no fused row), so there is no column. Or the slot row carries a `ren_key`-style key set, which is how E-find's other steps join later (row 61): a slot row per step keyed by its pick, the house key mechanism. The WV rows' OVER names the SLOT row (`walk-fn`), as FUNC's PREFIX OVER names the row it is handed. The level body is the set kernel whichever search row the function wraps, so it does not depend on B-walk against B-walk-table.

### AGG-4 (CONFIRMED by reading, maintenance/design, effort S, blast radius U2/U3 window_ren.c, ofsskip.c): `ren_fn[]` breaks window_ren.c's one-accessor rule unstated, and the split ren_fn[] + wv_table leaves the WV ladder with no named walker
- **(a) The renderer tables' ONE accessor.**
  - window_ren.c:27-29: "Every renderer table is a plain first-match array read through ONE accessor, ren_find". :48-54: "THE ONE ACCESSOR of every renderer table ... The stated exceptions beside it (W11, r98 R26): wf_legacy_stream ... and wf_arm_pick".
  - Rev 3 places `ren_fn[]` in window_ren.c and calls it "a new E-find renderer table" (§3.7 row 38). It is walked by `kit_walk`, not `ren_find`.
  - Taking `kit_walk` is the ruled R5 (a) shape, and it is the right one for a row with a deny (wfS is the in-frame precedent: window_span.c:160, a `kit_table` with `opt`, render and define columns). But the header's claim and the exceptions list become false.
  - §9.2's Files names only window_ren.c:24-26 (the "inline" sentence), not :27-29 or :48-54.
  - **Fix:** name ren_fn[] as the stated `kit_walk` exception (or home it beside wfS as a frame-level table), and amend both comments in U2's list.
- **(b) One table with slots, or two tables.**
  - The house shape H3 cites is ONE `kit_table`, `fn_table`, with a `slot` column (ofsskip.c:579, `fn_slot`). `kit_walk(&fn_table, FN_BODY|FN_PREFIX, ..)` and the PREFIX walk are handed the BODY row.
  - Rev 3 builds TWO new tables for one function: `ren_fn[]` (slot NULL, one row, U2) and `wv_table` (the level rows, U3, H2 walker row and §4.6).
  - **The ladder.** §3.4.4 says the WV ladder is "FUNC's rule (`fn_rungs`, ofsskip.c:646-660)". But `fn_rungs` is `static` over `fn_table`, and its name lookup `fn_row_named` walks `fn_rows[]` (ofsskip.c:636-642).
  - §9.3's ofsskip.c entry is "(the fit test)" only. So as written, U3 writes a SECOND rungs walk over `wv_table` (a private copy of fn_rungs + fn_row_named).
  - **Fix:** either (i) `ren_fn[]` takes a slot column (FN for `walk-fn`, PREFIX for the WV rows), and `fn_rungs`/`fn_row_named` are generalised over `(kit_table, name accessor)` at U3, its second caller; or (ii) keep two tables and name the generalised ladder walker in U3's What/Files. Either way the ladder has one walker.

### AGG-5 (CONFIRMED by reading the prototype tree, maintenance, effort XS, blast radius vany.c): H6's patch leaves vany's own include report beside `kit_level_block`'s
- In `RD/proto/r6/tree/memfn/src/vany.c` (H6's `r6_shared_writers.patch` applied), :265-267 still read `*includes = 0; for (lv ..) if (levels & 1u << lv) *includes |= kit_level(lv)->includes;` (today's vany.c:256-258). Each level's `kit_level_block` call ORs the same bit again (levels.c:128-136).
- The bytes and bits are the same, so the 0-byte claim holds. But the "one include report" home that H6 claims (r395 R6, row 44's left half) has two writers in vany.
- Also, `vany_level` discards `kit_level_block`'s rc (`(void)kit_level_block(..)`, :202).
- **Fix:** keep `*includes = 0`, delete the OR loop, and return the rc through `vany_level`. Name it in §3.2 H6 / §9.1.

### AGG-6 (CONFIRMED by reading, design, effort S (text), blast radius row 61's three counted members, row 38): the stated join for E-find's other search steps is a WALK-only shape. B-pair's trigger has already fired, and its join collides with row 38
- §3.7 row 61 (and §8): B-memchr, B-pair and B-hors each "joins the function slot by its search row's `fn` column", one value each. But the slot's contract (§3.4.2: "The function reads only S, N, C and file-scope tables, nothing of the frame (no F, no bound, no hook)"; the call `C = <H>wv(S, N, C);`) fits only B-walk:
  - **B-memchr's** find leaves the frame's loop: `if (!Q) break;` (window_find.c:77-78). A function needs a miss value and a second call-line shape.
  - **B-pair's** find also `break`s (`if (p >= N) break;`, :109). It reads LOOP STATE declared before RAISE and kept across restarts (`b_pair_state`, :116-121; the `wf_support` PAIR row: "the frontiers are the search's own state, declared before the loop and kept across restarts"). A function needs that state in and out.
  - **B-hors** has NO find: its row's `find` is NULL (window_ren.c:150-153). Its step is the loop HEAD `d_hors_head` (:184-201), which holds the bound and a `continue` through the STREAM's text. A slot that "replaces the FIND alone" (H3) has nothing to replace there.
- **B-pair's trigger** is "a PAIR SIMD row on E-find". That exists today: B-fn (`ren_fused[RF_FN]`) renders fn-pair "and its PREFIX SIMD rows (vrun) under -fmemfn-simd" (window_ren.c:209-212; `b_fn_holds`'s comment :82-85). And a function slot over B-pair is a second "E-find search as a file-scope function" mechanism beside B-fn, which is exactly register row 38's question (`ren_fused` second-guessing `fn_rows`).
- So r395 R11 ("the wrapper is built WALK-only, so the next correction repeats R5's shape") is answered by counting, not by a general form.
- **Fix (text):** for each member, state what the function contract must gain (a miss value; state parameters; the head, not the find). Restate B-pair's trigger as "a PAIR form on E-find outside B-fn", with row 38 named as the one that decides it. Or say plainly that the slot is WALK-shaped and that the first non-WALK member is a contract change with its own design.

### AGG-7 (CONFIRMED by reading, doc/design, effort XS-S, blast radius U1 generic.c, U3 kernel offset column): §3.7's row 56 disposition describes a different row. The row's real event fires at U1, and U3's offset column adds a signed-offset writer
- Register row 56 (architecture.md:676 at 40db0b691) is "the kit's below-candidate CORE bound and signed-offset index, one writer each". Its sites: "window_text.c `wf_lower` onto `kit_back_bound`; generic.c `at` onto window_text.c `wf_at`". The membership choosers are only NAMED. Its event: "the next change that edits window_text.c or generic.c under a mapped architecture note". Its deletes: "1 bound spelling, 1 index spelling".
- Rev 3's row 56 line calls it "the membership family's choosers over `kit_set_test`", says it is "Ridden for its range half" (the row has no range half), and never dispositions `at` -> `wf_at` or `wf_lower` -> `kit_back_bound`.
- U1 edits generic.c (H5's `kit_set_ranges`), so the event fires. generic.c `at` (generic.c:100-106) and `wf_at` (window_text.c:78-84) are the same three-way writer (`%ld` against `%d`).
- U3 then adds the kernel's offset column, whose text is `C + d`, `- d`, `- k`/`+ k` (§3.4.4: "written `- k`/`+ k` at d = -k"). That is a third signed-offset index writer unless it calls `wf_at`. The level body is window-family text (`S`, `N`, `C` names), so `wf_at` is in reach.
- **Fix:** restate row 56 by its own words. Either ride its XS index half at U1 (`at` onto `wf_at`, byte identity) or answer "fires, not taken" with a trigger. State that U3's offset column writes through `wf_at`.

### AGG-8 (standing question (a), sibling of a family; SUSPECTED, maintenance, effort XS): `kit_set_ranges` is the next member of the `kit_pos_*` set-fact family, homed in a text writer's file
- kit_pos.c is "the position questions: the set family `kit_pos_*`" (memfn/src/CLAUDE.md). It holds `kit_pos_count`, `kit_pos_shape`, `kit_pos_two`, `kit_pos_first`, `kit_pos_full` and `kit_pos_class_of` ("THE ONE SPELLING ACCESSOR"; kit_pos.c:15-75).
- "The maximal ranges of a set and their count" is a set fact of the same kind. It has three readers named by rev 3 (kit_set_test's text, WV-w16's writer and covers(), R-62's sum), two of them not in generic.c.
- H5 puts it in generic.c (the generic scalar ROW's file) as `kit_set_ranges`. That is a sibling outside its family's home, under a second prefix.
- **Fix:** `kit_pos_ranges` in kit_pos.c, with `kit_set_test` (generic.c) its text writer. Byte-neutral, and the same U1 split.
- Also the second standing-question note, for the record and NOT a finding: mfind's SIMD mask (vrun.c:581-583, `m = MOVEMASK(EQ(LOAD(..), va))`) is the K = 1 member of vany's eq-OR membership writer. It stays a separate spelling after H5. It is a measuring instrument (D197, "unpicked, never a pick"), so D77 holds: trigger = mfind's promotion or its next text change.

## PROBED-AND-HELD

- **Declared-table census** (memfn/src, `grep -n -E '^\s*(static )?const [A-Za-z_0-9 ]+\*?\s*[a-z_0-9]+\[[A-Z_0-9]*\]'`, plus the `kit_table` instances, `*.def`): 9 `kit_table`s (fd, arms, fn, pc, runcmp, wfE, wfM, wfA, wfS) and the renderer arrays (ren_skel, ren_search, ren_stream, ren_check, ren_fused, wf_support, wf_srows). Level-ish tables: levels.def/level_table, levels_c.def, vrun `ops_of`, `mfind_simd`, vany `ops_of`/`vany_levels`, V `v_levels`/`nib_ops`/`tbl_ops`. NO existing (form, level) relation exists, so `formlevels.def` is a new home, not a copy. It absorbs `vrun_levels`, `vany_levels`, `v_levels`' data, `mfind_simd` and the `*_decl` structs; both `ops_of` go to levels_c.def.
- **No existing home for `wf_plan.fn`:** the plan's piece slots are skel/srch/fused/strm/chk (window.h:228-232). `fn` is a new piece slot beside them, not a second copy of `.fused`.
- **H6's writers cover every site:** bracket opens in memfn/src are ofsskip.c:698 (kit_selector's call line, its own writer), :797, vany.c:172 and window_vform.c:294; token writes are ofsskip.c:829-831 and window_vform.c:304; level include reports are ofsskip.c:798, vany.c:258 and window_vform.c:295. The patch converts all three block/token sites (residue AGG-5). There is no fourth block or token writer.
- **The membership split leaves one spelling per algorithm at q16 and x86 truffle:** V's x86 bit is a shuffle lookup of the bit table by the high nibble (window_vform.c:126-128), the same "lookup, not shift" choice as q16's `bb`.
- **`kit_opt_denied`** takes a NULL name (options.c:94-97), so a NULL `opt` column is a no-deny under `kit_walk` (supports AGG-1 (3)).
- **MF_TRACE never reaches an artifact** (gate.c:27-29; `GATE_TRACING` is a compile-time 0 unless MF_TRACE, kit.h:1751-1755).
- The render diff (`RD/render`, parent vs r6) is empty, as read from the coordinator's prepared evidence. No compiles were run by this lens (0 of 300). The minimum witness: reading only; no pattern was compiled.

## End

CRITIC COMPLETE
