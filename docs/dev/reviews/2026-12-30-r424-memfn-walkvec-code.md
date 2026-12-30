# r424 memfn-walkvec-code: code review of R-64 unit U3 (the walk form's vector levels)

DRAFT by the round's coordinator, with PROPOSED dispositions; the manager rules them.

## Subject
- Mode: code. SUBJECT `405223737` (lane/memfn-r64u3, rev-parsed at the freeze). BASE `c18bf8e29`, the lane's parent (= origin/main at the freeze, with U2' landed).
- What it is: `docs/design/memfn/walk_vector.md` rev 4.1 unit U3 (§6 U3 rows, §3.4 incl. §3.4.4, §0.5, §9.3): the level rows walk-vector-w32 / -w16 / -q16 (mask writers, kernel columns, level denies, stamps, fit test), §0.5 (b)'s bracketed `#undef`/`#define` redefinition with C18's narrow exclusivity amendment and legs (b), (c), (d), the abi step 121 -> 122 with its readers and spec hunks, sabotage rows S5650-S5670 and S5892-S5898 and the re-aims S3004, S4500, S4501, S4503, S729, S693, the G2-WV answer unit, and the timing rule `docs/dev/lanes/u3time_rule.md` (DRAFT) with its job `tests/memfn/timing/u3time_job.sh`.
- Rulings in force at the freeze (decisions.md at `c18bf8e29`, last changed `d7c374bdd`): D207, D210, D212 and its addenda, D239, D240 with addenda 1 and 2. The kit manager's rulings to the lane, R-1 to R-6 (`docs/dev/lanes/r64u3_rulings.md`, uncommitted at the freeze in the lane's worktree; a read-only copy, sha256 `53225a50...`, was given to the critics).
- **FREEZE NOTE (no committed record):** main accepted the C18 amendment as option (P), "exactly the pair", by message. decisions.md at the freeze holds no entry for it. The design's own record is walk_vector.md §0.5 ("Main's ruling (2026-12-29, journal ~11:15) ... nothing wider").
- **FREEZE NOTE:** the rulings file the round tested against is not committed anywhere. R-6 (the settled timing choices) is dated after the hand-back.
- **FREEZE DRIFT:** see "Freeze drift" at the end of this review.

## The promises, and what the round found
1. **The DEFAULT output does not move by a byte: HELD.** The coordinator's dual identity sweep compared SUBJECT with BASE over 7,378 distinct corpus patterns, normalising only the lines that name the abi. Result: 0 movers at the default and 0 at `-e utf8`. 583 and 509 patterns are refused by both trees, the known error rows.
2. **Each deny arm restores its base bytes: HELD.** 0 movers on each of these arms: all three level denies at x86-64-v3, x86-64 and armv8-a, and at v3 with `-e utf8`; the q16 deny alone at armv8-a; the w16 deny alone at x86-64; U2's `--memfn=no-walk-vector` at v3 and at armv8-a. The ON arms move 416 (v3), 308 (x86-64) and 416 (armv8-a) patterns. Every critic used those movers as its population of sites.
3. **The vector bodies' answers equal the scalar loop at both layers: HELD on everything reached.** The sites tested were 2,280 artifact cells and 249 targeted cases, at q16 native and at w16/w32 under Rosetta, with guard pages before and after the subject, every search_from, and n = 0..98. There were 0 differences, 0 faults and 0 hangs. G2-WV re-run at `--sets 40` per target gave 0 mismatches. Two gaps remain. The `d < 0` text is reached by no pattern and by no check (ANSWERS-2). The G2-WV writer floors count predicted writers, not the writers actually rendered (ANSWERS-1).
4. **The C18 amendment admits exactly the one pair and nothing wider: HELD for SHAPE, not for PLACE.** Every mutation the design says is red is red (45 mutations x 2 targets, plus prefixes and synthetic handles). But the lint has no clause for the order the spec promises (C18-3). Leg (d)'s body reader can be escaped (C18-4). The adjacency test and leg (b)'s substitution test match against the whole artifact rather than the position (C18-5, C18-6).
5. **Every new path has a row that plants it: NOT HELD.** Ten arms of U3 are planted by no row and declared by none (CHECKS-2). The verifier showed that two of them, the w16 ranges lane test and the q16 narrowing, carry answers. The walk's own include report is planted by no row, and S3004's comment says otherwise (CHECKS-1). Every delivered row goes red through its own net (CHECKS PROBED-AND-HELD, 28 rows).
6. **The timing rule is fit to decide KEEP or DELETE before any data: NOT HELD.** The job cannot reach a VERDICT on any box, because the FUNC arm does not build (MEASURE-1). The x86 ON arm also retargets the whole matcher's ISA (MEASURE-2). The rule leaves open the precedence and scope of VOID (MEASURE-3) and the window conjunction (MEASURE-4). Completeness is read from the keys that are present (MEASURE-5). Bench rows are judged, against §7.2 (MEASURE-6).

No answer-level defect was found in shipped output, and no speed finding was confirmed by timing.

## Lenses as run
| lens | model | its one question | why chosen |
|---|---|---|---|
| EMIT (emitted vs replaced, plus house rules and the standing questions) | opus | what the new walk path does worse or differently than BASE's ON artifact, in machine code, size and limits; duplication and the sibling/general-form questions | the subject emits C at three levels; the kit diff adds writers next to existing families |
| ANSWERS (soundness at both layers) | opus | do the vector bodies return exactly the scalar loop's value, kit layer and real artifact, at q16 / w16 / w32 | promise 3; a new search body |
| C18 (adversary on the lint, plus contract and abi) | opus | does the amended lint with legs (b), (c), (d) admit exactly the pair, and do the spec hunks and abi readers say what the code does | promise 4; a caller contract (D80); an abi step (D94/D207) |
| CHECKS (check adequacy, one row per sabotage) | opus | does every new path have a row, and does each row go red through its own net | promise 5; more than 5 rows moved, hence opus (skill §4) |
| MEASURE (measurement plus harness fidelity plus parallelism) | opus | is the timing rule fit to decide before data, and is the thing it times the thing it gates | promise 6; a written-before-data rule (r79) and a long job (the owner's parallelism item) |
| VERIFY | sonnet | re-ran 19 CONFIRMED items | skill §6 |

Coordinator jobs at setup: the dual identity sweep (14 arms), 28 prebuilt plants, and `make test-memfn-simdfloor` at SUBJECT (rc 0, 0 make error lines). `make test-memfn-g2` at SUBJECT and at BASE is under "Coordinator job results".

## Findings and PROPOSED dispositions
A finding found by more than one lens names every lens that found it. Each one is a single finding, so there was nothing to consolidate.

### Timing rule and job (MEASURE)
- **MEASURE-1: the FUNC arm cannot build, so the job never prints a VERDICT.** CONFIRMED, verifier HOLDS. `u3time_bundle.py:122-124` writes `f/<id>.c`, which is `func_text` of OFF. That file `#include`s `<id>.h`, and nothing copies the header into `f/`. On a 2-row smoke the census reports `build_failed 4`, and `u3time_job.sh:82` then exits 1. This is box-independent, and the `--dry-run` builds nothing, so it cannot see it. **PROPOSED FIX-NOW**: one line (copy the header, or emit FUNC's header), plus a 2-row end-to-end smoke (bundle -> census -> run -> ana) as a standing selftest of the job. It must land before the rule's FREEZE commit (R-6: "the timed code is the reviewed code").
- **MEASURE-2: at x86 targets ON retargets the WHOLE matcher's ISA.** CONFIRMED, verifier HOLDS at v3/clang. The file-wide `#pragma GCC target` / `clang attribute push` stays even when the walk rows are denied. A non-walk function's machine code differs between OFF and the deny-at-v3 artifact (`xorps` -> `vxorps`, ...). So ON/OFF, and the D233 split ON-FUNC, both contain a third term. **PROPOSED FIX-NOW (rule text plus one reported arm)**: a reported arm `func_text` of the deny-at-T text (= OFF plus the pragma), or the census's `code_moved` also run OFF vs deny-at-T. The yardstick (TODAY'S LOOP, D210, §7.2) does not change. This keeps R-6 item 6's FUNC and adds a decomposition term. Main rules whether the reported arm suffices or the judged ratio should use deny-at-T.
- **MEASURE-3: VOID vs DELETE precedence and scope differ between the text and `u3time_ana.py:136-142`.** CONFIRMED, HOLDS. In the code a cell's fail beats another cell's void, the void is per cell, and short texts never void. The text says "the run is VOID" and "on any text". **PROPOSED FIX-NOW**: the text states the scope, the precedence (with its reason) and the short-text rule, and the code follows it.
- **MEASURE-4: R-6 item 8's window conjunction is not in the text, and the `+w16` short-call reading is implemented nowhere.** CONFIRMED, HOLDS. The text calls the same cells both judged and reported. `level_row` files `w32+w16` under w32 only. At v3 the population has no top-level w16, so the v3 window always prints `w16=-`. **PROPOSED FIX-NOW at the freeze**: pick judged or reported, and write the four-value conjunction table into the text and the tool.
- **MEASURE-5: completeness is read from the keys present.** CONFIRMED, HOLDS. A missing mover or text gives KEEP. An empty run gives `VERDICT w32=- w16=- q16=-`, and the job's expect line accepts that. One BAD program ends the job before ana runs, so the rule's "Incomplete ... VOID" never prints. No per-text missing count is printed (K35). **PROPOSED FIX-NOW**: ana reads the census movers and texts.tsv. A verdict box with 0 judged movers prints NONE. The bundle prints per-text counts.
- **MEASURE-6: pcrec-bench rows are JUDGED, though §7.2 says "new ones, not used by the findwhy, loopmend or wrapper nights".** CONFIRMED on the judged set (findwhy used 55 bench rows, and u2time used all of them). The rule's preamble says §7.2 holds. The wall-cap overrun (v3 window ~5.7 h before bench rows, against CAP 6 h and EST 4 h) is SUSPECTED: pcrec-bench is absent on the Mac. **PROPOSED FIX-NOW**: bench rows reported, not judged (one `src != 'bench'` in ana's judged set), or the freeze records the divergence with its reason; re-derive EST/CAP on the Linux box with the bench walk-token count.
- **MEASURE-7: four text-vs-generator disagreements** (the EQ-OR 1-2 member classes do not exist, band 1 is empty; "the freeze may tighten" G2a against R-6 3; the "*Recommend*" wording for settled choices; the w16 row count at x86-64). CONFIRMED. **PROPOSED DOC** (at the freeze).
- **MEASURE-8: under open choice 4's (no) reading, the freeze would hand-edit `verdict_cell`, which is unreviewed timed code.** SUSPECTED. **PROPOSED FIX-NOW** (small): a switch now (e.g. `U3T_Q16=judge|report`, printed in verdict.txt), with both arms in the selftest.

### C18 amendment, contract, abi (C18)
- **C18-1: `docs/spec/match_api.md` §6¶17 still says the abi "is `121` on every artifact pcrec emits today".** CONFIRMED, HOLDS. It is the one reader the step missed, and no suite reads it (the D94 addendum's lesson). **PROPOSED FIX-NOW** (one number, same change as the abi step).
- **C18-2: `simd_floor_check.py`'s module docstring is not amended.** The design names "its docstring" as the rule's home. Its EXCLUSIVITY, (b) and (c) sentences are now false at walk sites. CONFIRMED. **PROPOSED FIX-NOW** (doc, trivial).
- **C18-3: the spec promises the pair's PLACE ("after the walk's selector"), and no leg holds it.** CONFIRMED, HOLDS (verifier qualifier: the mutant also needs its SIMD_GUARDED_BYTES re-stamped, the attacker model where the emitter writes its own stamp). In shape (ii) the pair moves ahead of bracket A's `__body`, plus a prototype line. Every text leg is then clean, and the artifact never terminates on `ab12345678cd` (`2 10` printed ~10^8 times). Only toolchain-bound nets see it: gcc-16 -O0 refuses the recursive always_inline, and clang's -O0 rule fires. That is the class leg (b)'s own stated reason covers ("a macro in the inserted text that rewrites the scalar floor"). **PROPOSED FIX-NOW**: one order clause in `walk_pairs` (the pair stands after the end of the `<stem>wv` selector match, with no bracket reading needed, so W6's reason does not apply), an in-script control, and its sabotage row.
- **C18-4: leg (d)'s body reader ends a body at the first column-0 `}`.** An inserted `    {` / `}` therefore escapes S5898's clause. CONFIRMED, HOLDS. The reader is inherited (it serves the COND clause too), and the kit writes no such text. **PROPOSED PLAN**: brace-depth bodies; trigger: the next change to `routing_shape.bodies()` or a kit writer that emits a nested block. If the manager wants S5898's promise ("which leg (d) must catch") to be unconditional, it is FIX-NOW.
- **C18-5: the pair's adjacency is tested artifact-wide (`'%s\n%s\n' % (u, d) in ton`, simd_floor_check.py:292), not at the records' positions.** A second copy split by a common line is admitted when the kit's own pair also exists. CONFIRMED, HOLDS. **PROPOSED FIX-NOW** (small; the design's rule is "two CONSECUTIVE inserted lines").
- **C18-6: leg (b) tests `l.replace(exp, call, 1) in insset` (:330), membership in the set of all inserted lines.** The design says the substituted line "must EQUAL the inserted line". It is unreachable today through the raw legs, so this is defence in depth. CONFIRMED in-process, HOLDS. **PROPOSED FIX-NOW** (small; pair each deletion with its own inserted record, one to one).
- **C18-7: the accounting hunk landed in match_api §6.3.10¶9.** The design and abi_changelog cite ¶8. CONFIRMED, HOLDS. **PROPOSED DOC.**
- **C18-8 (SUSPECTED): (a) ¶15's parenthetical classes the pair as "target's own text" in a way ¶4 does not, and ¶9 puts it on the kit's side; (b) the three registry rows omit the "Inert at -fno-memfn-simd" / "`walk-vector` still denies every level" / "Answer-identical" facts their sibling `span-vector-q16` states.** **PROPOSED DOC.**

### Sabotage rows and coverage (CHECKS)
- **CHECKS-2: ten arms of U3 have no row and are not declared unplanted.** CONFIRMED, HOLDS. The arms: (a) the walk's include report, window_find.c:569; (b) the EQ-OR membership; (c) the w16 RANGES lane test; (d) truffle's complement line; (e) the q16 SHRN narrowing; (f) the final-block hit and miss `- d`; (g) bracket A's writer and the brackets' open/close; (h) the fit test and the OVER test; (i) rows_check's GRANT_OPEN hold (R-2); (j) leg (c)'s two conditions, each planted separately. The verifier's hand plants on the emitted text moved answers for (c) (END 4 vs 14) and for (e). This is the r233 F1 shape, and R-1 says "No row of the unit is OWED". **PROPOSED FIX-NOW**: one row per arm on the existing nets (G2-WV for b-f, C18/simd_guarded for g-h, a GRANT_OPEN plant for i, and S5896 split for j), or §6 declares an arm unplanted with its reason.
- **CHECKS-1: S3004's re-aim comment says `kit_kern_level` is "shared since U3 by the walk's levels".** It has one caller, vany_level. The walk reports its includes through its own `kit_level_block` call, which no row plants, and the S3004 plant leaves a walk-only artifact byte-identical. CONFIRMED, HOLDS. **PROPOSED FIX-NOW**: correct the comment. The row for the seam is CHECKS-2 (a).
- **CHECKS-3: S5892's REACH prints `PAIR` on both the plant and the clean compiler.** It greps the real pair, which the plant leaves in place. CONFIRMED, HOLDS. **PROPOSED FIX-NOW** (XS: require the absence of `RX_MF999_WV`, or exactly one `#undef` per site).
- **CHECKS-4: R-1's list includes S5660.** The design gives S5660 to R-62 (branch 1). Branch 1 is live at the freeze, yet no S5660, `ren_check_fixture.c` or `run_ren_check.sh` exists. CONFIRMED. The lane is right not to deliver it. **PROPOSED NOTED** (for main / R-62; R-1's wording is the kit manager's to correct).

### Emitted path and structure (EMIT)
- **EMIT-1: the walk copies its writers' cell lists.** `wv_ops_truffle` = window_vform.c `nib_ops`, `wv_ops_eqor` = vany.c `vany_cells`, and `wv_ops_bitmap` is derived from `tbl_ops`. A cell added to a shared writer and its owner's list leaves the walk's cell NULL, which becomes `kit_out("%s", NULL)` at a vector level only. CONFIRMED, HOLDS. **PROPOSED FIX-NOW** (small): each shared writer publishes its op list, and the walk takes their union with its reduction ops. There are 3 sibling sites.
- **EMIT-2: the level-function head now has three writers** (`vany_head`, `kit_kern_text`'s inline head, `wf_fn_head`); BASE had one for vany. CONFIRMED, HOLDS. **PROPOSED FIX-NOW** with EMIT-1 (one kit head writer), or PLAN with the trigger "the next head attribute change".
- **EMIT-3: `kit_kern_text`'s private 2,048-byte pool has one text of margin.** On vany's path, exhausting it records no `kit_fail` message. No witness fails today. SUSPECTED. **PROPOSED PLAN** (trigger: an eighth composed text, or a text over 256 bytes).
- **EMIT-4: object growth per artifact.** Median +1,616 B on a 1,817 B base at x86-64-v3 (about +89%), +672 B at x86-64, +104 B at armv8-a. The timing rule judges time only. CONFIRMED, HOLDS (the verifier's sample differs, with magnitudes that agree). Not against D210. **PROPOSED FIX-NOW in the rule text**: a reported size column beside each row's verdict (with MEASURE's fixes).
- **EMIT-5: w32 truffle writes the high-half lookup even when the set has no byte >= 0x80** (115 of 379 v3 truffle sites), and w32 has no range membership, so `\d` costs 10 ops per 32 B at w32 against 3 per 16 B at w16. SUSPECTED as speed. **PROPOSED PLAN**: membership chosen per (level, set) by cost; trigger: a w32 verdict that loses where w16 ranges win on the same class.

### Answers (ANSWERS)
- **ANSWERS-1: G2-WV's FLOOR_ALG floors and its `writers` line count `expected_alg`, the file's own prediction, never the rendered body's writer.** CONFIRMED, HOLDS. This is a population nobody counts (learnings §3). **PROPOSED FIX-NOW** (small): classify the ON body by its signature op and check it equals the prediction. Four regexes; the critic's census agreed with the prediction on every case.
- **ANSWERS-2: the `d < 0` text (`- k`/`+ k`, §3.4.4) is reached by no corpus site, by none of 30 constructed before-side shapes, and by no check.** G2-WV generates d in {0, 1..3}. SUSPECTED unreachable. **PROPOSED DOC**: §3.4.4/§6 state that no reachable site has a negative walk offset today, with the trigger that would make one, or G2-WV gains a d < 0 family if one can be planned.

## Counts by PROPOSED disposition
- FIX-NOW 20: MEASURE-1, -2, -3, -4, -5, -6, -8; C18-1, -2, -3, -5, -6; CHECKS-1, -2, -3; EMIT-1, -2, -4; ANSWERS-1; plus the 2-row job smoke within MEASURE-1.
- PLAN 3: C18-4, EMIT-3, EMIT-5.
- DOC 4: MEASURE-7, C18-7, C18-8, ANSWERS-2.
- NOTED 1: CHECKS-4.
- REJECTED 0.
(EMIT-2 is FIX-NOW or PLAN, the manager's choice; it is counted under FIX-NOW above.)

## PROBED-AND-HELD (summary; the full lists are in each critic's file)
- Identity: 7,378 patterns x 10 SAME arms, 0 movers (coordinator).
- Answers: 1,140 ON movers x 2 guard layouts x every search_from, plus 249 targeted cases: 0 differences. The minimum witness length is n = 0, and every n from 0 to 98 was covered. Two walk sites in one artifact: none in the population. Captures with a walk: none render.
- Inline contract: 2,280 objects (-O2 and -O0, three targets) hold no `*_wv*` symbol and no call to one. The §6 "at most one table load per find" rule holds at q16.
- Size limit: D240 add. 2's family edge n = 1356 stays DFA under every ON target. ON cannot rescue or refuse at the edge.
- C18: every red the design lists is red (45 mutations x 2 targets). The unplanted text is clean 832/832. The prefixes `log_base`, `rx_mf1` and `a_MF2` and the synthetic MF10 handle are tied correctly.
- Rows: 28 plants, each red through its own net (CHECKS' per-row list). `m6read_check_sab_anchors.py` rc 0. Cloud population: all four kinds PASS, and every U3 row is in exactly one shard.
- Timing: 23 constructed outcomes agree between a spec-from-text judge and `u3time_ana.judge`. The SHA pin `617f9f629` builds the subject's compiler and tools. Parallel timing is correctly not used.
- R-4 erratum: nothing reads the missing hash entry.

## By-id completeness
EMIT-1..5, ANSWERS-1..2, C18-1..8, CHECKS-1..4, MEASURE-1..8: 27 findings, each with a disposition above. The verifier's 19 items all HOLD (VERIFY file).

## Coordinator job results
- Identity sweep: PASS (above).
- `make test-memfn-simdfloor` at SUBJECT: rc 0, 0 make error lines.
- `make test-memfn-simdfloor` at BASE: rc 0.
- `make test-memfn-g2` at SUBJECT and at BASE: both are red on this Mac (rc 2), and their FAIL lists are IDENTICAL (`.coord`'s g2fail lists, with numbers masked). The 5 reds are host-line floors and x86-only rows that are never chosen on arm64: window `floor default/head 64 loops report: 5 < 7` (x2, traced too), any `population kernels 40 < floor 96`, mfind `population sites 160 < floor 384`, rows `(b) rows never chosen: fn/mfind-w16 fn/mfind-w32`. U3 adds no G2 red on the Mac. The new WV section runs inside the window family at the default path and prints no FAIL. The x86 legs are the cloud's.

## Lessons for the guide (PROPOSED; the full text is in `.coord/process.md`)
1. A subject that ships a timing JOB: the coordinator runs it end to end on two rows at setup (MEASURE-1 was invisible to the job's own dry-run).
2. COMMON's compile budget counts every compile a check script makes internally (CHECKS overran a 4,000 cap at ~19,000).
3. The plant builder prints the whole SAB_REACH output.

## Freeze drift
None, checked at hand-back. `lane/memfn-r64u3` is still `405223737`. origin/main is still `c18bf8e29`; this was read without a fetch, so the launcher should fetch before ruling. decisions.md and plan.md have no diff between the freeze and origin/main. The rulings file in the lane worktree has the same sha256 as the copy the critics read. Local `main` (`feb75f7a4`) is behind origin/main, not ahead.

## For the filer
- `review/C18.md` and `review/verify.md` quote match_api by LINE in places (e.g. "line 1849", `sed -n 1847,1851p`). Run `make -s test-spec-history` and `make -s test-plan-lint` before committing, and rewrite those as section cites if either reds.

## RULINGS (kit manager, 2026-12-30)
Every PROPOSED disposition is ACCEPTED as drafted, with these settlements:
- **MEASURE-2:** the JUDGED yardstick at an x86 target T is the deny-at-T text: OFF with the file's target pragma, today's loop as `-fmemfn-simd=T` ships it. OFF and FUNC are REPORTED arms. Main may object; D210's "today's loop" is read as the loop at that target.
- **MEASURE-4:** the `+w16` short-call cells are REPORTED, with a conjunction table in the text and the tool.
- **MEASURE-6:** pcrec-bench rows are REPORTED; EST and CAP are re-derived on Linux.
- **MEASURE-8:** a `U3T_Q16=judge|report` switch.
- **EMIT-2:** FIX-NOW with EMIT-1 (one kit head writer).
- **C18-4:** PLAN, as proposed.
- **CHECKS-2:** one row per arm a-j, plus a row for C18-3. The ids are main's.
- **CHECKS-4:** NOTED. The kit's ruling R-1 wrongly listed S5660.
- **Freeze note:** the lane's rulings file is gitignored by design. The rulings stand in this section and in the kit journal, and the C18 (P) record is asked of main.
