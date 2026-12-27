# r395: memfn-walkvector-recheck (DESIGN mode, re-check, the last check before a build go) — RULED (kit manager, 2026-12-27): every proposed disposition ACCEPTED as drafted

## Subject
- `docs/design/memfn/walk_vector.md` **rev 2**, doc commit cac03afbe (`git log -1 --format=%H lane/memfn-r64 -- docs/design/memfn/walk_vector.md`), on `lane/memfn-r64` @ cb806fa9b (both by `git rev-parse` at 23:49, 2026-12-26). The diff reviewed is rev 0 (03c0d5a0f, r390's subject) to rev 2; rev 1 (3213a13d5) was never reviewed.
- BUILD TREE: `lane/memfn-r64` @ cb806fa9b, which contains origin/main 40db0b691. Its `src cli lib memfn/src memfn/tests tests scripts Makefile` are identical to origin/main, so the review tree (built once, `nice make -s -j2 CC=gcc-16`, about 1 minute) is both the subject's tree and the build's.
- Client in force: R-62's `walk_table.md` on origin/lane/loopmend @ a7144654c (not merged, not built). Critics were briefed on that version.
- Rulings frozen at cb806fa9b. Its decisions.md and plan.md blobs are identical to origin/main 40db0b691 (52fda747f, 89d574d97); requests.md blob 8ada068dc.
- **FREEZE DRIFT at hand-back (00:17, after `git fetch origin`):** origin/main and origin/lane/loopmend did not move. `lane/memfn-r64` moved one commit, to 00a877733, "[responses] kit: ack vector-loop-r62-inside; journal: r395 launched". It touches only the kit's denied ledger files: the diff with them excluded is empty. No drift for the subject, the code or the rulings.
- **FREEZE NOTE:** `vector-loop-wrapper-abi` (the wrapper takes no abi step) is recorded only in a message and in the lane's denied rulings file. Critics got it as the launcher's verbatim quote. RULING-1 below makes the missing record a finding.

## Evidence re-run at setup (coordinator; `.coord/rerun.log`)
Every result reproduced at the build tree:
- **premise.sh:** 48 of 48 artifacts stamp `none`, line for line equal to `premise_7fa61bcd2.out` (counts aside). The control holds.
- **vfind2.c (§4.3's table):** all 15 cells reproduced.
  - Base: 0 mismatches at q16 (gcc-16 native), w16 ranges and w16 truffle (Rosetta), 12,720,000 cells each.
  - PLANT 1 and 2: SIGBUS (rc 138) at every level.
  - PLANT 3: 4,921,339 at each level.
  - PLANT 4: 3,464,855, 5,136,467 and 4,257,309.
- **a1_census.py (§3.5):** summary `143 91 134 4 143`, output byte-identical to the committed tsv. Its artifacts were handed to the critics as RD/R/a1.
- **bytes_per_call.py + bytes_summary.py:** byte-identical to the committed files (about 45 s).

## Verdict
| unit | verdict | deciding |
|---|---|---|
| U1 the (form, level) relation | **NOT READY** | R2 (the relation has no table, owner or walker, and its columns cannot hold vany or V as stated) and R3 (no arm of U1's check reaches vany's or mfind's text) |
| U2 the wrapper | **ready with listed text fixes** | R5, R13, R14, R15, plus three main answers (R23, R24, R25). Answer identity HOLDS: 15 real shapes plus R-62's text as OVER, and a synthetic d < 0 run of 7.3M cells, 0 mismatches |
| U3 the vector rows | **ready with listed text fixes, once U1's answers exist** | R1 (answer-level if folded), R4, R7. The level body HOLDS in 30 real artifacts (5.08M calls, both guard pages, poison) and at every boundary in candidate terms (24.5M cells) |
| §6 check plan | **ready with listed text fixes** | R17-R20 |

**Overall: NOT READY for the build go as ordered.** Main's order puts U1 first, and U1's text does not yet say what it builds. Every blocker is a text fix that needs no measurement and no owner ruling. Three items need a main answer or record (R23-R25).

Recommended next step: rev 3 (text), then a SIZED re-check of §3.2, §9.1 and the changed rows only, with one readiness critic for U1 and one aggregation critic. Main may judge that U2 can start before U1: its readiness does not depend on R2 except through R5's slot question.

## Lenses as run
| lens | model | question | why chosen |
|---|---|---|---|
| ruling | opus | every ruling relied on: agreement and consequences; owner/main quotes word for word; the next revision's ruling table | the launcher's staffing; the subject restates many rulings and two message rulings |
| aggregation | opus | applied to the design: second mechanism, private copy or narrowed table beside a home (H1-H5); census of declared tables first; the two standing questions; the register dispositions | the launcher's staffing (r390's F8-F11 homes) |
| ready-u1 | opus | U1: cites, 0 movers per member, separability, completeness by grep and by role, check reach | readiness, one critic per build unit |
| ready-u2 | opus | U2: answer identity in every emitted shape (real artifacts), cites, completeness, §7.1's shape against G3 | the same |
| ready-u3 | opus | U3: hand-execution plus a splice of §3.4.4 into real artifacts; ALL of §6's sabotage rows (the round's one plant owner) | the same; check rows go to one readiness critic |

- **Complexity lens: not staffed.** No unit adds a loop over a user-controlled size that r390 did not review:
  - U1 restructures tables (walks over constant row sets).
  - U2's function holds today's loop text unchanged.
  - U3's kernel is vany's shape (linear in subject bytes, each fall O(1)), which r390 reviewed.
  - The per-call re-entry is today's restart; the overlapped final block re-reads at most VW bytes per call.
- **Verifier: none launched.** The coordinator verified inline (`.coord/process.md` lists the calls). Every deciding finding is either a quote or a code-reading claim at cited lines, or carries a critic repro with its control. Inline reads:
  - vany.c:16-18, kit.h:1037-1038, ofsskip.c:525-535 (R2);
  - run_g2_any.py:282 (R3);
  - g2_win_gen.c:1898-1904 and run_g2_win.sh:105 (R13);
  - registry.md, plus a `--memfn=no-span-vector` `\d{30}` compile that still holds the B-walk loop (R14);
  - window.h:448 (R19);
  - span_vector_identity.py:60-62 (R18);
  - run_axes.sh:1376-1383 (R4);
  - simd_floor_check.py:258-262 and :520-552 (R7);
  - decisions.md:9106 (R26);
  - loopmend_rule.md:21 (R28);
  - generic.c:113 (R10);
  - window_ren.c:55-63 (R5);
  - a1/h33/p.off.c:72-74 (R1's entry at search_from = N).

  All HOLD.

## Findings (consolidated), with PROPOSED dispositions

### Answer level
- **R1 = READY-U3-5** (CONFIRMED: by hand-execution, and SIGBUS on 8 of 8 d > 0 real artifacts): §4.3's "one guard" is one line with TWO load-bearing clauses.
  - `C + d >= N` matters at d > 0, because the statement calls B with C = search_from = N: `if (search_from > subject_length)` admits N.
  - `N - (C + d) < VW` matters at N - q = VW - 1.
  - §6 plants only the second. A builder who folds the line to the second clause on §4.3's word reads past the subject at d > 0, and every d = 0 cell passes.
  - **FIX-NOW (text plus a row):** §4.3 names both clauses. Add a plant row with layout U, a reach floor on (d > 0, lo in (n - d, n]), and a d > 0 witness.

### U1: what the relation is (blocks U1)
- **R2 = AGG-1 + READY-U1-1 + READY-U1-2** (CONFIRMED by reading; found by two lenses): H2's "relation" is the `mf_formdecl` row TYPE.
  - It names no ONE table, no owner file (neon_v.md §4.8 puts it "beside levels.def") and no ONE walk.
  - `prefix_holds` is a predicate over `fn_in`. It reads brackets, `site->span_hi`, REACH over (site, pred) and `body_row`. `opt` is both the row's name and its deny, and the deny and gate are `kit_walk`'s over `fn_row.ct`.
  - vany has no site, no predicate and no options.def row, by its own rule (vany.c:16-18). V has a NULL x86 deny, no OVER and a K >= 16 precondition. So neither can be a row without new public denies (a caller-visible change in a "0 bytes" unit) or a stated NULL rule and a named walker.
  - §4.8's fact columns (vrun's `npos`, mfind's `vw/shift/mtype/ctz/ones`) are left out, so "mfind signature only" keeps a second level table.
  - vany's kernel needs more columns than H1 names: names, head attributes, and mask type / ctz / lane shift. Otherwise U3 widens it again and must re-prove vany's bytes.
  - **FIX-NOW (text):** a member x column table (vrun, mfind, vany, V, WV x name, opt, reach, over, rungs, insn, guarded_max, contract, walker) with the NULL semantics. Name the ONE table, its owner file and its ONE walk, or state that V and vany keep their walkers and only their DATA moves, as a noted deviation with a register row. Either take §4.8's fact columns or defer them with a trigger. Name every kernel column and the unit that builds it.
- **R3 = READY-U1-3** (CONFIRMED by reading): no arm of U1's stated check reaches vany's or mfind's text for byte identity.
  - vany is unrouted, so emit_sweep never reaches it.
  - run_g2_any.py checks answers and plants, never text against the parent. On a non-x86 host, the kit's Mac included, it renders `generic` only (:282).
  - mfind holds only under the harness's test lever, which no emit_sweep arm sets.
  - U1's offset column has no d != 0 client until U3.
  - **FIX-NOW:** add a parent-against-U1 byte diff of `g2_any_gen` / `g2_mfind_gen` / `g2_simd_gen` output at x86-64-v3, x86-64 and generic (rendering needs no x86 host). Name run_g2_mfind.py and run_g2_simd.py. Build the offset column in U3 with its client, or state that it is dead until U3.
- **R22 = READY-U1-4 + READY-U1-5 + READY-U1-7** (CONFIRMED by grep; -7 SUSPECTED): §9.1's file list matches its own grep, but readers found by role are missing:
  - G2-pres parses the ONE `vrun_levels` line (run_g2_pres.sh:622-633) and fails setup if it goes;
  - simd_guarded_check.py reads vrun.c ALONE for `guarded_max`, so a vany or V `mf_formdecl` is pinned by nothing (K35);
  - several "only reader" sentences and memfn.h's `mf_kernel_find_any` contract;
  - targets_check.c.

  Sabotage anchors U1 moves: S4506 for certain; S3525, S4501 and S4503 under H5; S815, S816 and S819 if vrun's spellings move; S2996 if vany gains a names column. The x86-64-v3 x width-4095 cell is unstated (-7). **FIX-NOW (text).**

### U2, U3: the design's shape
- **R4 = AGG-2 + READY-U3-4 + READY-U3-6** (CONFIRMED by reading): which levels render, and how they fall, is undetermined.
  - The family has three ladder rules today: V one level; vany every level; FUNC chosen plus NAMED rungs, with the token `@w32+w16`.
  - §3.4.4/§4.1 say each falls to the next lower admitted level. §4.3 has w32 render its own 16-lane tail. §6 says WV-w16 renders only at x86-64.
  - So the x86-64-v3 artifact, its `MEMFN_FORMS` value set (which is U3's abi event), `guarded_max`, the w32 text that S5650/S5651 plant, and whether S5657's w16 half reaches anything all depend on an unstated `rungs` column.
  - memfn_arm.py's only SIMD target is x86-64-v3 on every host (run_axes.sh:1376-1383), so "(cloud)" on its rows is wrong.
  - **FIX-NOW (text):** state each WV row's `rungs`, the resulting artifact and token per target, the full value set, and ONE w32 text. If w16 renders only at x86-64, give the w16 deny a pins cell as S5662 does.
- **R5 = AGG-3 + READY-U2-4 (the "row below holds" part)** (CONFIRMED by reading): B-walk-fn puts the search METHOD and its PACKAGING in one first-match table.
  - Its predicate re-asks the rows below it. That is a private walk of `ren_search[]` from inside a `ren_search[]` row, counted by decider_census's exact HITS = 79.
  - It reads its deny by hand inside the predicate. `ren_find` has no `opt` column, and R-62's row is the second such row.
  - No plan field records the OVER row that `__body` renders.
  - The house shape (`fn_rows` BODY/PREFIX via `kit_walk`'s slot) chooses the BODY first; H3 cites it and then inverts it.
  - **FIX-NOW (design text):** (a) the wrapper as a slot or column over the CHOSEN search row, with its deny as that slot's `opt` and the plan holding both rows; or (b) keep the row, but name the plan field, the one walk that writes it, and an `opt` column on `ren_key` shared with R-62. AGG recommends (a), the general form R11 also needs. State the row's `path ""`, and the `define` column as "if absent (R-62 adds it)" and positioned LAST (S2982's positional anchor).
- **R6 = AGG-4** (CONFIRMED by grep): `wf_b_walk_fn_define` would be the FOURTH per-site "function with level bodies" writer, beside FUNC's `ofs_fn_render`, vany and V.
  - Each keeps its own level-block bracket (3 opens), include report (3), token (2) and fit test. `ofs_fn_fits` renders with FUNC's head, so it cannot bound a WV helper "by construction" (§4.6).
  - Register row 44's "left" half (block-open / include report) fires at U1/U3.
  - **FIX-NOW:** one level-block writer, one token writer and one fit test over head/call callbacks, used by FUNC/V/vany in U1 at 0 bytes and by WV in U3. Or keep them per form, with row 44's half and its trigger stated.
- **R7 = READY-U3-7** (CONFIRMED by reading the check and an x86 -O0 object): C9's -O0 rule holds every always_inline SIMD selector's caller to `pshufb` on amd64 (`LEVEL_INSN`, simd_floor_check.py:260; `o0_inline_issues`). WV-w16's ranges body and the eq-OR bodies hold none (vfind2's ranges loop at -O0: 0 `pshufb`), so C9 goes red on amd64 at U3. simd_floor_check.py is not in §9.3. **FIX-NOW:** read the level instruction per (form, writer) from the relation's `insn` column (the general form; H2 already gives WV rows `insn`). Add the file and a plant row.
- **R8 = AGG-5** (CONFIRMED by reading): H5 shares V's TABLES, but the per-lane MEMBERSHIP test over them would be written a second time in vany.c's mask-writer column. At q16 the same bit is spelled two ways: V's `vqtbl1q(bb, x & 7)` and WV's `vshlq_u8`. **FIX-NOW (or argue):** split V's block writers into a membership writer and a reduction (all lanes for V and SKIP; first lane for FIND). Take V's `bb` for the bit, or state why the shift is a second spelling, with its measurement.
- **R9 = READY-U3-3 + AGG-9(b)** (CONFIRMED: gcc-16 rc=1, clang rc=0): §4.2's q16 op list omits `vreinterpretq_s8_u8`, which `vshlq_u8` needs, so gcc-16 refuses the body without it. Also, `_mm_movemask_epi8` and `_mm256_movemask_epi8` already exist. **DOC** (moot if R8 takes `bb`).
- **R10 = AGG-6** (CONFIRMED by reading): H5's range home `kit_set_test` (generic.c:113) PRINTS C text and returns no ranges. R-62's added output is a compare SUM, not a range count. WV-w16's writer needs each (lo, hi), and its covers() needs the count. So U1 or U3 must extract a range enumerator from generic.c, and that fires register row 56, which §3.7 says is "kept". **FIX-NOW (text plus an XS split in U1).**
- **R11 = AGG-7** (CONFIRMED by reading): D240's rule and row 61 cover every planned search step. E-find's other in-statement steps (B-memchr, B-pair, B-hors) are uncounted, and the wrapper is built WALK-only, so the next correction repeats R5's shape. **DOC:** count them under row 61 with triggers. Building the wrapper as a slot (R5 (a)) makes them rows.
- **R12 = AGG-8 + AGG-9(a)(c)(d)(e)** (CONFIRMED by reading): §3.7's register.
  - Missing rows: 38 (fires at U2: a row added to E-find's renderer tables) and 51 (vany's first product caller at U3: CORRECTED).
  - Mis-disposed: 44 (R6; vrun's spellings) and 56 (R10).
  - Row 61's E-find members are not counted (R11). PROPOSED rows (1) and (2) carry no trigger. Rows 19 and 46 are contingent on R2.
  - §8's SKIP trigger names no measurement. H1's line cites are off by a few lines. The `define` column is R-62's too.
  - **FIX-NOW (doc).**

### U2 completeness
- **R13 = READY-U2-1 + READY-U2-4 (files)** (CONFIRMED by reading): U2 has no kit-side file list.
  - G2's `e-find walk` floor (`ef_walk` counts `while (` in the USE text `t`, g2_win_gen.c:1904; floor `walk:103`, run_g2_win.sh:105) falls to 0 under (A). It goes RED as written.
  - Also missing: trace_format.md's `ren=` id list, decider_census.py/.tsv, window_site.md/plan_frame.md's B-row tables, and the "inline pieces" comments.
  - **FIX-NOW:** a Files line for §9.2, and re-aim `ef_walk` to count `__body` in `ft` (or the call in `t`), keeping the floor.
- **R14 = READY-U2-2** (CONFIRMED: artifact plus reading): two D80 sentences become false at U2. `span-vector`'s "Denied ... every artifact's bytes are those of the build before the vector span" (registry.md; tuning.md §2.43¶3d; the options.def comment) no longer holds, because V's walk-side population is B-walk and only `walk-vector` unwraps it. The walk-vector row also needs span-vector's cap-edge sentence and a place in ¶8a's lead. **FIX-NOW (spec hunks in §9.2/§9.4).**
- **R15 = READY-U2-3** (CONFIRMED by reading): §9.4 names `scripts/regen_pins.py` for text-length pins, but it re-pins population pins only. The wrapper's OFF bytes (+414 a site) enter every length decision (caps, size term, VM knee, `--warn-emit-bytes`) and move K264's quoted figures. **FIX-NOW (doc):** name the real pin owners, and add a sentence to §3.5.
- **R16 = READY-U2-6** (SUSPECTED): §7.1's "halved by hash into a choosing and a judged half" has nothing to choose at U2, which has no arms. The census should objdump the TIMED programs' objects, since gcc may inline `rx_search` into a one-file driver. **DOC.**

### Checks and sabotage (owner: ready-u3)
- **R17 = READY-U3-1** (CONFIRMED by hand-execution, and cand.c with and without the BEFORE guard): S5650's planted entry reads s[q - 1], BELOW the entry, never past N.
  - It faults only at q = 0, against the BEFORE guard (G2 layout L).
  - Elsewhere it gives a wrong answer, and in a real artifact a HANG (the candidate steps back, TEST fails, `C++` returns to it).
  - §6 names "the guard page after the subject".
  - **FIX-NOW:** net = layout L plus the PLAN check with poison (layout S); a reach floor on N - q = VW - 1 AND q = F; a per-call time bound, or the suite timeout, named for the hang.
- **R18 = READY-U3-8** (CONFIRMED by reading): S5667's only net, the wrap identity check, is a DELIVERY step (span_vector_identity.py:60-62) with no make-tier runner, and answers and DIFFER rows are equivalent on the plant. The row's "withdrawn if R-62 has not landed" does not return it when R-62 lands AFTER the wrapper (§3.4.5). **FIX-NOW:** run the same-binary declared-shape arm at make tier, and make the row "live wherever B-walk-table is an OVER row".
- **R19 = READY-U3-9 + READY-U1-6** (CONFIRMED by reading; found by two lenses): `wf_ren_check(void)` (window.h:448) reads the static tables, so no fixture can feed it a violating table. No kit test links kit internals. R-62's design names no fixture to share. **FIX-NOW:** a `(rows, n)` parameter (0 bytes) or a purity_reach-style peeled build, plus the fixture's home, runner and floor.
- **R20 = READY-U3-10** (CONFIRMED, by-row table; 30 real artifacts):
  - Every row CAN fail on a plant built from its text, and no q16 row's only net is on the cloud. But:
  - S5658's named net is the wrong leg. The leg that fails is C18 (c) "replaced no floor call" plus simd_guarded PLAIN, not the exclusivity lint.
  - Reach floors are needed for S5654 (partial bitmap byte; 4 census sets are equivalent), S5655, S5659 (equivalent on 4 of 8 d > 0 sites) and S5666 (equivalent on long windows).
  - The q16 G2 leg's suite is unnamed, and its Mac base is not stated green.
  - §6's "exactly one table load per find" goes red on an improvement (`\p{ASCII}` has none; the right claim is "at most one").
  - Also (A)'s literal text costs 6 entry instructions at `\d{8}`, not rev 1's (B)-splice 5 (§4.4).
  - **FIX-NOW (text).**
- **R21 = READY-U2-5 + READY-U3-2** (CONFIRMED, one command; found by two lenses): §9.4's U3 abi grep prints 12 lines, not 11. Its own per-file list sums to 12. **DOC.**

### Rulings (owner: ruling)
- **R23 = RULING-1** (CONFIRMED against the record): the wrapper's NO-abi ruling has no record the build reads.
  - Two written sentences say the opposite and stand unamended: requests.md:1312, main 19:22 ORDER, "so an abi event with its pins"; and architecture.md:681, register row 61's gate column, "an abi event, timed". The guide's own :351 says otherwise.
  - The subject cites the denied lane file as the ruling's record.
  - §5.3's restatement of D207 drops its "scaffolding" item (held on V's precedent: no comment block under `-fcomments`).
  - The ruling itself agrees with D207 and K262.
  - **FOR MAIN:** record `vector-loop-wrapper-abi` in requests.md and amend row 61's gate column. **DOC (subject):** cite the record; name the scaffolding test as met.
- **R24 = RULING-2** (CONFIRMED against the record): §9.2/§9.3 time BEFORE the code critic. R-64's standing ORDER (requests.md:1289, unamended) is "build, code critic (r391), then a rule frozen before any timing". A critic finding that moves bytes would void the timing and cost a second x86 window. **FOR MAIN:** keep R-64's order (the subject follows it) or amend it.
- **R25 = RULING-3** (CONFIRMED against the record): two main statements give opposite orders for the wrapper and R-62:
  - R-64 WITH R-62 (:1290): "the scalar row goes first ... this one is cut over it";
  - 19:22 ORDER (:1312): wrapper first, then the scalar row.

  Neither is cited, and the subject keeps both branches. Under the second, `vector-loop-r62-inside` gates R-62's landing (D238's RULING is the owner's). **FOR MAIN:** one answer, after tonight's verdict.
- **R26 = RULING-4** (CONFIRMED, decisions.md:9106): "D147 add. 8.2" is already taken (NEON V's gcc-16/Apple-clang ruling). The restatement of add. 8 drops its "or an aarch64 Linux box exists" exit. §7.1's "the Mac can only say no" for clang inverts 8.2's precedent for SIMD rows. **DOC.**
- **R27 = RULING-5** (CONFIRMED against the record): §7.2 calls a Zen-4 timing the x86 levels' "verdicts". D155 Q-R9-2 ("a SIMD level is judged on EVERY bench box that runs it") and D144 add. 4 (official = pcrec-bench) make U3's rule a keep/delete rule for CANDIDATE rows. ubuntubudu (Zen 1, AVX2 split) runs w16 and w32. §9.4 lacks tuning.md's CANDIDATE sentence (vrun's precedent). **FIX-NOW (text).**
- **R28 = RULING-6** (CONFIRMED against the record): three disagreements in the proposed marks.
  - (a) Short calls are judged as ratios. D144 add. 1 and D147 add. 13 require absolute deltas.
  - (b) §7.1's null LOOSENS both marks. loopmend's rule, which §7.1 copies: "The marks below are not loosened by it", with a 5 % void.
  - (c) "A pattern the wrapper slows goes back to him" (D240, 19:22) is narrowed to "a losing cell by the frozen rule".
  - **FIX-NOW (rule shape, before freezing):** absolute deltas for short calls; the null voids a run and never loosens a mark; every slower cell is LISTED to main for the owner, and the mark decides only LAND vs HOLD.
- **R29 = RULING-7** (CONFIRMED by text): "no SIMD-only line enters a function body" (§3.4.4) is broken by the subject's own bracketed selector call line. The clause that admits it is D155 add. 1 Q-R9-10 ("A selector function's whole body may be the `#if` chain, one call per arm"). **DOC.**
- **R30 = RULING-8** (CONFIRMED against the record): the wrapper moves the 2-3 compare patterns that D238 ruled "stay as they are". That is the effect plan row [WALK-APART] holds for "his word", and the subject names neither. D240 covers it as the later ruling, but the owner was not told D240 also decides [WALK-APART]. **FIX-NOW (text):** report the 2-3 compare movers as their own group in the wrapper's census and owner report. **FOR MAIN:** close or re-scope [WALK-APART] at U2's landing.
- **R31 = RULING-9** (CONFIRMED against the record): four new `MF_OPT_DENY` rows fire [KIT-DENY-CLASS]'s trigger, unrecorded. The wrapper deny's caller line describes the mechanism, against D174 and D147 add. 8.3 (b). **DOC.**
- **R32 = RULING-10** (CONFIRMED): four quote slips. "only patterns whose machine code moves need timing" is main's 19:22, not D240's. The "x86" of main's hand test is in neither record. The K262 paraphrase sits inside a verbatim frame. The corrected "52" has no home beside requests.md's "139". Plan row [WALK-VECTOR] still says "rev 1". **DOC** (the plan row is main's).

## r390 status by id (union of lenses; the lens that owned the id first)
| id | status | rev 2 home / residue |
|---|---|---|
| F0 | FIXED at OFF (U2: RAISE precedes the call; 7.3M d = -2 cells, 0 mismatches); MOOT for (C) | NEW at d > 0: R1 |
| F1 | FIXED | §3.1, §10 |
| F2 | MOOT under (A) | wording: R29 |
| F3 | FIXED | §3.3; cites hold (one-line slack) |
| F4 | MOOT under (A) | reach cites hold (bytes Table 1) |
| F5 | FIXED | §9.4 |
| F6 | FIXED | count 11 -> 12: R21 |
| F7 | MOOT under (A) | — |
| F8 | PARTLY | loop writer fixed; columns, membership writer and identity check open: R2, R3, R8 |
| F9 | PARTLY | R2, R4 |
| F10 | PARTLY | R2, R5, R6 |
| F11 | FIXED | H4 + PROPOSED row |
| F12 | FIXED for U2's accounting and the K264 record; general form PARTLY | PROPOSED row (1) has no trigger: R12 |
| F13 | MOOT under (A) | — |
| F14 | PARTLY | R13, R14, R15 |
| F15 | PARTLY | R12 |
| F16 | PARTLY | R10 |
| F17 | FIXED | §4.6 |
| F18 | PARTLY | R9 |
| F19 | FIXED | "at most one": R20 |
| F20 | FIXED | 6 instructions in (A)'s literal text: R20 |
| F21 | FIXED as DOC | w32 text ambiguous: R4 |
| F22 | FIXED, with residue | the line's first clause: R1 |
| F23 | FIXED | q16 leg's suite and Mac base: R20 |
| F24 | PARTLY | R4 |
| F25 | PARTLY | R19 |
| F26 | FIXED as PLAN | net exists (C18 HELPER) |
| F27 | FIXED | — |
| F28 | PARTLY | order against R-64: R24 |
| F29 | PARTLY | R26, R27 |

## Which lens caught what
- Answer level: ready-u3 (R1).
- U1 blockers:
  - aggregation and ready-u1 independently (R2);
  - ready-u1 (R3, R22);
  - both lenses again (R19 with ready-u3).
- Design shape:
  - aggregation (R5, R6, R8, R10, R11, R12);
  - aggregation and ready-u3 (R4, R9);
  - ready-u3 (R7).
- U2 completeness: ready-u2 (R13-R16); R21 with ready-u3.
- Checks: ready-u3 (R17-R20).
- Rulings: ruling (R23-R32).

## PROBED-AND-HELD (summary; details in review/)
- **U2 answer identity** (ready-u2): 15 real shapes x 4 variants, 60 gcc-16 builds, 0 warnings, 0 mismatches. The shapes were:
  - `\d{8}` with and without groups, and `--engine=dfa`;
  - the cover host;
  - D1w;
  - d = +1 and +2;
  - `-i`;
  - utf8;
  - armv8-a;
  - sets of 32, 14 and 128 members;
  - R-62's text as OVER, with its `st[256]`.

  Also a synthetic d = -2 run (7,300,570 cells, under gcc-16 and clang), and the a1 census's 143. No statement reader takes C's address. A C-table `__body` is renderable at define (unwitnessed: 0 C-table WALK sites). The function always has a DEFINE sink.
- **U3 level body** (ready-u3): §3.4.4 was spliced literally into 30 real artifacts (d = 0, 1, 2, 3, 9) and compared with the control: 0 of 5,084,664 calls differ, with both guard pages and the poison. The kit was self-plant validated (4,504 mismatches). In candidate terms: 0 of 24,487,680 cells at d -4..9, covering every boundary including C + d > N and N < d. `if (i == N)` is answer-redundant.
- **§4.4 cost cites** all held (11 / 8 / 13 / 5 / 4). **Tables 1-2 cites** held.
- **Owner and main quotes** (ruling): D240, D155 item 6's amendment, D201 add. 2 / add. 5, every 22:55 slug and 19:05/19:22 quote. All exact, apart from R32's slips.
- **D207's reading for the wrapper** held: abi_changelog 116, K262 with no abi entry, and V's precedent shape with no comment block under `-fcomments`.
- **K264's repro** at the build tree: 18967 / 18930 / 18932 / 18967.
- **Things that go THROUGH their home** (aggregation): the selector (`kit_selector`), the denies (options.def), the generalised identity check, the movers floors, the trace, the levels_c.def ops, formhash, R-62's predicate opening, the WALK support row, and the define column. No second loop writer, no second selector, no seam member, no StrBuf change.
- **U1's cites** held, and §9.1's own greps reproduce its list. vany's spellings can move to levels_c.def byte for byte. R-62's opening is byte-neutral.

## Recommendations to the launcher
- **Rev 3 (text only), then a SIZED re-check:** ready-u1 plus aggregation on §3.2, §9.1 and the rows R2-R6, R8 and R10 change; ready-u3 only if R4 changes §3.4.4/§4.3's text.
- **For main, before U2's build:**
  - R23 (record the abi ruling; amend row 61);
  - R24 (critic before timing);
  - R25 (wrapper vs R-62 order, after tonight's verdict);
  - R30 ([WALK-APART]);
  - R32's plan row.
- **D27 spec-first author, RECOMMENDED again at U3** (accepted in principle at r390): the helper contract at each level with guard pages on BOTH sides, poison below the entry, and the candidate conversion at d > 0 with search_from = N (R1's cell), which no committed evidence drives.

## Lessons for the guide (proposed)
- **A guard stated as "one guard" can be one LINE with several clauses, each load-bearing on its own population** (here d > 0 at search_from = N against N - q = VW - 1). The check-adequacy / readiness brief should ask for a plant PER CLAUSE, generalising r390 F22's "plant each alone" from redundant pairs to conjunctions (R1).
- **A unit that "builds the general form first" over existing members** gets a readiness question: the MEMBER x COLUMN table with the NULL rule and the ONE walker. A row type is not a relation. Two lenses found it independently (R2).
- **A design that moves text from a site's USE sink into its DEFINE sink** gets a grep of every kit/G2 counter that reads one sink's text by `strstr` (R13: a floor goes red by construction).
- **When a message ruling reverses a written ruling,** the ruling lens checks that the written one is amended in the record AND in any guide register row that restates it (R23).
