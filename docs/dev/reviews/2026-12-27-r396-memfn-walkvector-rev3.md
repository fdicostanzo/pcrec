# r396: memfn-walkvector-rev3 (DESIGN mode, SIZED re-check, the last check before the build go under D239) — DRAFT, dispositions PROPOSED — RULED (kit manager, 2026-12-27): all proposed dispositions ACCEPTED; AGG-1: move V under kit_walk in U1 if the render diff and sweep show 0 bytes, else the honest deviation; AGG-3: no `fn` column, fn_walk_holds reads the plan pick and the WV OVER names the slot row

## Subject
- `docs/design/memfn/walk_vector.md` **rev 3**, doc commit b648d0d55, on `lane/memfn-r64` @ 2e22f02c9 (both by `git rev-parse` at 00:44, 2026-12-27). The diff reviewed is rev 2 (cac03afbe, r395's subject) to rev 3, shipped as `R/subject/rev2_to_rev3.diff`.
- BUILD TREE: `lane/memfn-r64` @ 2e22f02c9. `git diff --stat origin/main lane/memfn-r64 -- src cli lib memfn/src memfn/tests tests scripts Makefile` is EMPTY, so its code is origin/main 40db0b691. The review tree is a worktree of it, built once (`nice make -s -j2 CC=gcc-16`, about 1 minute). No finding.
- Client in force: R-62's `walk_table.md` on origin/lane/loopmend @ a7144654c (not landed).
- Rulings frozen at 40db0b691. decisions.md is identical at 2e22f02c9, and plan.md is blob 89d574d97 at both.
- **FREEZE NOTE (records):** main's r395 answers (message of ~00:25; the five items) and main's "row 61 corrected" have NO record at the freeze.
  - requests.md has no "r395 items", and architecture.md:681 (row 61) still reads "S-M each, an abi event, timed".
  - Rev 3 cites "main, 2026-12-27, requests.md (r395 items)" in §0 and §3.7 row 61, and in five §10 entries, as if the record existed. The launcher says main pushes the record in the morning.
  - Critics were briefed on the launcher's verbatim quote.
- **FREEZE DRIFT at hand-back (01:05, after `git fetch origin`):** none. `lane/memfn-r64`, origin/main and origin/lane/loopmend did not move.

## Evidence re-run at setup (coordinator; `.coord/process.md`)
- **wv_cand.sh** (rev 3's candidate-terms model, §4.3's new table): reproduced the committed `wv_cand.out` exactly, all 21 (layout, plant) lines.
- **The two U1 prototypes the lane could not run**, now run. Each tree was a `git archive 2e22f02c9` export with denylisted files removed, `build/` seeded, the patch applied, and `build/pcrec` deleted, then rebuilt with gcc-16. Each patch's symbols were verified in the built library.
  - **H6 `r6_shared_writers.patch`:**
    - the render diff (`g2_gen_render.sh`) against the parent is **EMPTY** (96 files);
    - the `emit_sweep` identity sweep against the parent, over the c-default, c-vm and composition streams, gives **movers 0 and asymmetric 0 at every arm**: default, `-fmemfn-simd=x86-64-v3`, `armv8-a` and `x86-64`. Reach is 8,179 of 8,858 argv patterns and 40 of 521 composition files; the self-check passed.
  - **§6's reach plant `r3_reach_plant.patch`:** the render diff moves 7,079 lines, in vany's and vrun's level text and in mfind's text. But it does not move mfind's level helpers or V (READY-U1-3).

## Verdict
| unit | verdict | deciding |
|---|---|---|
| U1 the ONE (form, level) table | **ready with listed text fixes** | r395's blockers are closed. R2 now has a table, an owner, a NULL rule and named walkers. R3 has a render diff that reaches every member. H6's 0-byte claim HOLDS on the run prototype. What is left are choices the text leaves to the builder and missed readers and anchors: READY-U1-1..10, AGG-1, AGG-2, AGG-5 |
| U2 the wrapper (slot) | **ready with listed text fixes** | R5 (a) is taken as ruled. Its residue: the `fn` column restates the row key (AGG-3), the one-accessor comment (AGG-4a), and row 61's join is WALK-only (AGG-6) |
| U3 the vector rows | **ready with listed text fixes** | R1 and R4 are FIXED. The ladder was hand-executed and equals §4.2's table, and the w32-to-w16 whole fall gave 0 of 12.1M cells x 9. Residue: the ladder has no named walker (AGG-4b), the C9 -O0 generalisation has no plant of its own (READY-U3-2), the offset writer (AGG-7), and three DOC sentences |

**Overall: READY WITH LISTED TEXT FIXES.** No answer-level or speed-level finding. Every item is a text fix inside the design, with no measurement and no owner ruling needed. Two items need a kit-manager choice inside the text:
- AGG-1: move V under `kit_walk` in U1, or keep it as an honestly stated deviation;
- AGG-3: drop the `fn` column, or keep it with a tie check.

One item needs main's record: the FREEZE NOTE. Rev 3.1 can be checked by the kit manager by diff. No further critic round is recommended, unless AGG-1 is answered by moving V under `kit_walk`. That move is a new 0-byte claim with no evidence yet, so it would need the same render diff plus sweep that H6 got here.

## Lenses as run
| lens | model | question | why chosen |
|---|---|---|---|
| ready-u1 | opus | Can U1 be built as written, at 0 bytes, with true cites, a complete reader list (grep and role) and checks that can fail? Includes the two prototypes | the launcher's staffing; readiness, one critic per build unit |
| aggregation | opus | In the changed homes (H2, H3/§3.4.3, H5, H6, their §3.7 rows): a second mechanism, private copy, narrowed table or look-down walk? Plus the two standing questions | the launcher's staffing |
| ready-u3 | opus | §3.4.4 / §4.2 / §4.3 correct and complete, and can each §6 U3 row fail? The round's only plant owner | **added by the diff rule:** rev 3 CHANGED §3.4.4 (the ladder bullet with `rungs`, the selector bullet, the return line's "next lower RENDERED level") and §4.3 (the two-clause guard, "no tail stage", a new wv_cand table) |

- **Not staffed:** ruling, complexity, check-adequacy.
  - Ruling: the rulings are main's verbatim, and the round is sized.
  - Complexity: no new loop over a user-controlled size since r395.
  - Check-adequacy: the §6 rows were given to ready-u3.
- **Verifier: none.** The coordinator verified inline (`.coord/process.md`):
  - anchor_map on the r6 tree (READY-U1-1);
  - Makefile:142 (READY-U1-5);
  - gate.c:27-29, window_span.c:89-99/:191 and compose.c:75-79 (AGG-1);
  - window_ren.c:27-29/:48-54 and ofsskip.c:636-648 (AGG-4);
  - architecture.md:676 (AGG-7: PARTLY, see below).

  All HOLD except where marked.

## Findings (consolidated), with PROPOSED dispositions

### U1
- **READY-U1-1** (CONFIRMED; coordinator re-ran anchor_map): H6 strands six sabotage anchors §9.1 does not list.
  - The six: S2995, S3001, S3002, S724 (ofsskip.c:797-798), S3526 (window_vform.c:260, the blank line H6 moves) and S3535 (:296).
  - In the r6 tree each has count 0; at the base none is stale.
  - The bracket and include rows become ONE site shared by FUNC, V and vany.
  - **FIX-NOW (text):** list them, with each row's re-anchor site (`kit_level_block`, `vs_blk_text`) and a REACH check.
- **READY-U1-2 = AGG-5** (CONFIRMED by reading the prototype; two lenses): H6's patch keeps vany's own include-report loop (vany.c:256-258) beside `kit_level_block`'s OR.
  - So the "one include report" has two writers.
  - S3004's plant on vany's loop becomes EQUIVALENT: its only net, targets_check's includes test, cannot fail.
  - `vany_level` also discards `kit_level_block`'s rc.
  - **FIX-NOW (text):** delete vany's OR loop (keep `*includes = 0`), return the rc, and re-aim S3004 at `kit_level_block`'s OR line (shared with READY-U1-1's FUNC/V include rows).
- **READY-U1-3** (CONFIRMED from the coordinator's r3 render diff): the reach plant's mfind byte sits in the SWAR BODY's line (vrun.c:609, the `else` branch), not in the level helper.
  - The proof: mfind-generic-1, where no level renders, moved.
  - V is not planted at all; v/ did not move.
  - So the render diff's own sabotage proves only 2 of the 4 members H6 changes.
  - **FIX-NOW (evidence + text, XS):** move the mfind byte to the `if (fall)` line (vrun.c:604), add a V byte (vs_span_fn, window_vform.c:259), and re-run once at U1.
- **READY-U1-4** (CONFIRMED by reading): H2's typed `render` column cannot hold V's block writer or vany's level text as stated.
  - V's block writer has a different signature, writes its own head, has no `fall`, and returns two out-strings.
  - vany has no `art` and no hooks.
  - **FIX-NOW (text, S):** give V's and vany's rows a NULL `render`, with their writers named in their own walkers (only level, opt, name and mask columns are data), or state the adapter struct and the head rule.
- **READY-U1-5** (CONFIRMED; Makefile:142 `-std=gnu11`): "`mf_lvin` as FIRST member" of `fn_in` must be a NAMED member (an anonymous tagged struct needs `-fms-extensions`).
  - About 21 accesses (10 in ofsskip.c, 11 in vrun.c) and the positional literal at ofsskip.c:849 are rewritten.
  - Anchors S718, S753, S796 and S799 move.
  - **FIX-NOW (text):** name the member, the literal and the 4 rows, or give `prefix_holds` an accessor so no anchor moves.
- **READY-U1-6** (CONFIRMED by reading): the re-aimed `simd_guarded_check.py`'s "a member with no pin is not left uncounted" collides with vany's two rows (guarded_max 0, no `simd_bounds.tsv` row).
  - **FIX-NOW (text):** state the rule, e.g. rows of an unrouted form are listed by name as UNROUTED with a counted floor of 2, and every other row must match the tsv.
- **READY-U1-7** (CONFIRMED by reading; the decision now exists): the U1 rule "takes the writers if the render diff and the identity sweep show 0 bytes" does not isolate H6 at U1, because any U1 byte fails it.
  - H6's isolating measurement is this round's: proto/r6 shows an empty render diff and 0 movers at all four arms.
  - H6's "It was not built here" is now stale, and "FUNC, V and vany call them" is wrong for the token writer: vany writes no token.
  - **FIX-NOW (text):** record the decision on r396's evidence: U1 TAKES `kit_level_block`/`kit_note_form`, as its first commit against the parent, with its own render diff plus sweep. Drop the per-form fallback and correct the caller sentence.
  - This also settles R6's "otherwise" branch (the kit's R0) in favour of the shared writers.
- **READY-U1-8** (CONFIRMED, minor): three things a builder must guess:
  - the `FLV_*` tokens need an identifier argument in `MF_FORMLV`;
  - vany's row order is byte-relevant (ascending, each falling to the previous);
  - vany's `kit_level_c` call has no `art`.
  - **DOC.**
- **READY-U1-9 = aggregation's R10 residue** (CONFIRMED by reading; two lenses): `kit_set_ranges(set, lo[], hi[], max)` leaves open three things:
  - the return value when the count exceeds `max`; WV-w16's covers() needs the TRUE count;
  - the element type;
  - the full-set case (generic.c:120).

  Under §9's own order (U1 first), the live branch is "R-62's sum reads `kit_set_ranges`". That contradicts walk_table.md@a7144654c:23-25 ("its loop gets one more output"), and H5 covers only the dead "R-62 lands first" order. **FIX-NOW (text):** state the signature, and state that under U1-first R-62's sum is the enumerator's reader. That is a walk_table.md line (R-62's owner) or a requests.md item.
- **READY-U1-10** (CONFIRMED): §9.1's lists drop readers that its own grep and roles find.
  - Files: formhash.c and window_text.c (callers of `kit_set_test`). memfn/tests/NOTES.md:88, run_g2_pres.sh:47/:175-177/:594/:948, and simd_bounds.tsv:3/:78.
  - Anchors: S817 (npos), and S818/S721, conditional on choices the doc leaves open.
  - "S4500 and S4502 stay if only the tables move" is decided against by H5's own split.
  - Two cites are wrong: rows_check.py:418, and simd_floor_check.py:156, which should be :202 only. vany.c:41 should be :45.
  - **FIX-NOW (text).**
- **AGG-1** (CONFIRMED by reading; the 0-byte alternative SUSPECTED): the V half of H2's "own walker" noted deviation is not SMALL by architecture.md's Judgement test. It is two sites, and after U1 each walker is a NEW reader of levels.c's table. V's stated reasons fail by reading:
  - MF_TRACE records never reach an artifact (gate.c:27-29);
  - V's span rows are already `kit_walk` rows with their own contracts (`ct_s_vwin`/`ct_s_vscan`, window_span.c:89-99, walked at :191), so a level row carrying that contract cannot decline where the span row was chosen;
  - `kit_row_denied` takes a NULL opt (compose.c:79).

  The "neon_v.md §4.8 'one walk'" citation does not exist (grep); the rule is architecture.md's. vany's half is defensible: it has no site and no art. **FIX-NOW (text; the kit manager's choice):** move V under `kit_walk` in U1 (then a fresh render diff plus sweep), or keep the deviation with row (4) written honestly (two sites, new readers, implement-then-replace) and the trace/decline sentence corrected. Drop the false citation either way.
- **AGG-2** (CONFIRMED by reading): PROPOSED row (4)'s vany trigger, "its routing (row 51's event)", is the event the doc's own row 51 says happens at U3. U3 keeps vany's walker, so the trigger fires and nothing is carried. **FIX-NOW (text):** a trigger of its own, e.g. "a pcrec site reaches `mf_kernel_find_any`'s own entry, or vany gains a deny".
- **AGG-8** (SUSPECTED, standing question (a)): `kit_set_ranges` is the next member of the `kit_pos_*` set-fact family (kit_pos.c), homed in generic.c under a second prefix. **FIX-NOW (text, XS):** `kit_pos_ranges` in kit_pos.c, with `kit_set_test` its text writer; byte-neutral. Its note on mfind's K = 1 eq mask is NOTED (an instrument under D197; trigger: its promotion or next text change).

### U2
- **AGG-3** (CONFIRMED by reading; its failure scenario SUSPECTED): "this function serves B-walk and B-walk-table" is spelled three times:
  - (1) the rows' own key (E_FIND, `REN_PICK(FF_WALK)`);
  - (2) the new `fn` column;
  - (3) the WV rows' `over = { "B-walk", "B-walk-table" }`.

  (2) is a function of (1) on every row. In main's PREFERRED order (R-62 first), U2 appends `fn` LAST to positional initializers. A missed B-walk-table row then defaults to 0 and renders unwrapped with no refusal, while (3) still names it. No §6 check ties the three together. **FIX-NOW (text; the kit manager's choice):** either `fn_walk_holds` reads the plan's pick and frame (no column), and the WV OVER names the SLOT row `walk-fn`; or keep the column with an explicit non-zero `REN_FN_NONE` and a check that ties `fn` to the key.
- **AGG-4 (a)** (CONFIRMED; window_ren.c:27-29, :48-54): `ren_fn[]` in window_ren.c, walked by `kit_walk` (the ruled R5 (a) shape, correctly), makes the file's "ONE accessor, ren_find" header and its stated-exceptions list false. §9.2's Files names neither comment. **FIX-NOW (text):** name `ren_fn[]` as a stated `kit_walk` exception (or home it beside wfS), and add both comments to U2's list.
- **AGG-6** (CONFIRMED by reading): row 61's join for B-memchr, B-pair and B-hors ("one `fn` value each") fits only WALK.
  - memchr and pair `break` out of the frame loop.
  - pair carries loop state across restarts.
  - B-hors has no find, only a loop head.
  - B-pair's trigger ("a PAIR SIMD row on E-find") is already met through B-fn, and a slot over B-pair is register row 38's question.

  **DOC (text):** per member, what the contract must gain; restate B-pair's trigger as "a PAIR form on E-find outside B-fn", with row 38 deciding; or say plainly that the slot is WALK-shaped and the first non-WALK member is a contract change with its own design.

### U3
- **AGG-4 (b)** (CONFIRMED; ofsskip.c:636-648): §3.4.4 says WV's ladder is "FUNC's rule (`fn_rungs`)", but `fn_rungs` and `fn_row_named` are `static` over `fn_rows[]`/`fn_table`. §9.3's ofsskip.c entry is "(the fit test)" only, so U3 as written writes a SECOND rungs walk over `wv_table`. **FIX-NOW (text):** generalise `fn_rungs`/`fn_row_named` over (kit_table, name accessor) at U3, its second caller, and name that in §9.3's What/Files. Or give `ren_fn[]` a slot column and hold the level rows in it.
- **AGG-7** (PARTLY on verification): register row 56 (architecture.md:676) DOES name the membership choosers over `kit_set_test` (NAMED, not unified), so "describes a different row" is overstated. What holds:
  - rev 3's "ridden for its range half" names a half the row does not have;
  - it never dispositions the row's own bound and index halves (`wf_lower` onto `kit_back_bound`; generic.c `at` onto `wf_at`), whose event fires at U1, since generic.c is edited;
  - U3's offset column (`C + d`, `- d`, `- k`/`+ k`) would be a third signed-offset index writer unless it goes through `wf_at`.

  **FIX-NOW (text):** disposition row 56 in its own words (ride the XS index half at U1, or "fires, not taken" with a trigger), and state that U3's offset column writes through `wf_at`.
- **READY-U3-2** (CONFIRMED in part, SUSPECTED in part): S5669 (a level helper's `always_inline` dropped) goes red on `o0_inline_issues`' EXISTING leg (1): the helper is defined at -O0. So it is not a plant of R7's generalised leg (2).
  - "At least one of the row's union of `insn` classes" can be vacuous. A scalar -O0 `rx__search` already holds 35 `ldr`, so a map with LOADU -> `ldr`, AND -> `and` or CTZ -> `rbit|clz` passes with no level code in the caller.
  - How a SELECTOR maps to "its row" is unstated where V's and WV's selectors share a caller.

  **FIX-NOW (text, U3):** map only vector-only mnemonics per class; give the generalisation its own row (a per-writer V_O0_CONTROL that strips every mapped mnemonic, or a plant reading V's map for a WV row); restate S5669's net as leg (1); state the selector-to-row key.
- **READY-U3-1** (CONFIRMED; variant `wv51.c`, 33,531 mismatches of 8,378,880): S5651's "answers alone are EQUIVALENT" is false.
  - When s[N] is a non-member, i passes N, `N - i` wraps, and the loop runs on past the subject: a fault, or a hit > N - d.
  - The net (layout U, ASan) stands.
  - **DOC.**
- **READY-U3-3** (CONFIRMED, two compiles): S5668's witness `([a-z]{2})[0-9]` reaches a d = 2 walk at search_from = n only under a1_census's flags (`--features all,bool-ops --no-captures`). At the default the artifact has a DFA prefilter with `subject_length - search_from < 3` rejecting first. **DOC:** name the flags in the witness cell.
- **READY-U3-4** (CONFIRMED by reading): §4.2's per-target table omits the fit-test decline. At x86-64-v3, w32 declined leaves `__w16` / `@w16` or nothing, and `no-walk-vector-w32` gives `@w16` only where w16 covers. The four-value set is unaffected. **DOC.**

### Records
- **FREEZE NOTE above**, for main: record the r395 items in requests.md and amend architecture.md:681. For the subject, **DOC:** cite main's message (2026-12-27 ~00:25) until the record lands, rather than "requests.md (r395 items)".

## r395 status by id (union of lenses)
| id | status | owner lens / residue |
|---|---|---|
| R1 | FIXED | ready-u3: both clauses named; S5668 with floor and SIGBUS at U/L/P reproduced. Witness flags: READY-U3-3 |
| R2 | PARTLY (both halves) | ready-u1: the table, NULL rule and walkers exist; READY-U1-4/-5/-6/-8 open. aggregation: AGG-1, AGG-2, AGG-4b |
| R3 | FIXED | ready-u1: the render diff reaches every member; its own plant is weak (READY-U1-3) |
| R4 | FIXED | ready-u3: the ladder hand-executed equals §4.2; the fit-test cell is missing (READY-U3-4) |
| R5 | PARTLY | aggregation: the slot as ruled; AGG-3, AGG-4a |
| R6 | FIXED on evidence (0 bytes) / PARTLY in text | ready-u1 + aggregation: render diff empty, 0 movers at 4 arms; READY-U1-1, -2 = AGG-5, -7 |
| R7 | PARTLY | ready-u3: READY-U3-2 |
| R8 | FIXED | aggregation: `bb` is the one q16 bit; there is no second membership spelling |
| R9 | MOOT (R8 took `bb`), op list FIXED | ready-u3 |
| R10 | PARTLY | aggregation FIXED (one range source); ready-u1 PARTLY: READY-U1-9; AGG-8's home |
| R11 | PARTLY | aggregation: counted, but the join is WALK-only: AGG-6 |
| R12 | PARTLY | aggregation: rows 38, 44 and 46 FIXED; 19 and 51 PARTLY (AGG-1, AGG-2); 56 OPEN (AGG-7, PARTLY verified); 61 PARTLY (FREEZE NOTE, AGG-6); PROPOSED 1-3 hold; 4: AGG-1, AGG-2 |
| R17 | FIXED | ready-u3 |
| R20 (U3 rows) | FIXED | ready-u3; the new S5651 sentence is READY-U3-1 |
| R22 | PARTLY | ready-u1: READY-U1-1, -10 |

## Which lens caught what
- ready-u1: READY-U1-1..10. The prototype-driven items (-1, -2, -3, -7) came only from running r396's prepared trees.
- aggregation: AGG-1..8; AGG-5 is shared with READY-U1-2.
- ready-u3: READY-U3-1..4.
- Two lenses, one root: READY-U1-2 = AGG-5; READY-U1-9 = aggregation's R10 residue.

## PROBED-AND-HELD (summary; details in review/)
- **H6 at 0 bytes** (coordinator plus ready-u1):
  - the render diff (96 files) is empty;
  - the sweep shows 0 movers at 4 arms x 3 streams;
  - ready-u1's 12 probe pairs are byte-identical.
  - Each writer's reach was named per member: vrun 281+281 helpers, mfind 145+145, vany 40+40, V w1-w4 at x86-64-v3 and armv8-a.
  - Not reached anywhere: `kit_note_form`'s comma-join; no witness has two tokens. It is identical code, moved.
- **U1's cites** hold at the build tree to ±1 line; the exceptions are named under READY-U1-10. The member x column cells are all true today, and levels_c.def holds every op vrun and vany spell.
- **The ladder** (ready-u3), at x86-64, x86-64-v3 (covered and uncovered), armv8-a and every level deny:
  - it equals §4.2's table, `fn_note_form`'s grammar and simd_bounds.tsv's sum rule;
  - memfn_arm's x86-64-v3 DIFFER row reaches w16 as a rung at `\d{8}`.
  - The whole fall from w32 to `__w16`/`__body` was run in `ladder.c`: 12,084,480 cells x 3 ladders x 3 layouts, 0 mismatches, 0 faults. 2.9M cells per run sit in the 16..31 whole-fall band.
- **§4.3's plants against wv_cand:** every table cell is reproduced. S5668's floor is exact. S5650's L fault is at q = 0, with the HANG mechanism. S5654/S5655/S5659's floors are sufficient.
- **One home each** (aggregation):
  - no existing (form, level) relation, so formlevels.def is a new home, not a copy;
  - no existing home for `wf_plan.fn`;
  - no fourth block or token writer after H6;
  - one membership spelling per algorithm after H5;
  - one maximal-range walk (generic.c:116).

## Recommendations to the launcher
- **Rev 3.1 (text only)** with the FIX-NOW items above. A kit-manager choice is needed on AGG-1 (V under `kit_walk` or an honest deviation) and AGG-3 (drop the `fn` column or tie it).
  - No further critic round is needed if AGG-1 keeps the deviation. Check the rev 3.1 diff against this list.
  - If V moves under `kit_walk`, re-run the r6-style render diff plus sweep on that change before the go.
- **For main:** the FREEZE NOTE records (requests.md r395 items; architecture.md:681). The R-62 hand-off in READY-U1-9 (walk_table.md:23-25 against U1-first) is a line for R-62's owner.
- **Keep the D27 spec-first author recommendation for U3** (r395's text stands).

## Lessons for the guide (proposed)
- **A design's "not run here: tool X refused" prototype is the coordinator's to run at setup** (git archive plus a seeded build). Here it took about 3 minutes and an 11-minute sweep. It decided R6 outright and produced 4 findings that no reading lens could get: stranded anchors, an equivalent plant, and a reach plant that missed half its members.
- **A reach plant for a render diff gets a reach census of its own**: which member's WHICH writer each planted byte sits in, read from the diff (a body line against a level line). A plant that moves a target where no level renders (generic) is in the body (READY-U1-3).
- **When a revision cites a record "by date" that the freeze does not hold**, the coordinator greps the frozen ledger for it at setup and makes it a FREEZE NOTE before briefing (here requests.md had no "r395 items").
