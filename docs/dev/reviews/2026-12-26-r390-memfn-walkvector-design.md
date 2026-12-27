# r390: memfn-walkvector-design (DESIGN + ARCH mode) — DRAFT with PROPOSED dispositions

## Subject
- `docs/design/memfn/walk_vector.md` rev 0, doc commit 03c0d5a0f, branch `lane/memfn-r64` @ 44fc48e95 (both recorded by `git rev-parse` / `git log -1 --format=%H --`). A build lands on origin/main 56149479f (the branch's parent; the branch adds docs and evidence only, so code is identical).
- Clients in force: R-62's `walk_table.md` and `loopmend_rule.md` on origin/lane/loopmend @ a7144654c (not merged).
- Rulings frozen at 56149479f (decisions.md blob bcc4b36a5, plan.md blob 2a733cdef). FREEZE DRIFT at hand-back (19:13): none. origin/main, lane/memfn-r64 and origin/lane/loopmend did not move; `git diff --stat 56149479f origin/main -- decisions.md plan.md requests.md src cli lib memfn/src tests` is empty.
- FREEZE NOTE: ruling R1 (the kit manager's ruling to the lane) has no committed record. Its file `docs/dev/lanes/r64des_rulings.md` is gitignored, and critics got it only as the launcher's verbatim quote (RULINGCHECKS-10).
- Mode: design, with §3 reviewed as an architecture section. The round answers whether the note is READY for Q-1 and for a build under each answer. It does not answer Q-1.

## Evidence re-run at setup (coordinator)
All seven reproduced:
- premise.sh: 48/48 artifacts stamp `none`, and the control behaves as described.
- sitemap.sh: identical, apart from the subject's own file.
- stopsets.py: byte-identical.
- exact_selftest.py: identical figures.
- vfind_proto.c: 0 mismatches each on NEON, x86 under Rosetta, and ASan.
- sse2_ranges.c: 0 mismatches.
- finds_per_call.py: byte-identical, 715 cells, 1m39s.

The premise lens also re-derived calls and finds independently: equal on 715 of 715 cells. Gap: vfind_proto.c has no plant switch, so §4.3's sentence "its two plants are caught" cannot be re-run as committed (PREMISE-6).

## Verdict
**Not ready for Q-1 as framed, and not ready for a build go.** The core helper is sound in the real artifact:
- (B) spliced into all 143 byte-loop artifacts plus 38 crafted ones: 0 answer mismatches over about 107M variant calls.
- (C) the same, wherever d >= 0.

What fails is the question put to the owner. Q-1:
- attributes (A)'s exclusion to rulings that do not say it (F1);
- omits (B)'s largest cost, which is an amendment to an owner rule (F2);
- overstates (C)'s seam: the kit writes the host statement itself (F3);
- decides (B) over (C) by a count that is not the quantity separating them (F4).

Separately, the note builds a second copy of several mechanisms the kit already declares (F8-F11): vany's kernel, the (form, level) family, fn_rows' BODY/PREFIX, and the finder's layer axis. Each needs a name and a reason before any unit list stands.

A rev 1 is needed: the text fixes below, plus an explicit home decision for F8-F10. Then a re-check round staffed with the ruling lens, aggregation, and one readiness critic per build unit.

## Lenses as run
| lens | model | question | why chosen |
|---|---|---|---|
| sitemap | sonnet | site-map completeness (re-derive the moves under (B)/(C) by grep before reading §3.2/§9), with the register as a sub-part | arch mode, always |
| aggregation | opus | second mechanism / private copy / narrowed table, with the seam round trip and the standing questions (sibling of a family; general form + unlocks) | arch mode, always; a planner/kit seam |
| soundness | opus | answer identity of (B) and (C) SPLICED into the real emitted artifact, plus a literal hand-execution with the kept guards | design proved on a study harness (r216 rule) |
| premise | opus | every assumption tested; the Q-1-deciding count re-scored by the quantity that differs | new mechanism; a count decides between shapes |
| rulingchecks | opus | rulings and their consequences (the one lens to verify owner quotes); check adequacy of §6 (owns all plants) | the note cites rulings; it proposes 12 sabotage rows |

All five finished between 9 and 16 minutes, and all passed lanecheck (DONE rc=0). No verifier agent was launched. The coordinator verified inline; the calls are in `.coord/`:
- RULINGCHECKS-1/-2/-4 against the records (D210 decisions.md:10487-10491, D155 item 6 and add. 2 at :9354/:9372, D201 add. 2 and 5, D207 :10456, abi_changelog 116);
- AGG-5's length drift, re-run: OFF 18966 / armv8-a 18929 / x86-64-v3 18931;
- SITEMAP-1/AGG-6 by reading window_text.c:262-300 `wf_frame`;
- the SOUNDNESS-1 mechanism from window_find.c:39-41 (RAISE is inside the statement);
- SOUNDNESS-2's asm lines (six3_shl.s:520-572);
- RULINGCHECKS-11/-12, re-run on the critic's plant file: S5652 and S5650B each 0 of 28,032,480 mismatches, base 0.

## Findings (consolidated), with PROPOSED dispositions

### Answer level
- **F0 = SOUNDNESS-1** (CONFIRMED in text, reach SUSPECTED): under (C) the pre-advance line runs BEFORE the statement's RAISE. With d < 0 (B-walk admits it, window_find.c:39-41) and scan_position 0, `scan_position + d` wraps. The §4.3 loop's `q + VW <= N` then loads at s - 1: SIGBUS with a guard page below. No artifact in 143 + 75 probes has d < 0 on B-walk. **FIX-NOW (text):** (C) declines d < 0 or is placed after RAISE, and the helper tests Q >= N first. Add a (C) d < 0 row to §6.

### Q-1 framing (the owner question; fix before it is put)
- **F1 = RULINGCHECKS-1 + RULINGCHECKS-10** (CONFIRMED against the record): no ruling forbids (A).
  - D210 bars SIMD from the DEFAULT artifact. (A) is opt-in too.
  - D239 restates D210.
  - The only "does not move by a byte" sentence is R-64's NEED, which is main's request text, plus R1, which has no record.
  - The owner's own rulings prescribe (A)'s shape: D155 item 6's AMENDMENT ("the SIMD-off artifact routes through the helper too, a one-time, measured byte move and abi event"), D201 add. 2 ("just code organization") and add. 5 ("Policy is inline wrappers where possible").
  - **FIX-NOW:** §3.1, (A)'s verdict and Q-1 name R-64 NEED (main's, which main can lift) as the bar, and present (A) as the owner-ruled shape with its one-time measured byte move. Commit R1 or cite R-64 NEED instead. Main decides whether to lift its NEED before Q-1 is asked.
- **F2 = RULINGCHECKS-2** (CONFIRMED): (B) breaks the owner's FLOOR RULE (D155 item 6 / add. 2: SIMD-on = SIMD-off + guarded text; one helper subtracts `simd_guarded`). Its ON text lacks the OFF piece. (B) is therefore an owner amendment, not only D80 spec hunks. (C) keeps the rule literally.
  - Coordinator note (COORD-1): (C) and (B) both put SIMD-only text inside a function body. D155 item 6's amendment places "the SIMD choice ... at FILE SCOPE, and the body makes one plain call". Rev 1 should state main's reading of whether a body-level ON-only line is consistent with it.
  - **FIX-NOW** (Q-1's cost column).
- **F3 = SITEMAP-1 + AGG-6 + AGG-9** (CONFIRMED by reading): the kit writes the E-find statement itself (`wf_frame`, window_text.c:262-306), and the use sink already offers line-start brackets (memfn_sites.c:463-475, :999-1004). So:
  - (C)'s pre-advance line can be the first line of the kit's own STMT use, with no new reply piece, no sink member and possibly no `MF_SITE_ABI` step. It needs only a stated fact that the cursor hook is a writable lvalue.
  - "pcrec's emitter places it (emit_dfa.c, memfn_sites.c's use writer)" is wrong: there is no use writer there, and the cover host is known.c `pcrec_cover_site`, which is missing from the map.
  - A (B') variant is unlisted: the whole OFF line replaced by a whole ON line, which is the existing replaced-line kind generalised, with no mid-line bracket.
  - Seam round trip: (B)'s callback is not text-round-trippable as specified; the held-header MARK route would be. (C) as kit STMT text is.
  - **FIX-NOW:** re-cost (C), add (B'), and redo §3.3's "(C) has the smaller seam".
- **F4 = PREMISE-1 + PREMISE-2 + PREMISE-3** (CONFIRMED, by a re-instrumented run of 143 patterns x 5 texts; control equal on 715/715):
  - §3.3 decides by FINDS. What (C) leaves scalar is BYTES walked after the first find of a call: 31.4 % on prose, against the 14.6 % in finds. What (B) adds beyond (C) is the bytes in later trips of at least one block: 26 % on prose and source, 10 % on CSV, 0.0 % on dense text (all 1.18M later trips are 1 byte).
  - The condition "finds per call at most about 1.05" is not checkable as written (no text set, no pooling unit, no population) and misorders 66 cells. For example, `(?m).$` makes 69 finds per call but 0 later bytes, and `\d{2}` makes 1.44 finds per call with 56 % of bytes in block-sized later trips.
  - The texts cover neither short calls (every call is 64 KiB) nor intermediate spacings.
  - About 95 % of (B)'s extra helper calls are trips under one block, a cost no count prices.
  - The recommendation (B) survives on natural text, but its basis must be restated.
  - **FIX-NOW:** a bytes table with its command, and a checkable (C) condition (share of bytes in later trips >= VW, per pattern and text, below X %). Q-1 carries the trip-length histogram and the timing cell that would overturn (B).
- **F5 = RULINGCHECKS-3** (CONFIRMED): U0 under (B)/(C) is a pcrec hunk under D212 add. 1's optimization hold. add. 4 is the precedent: a kit design's small pcrec hunks needed an owner exception. **FIX-NOW** (one sentence per option). Main states whether D239 covers U0, or Q-1 carries a hold exception.

### Interface and contract
- **F6 = RULINGCHECKS-4** (CONFIRMED against D207 and abi_changelog 116): three new `MEMFN_FORMS` values are a stamp value-set change, so an `rx_info.abi` bump (with the D76/D94 ritual and a (B) re-pin) at EVERY Q-1 answer. §5.3's "not an abi event" is wrong. **FIX-NOW** (U3's file list, §5.3).
- **F7 = RULINGCHECKS-5 + SITEMAP-2 + SITEMAP-6** (CONFIRMED): the "138 `MF_SITE_ABI` readers re-pinned" are mostly mentions and history citations. Code reads the macro by name in about 21 files, and no literal pin exists. "SIMD_GUARDED_BYTES 55" and "replaced call 6" mix readers with records. **FIX-NOW:** a (file, role: moves / re-cut / read-and-held) table, and D94's ritual applied to the value.
- **F12 = AGG-5 + PREMISE-7 + SITEMAP-8(1)** (CONFIRMED):
  - The contract already has two asides, the replaced call line and the moved header line. §3.1 omits the second.
  - StrBuf already counts mid-line bytes (`pcrec_sb_scaffold_putc`, sb.c:309-321).
  - (B)'s `simd_inline` would be a third replaced-piece arithmetic.
  - **PRE-EXISTING DRIFT, verified:** at 56149479f the replaced call line is NOT compensated. `\d{30}` quotes 18966 bytes at OFF and at x86-64 (no form), but 18929 at armv8-a and 18931 at x86-64-v3. limits.md §8.3¶1's last sentence ("every figure ... is the SIMD-off figure") does not hold today.
  - **FIX-NOW** (name both precedents, one replaced-piece primitive as the general form). **PLAN for main:** a K entry for the §8.3¶1 drift, whatever Q-1's answer.

### Second mechanisms and family (architecture)
- **F8 = AGG-1 + RULINGCHECKS-7 + AGG-10** (CONFIRMED): the helper's contract (least position at or after pos in a set, else n, reading only [pos, n)) already exists in several places:
  - `memfn/src/vany.c` `mf_kernel_find_any`: the same contract, a selector, a per-level helper and the same final-block loop, for K <= 3; its header names "the set-find's territory" and "a priced choice that offers it" as open;
  - kit request R-53 at k = 1;
  - [CLASS-RUN-SKIP] and [OPT-SIMD-REVWALK].

  The note cites none of these. The family is also wider than §8: the SKIP ADVANCE sites (STAY/EDGE/VMSPAN/VMSTRIDE, memfn_sites.def:67-74) take the complement test with the same block writers. **FIX-NOW (design):** say whether WV's helper IS the kernel generalised (one loop writer) or why two writers are kept. Add the SKIP sites to §8 with a trigger.
- **F9 = AGG-2** (CONFIRMED): the walk-vector level table is the fifth member of neon_v.md §4.8's "(form, level) -> writer" family. It fires that row's filed D77 trigger by both clauses. It is a narrowed `mf_formdecl` with no `insn` (so no G2 forbid/objdump leg) and no `guarded_max` (so a bound set by measurement where siblings cap by construction). **FIX-NOW (design):** build the general form first, or argue against the trigger with a register row.
- **F10 = AGG-3** (CONFIRMED): "SIMD rows above a scalar row, `__body` = the row below's text called by name" already exists as `fn_rows[]` BODY/PREFIX (ofsskip.c:537-556). E-find already reaches it through `ren_fused[]` RF_FN "B-fn". Under (A) that IS the design. Under (B)/(C) its file-scope half is still that machinery. **FIX-NOW (design):** name it and route through it, or record why not.
- **F11 = AGG-4** (CONFIRMED): the finder has a declared, unbuilt SIMD-layer axis for the FIND (fields.def L_W16/L_W32, the LINER pick, `fd_w64_built`). It has no q16. The note puts the layer choice in a renderer predicate instead, so two vocabularies would read one layer. **DOC:** one paragraph saying whether the axis is retired, kept dead (with a register row), or is the key.
- **F16 = AGG-7** (CONFIRMED): the set-to-table step has five homes. WV-w16's ranges writer and its covers() must read `kit_set_test`'s ranges, which is R-62's one range source, or they become the second range walk R-62 rules out. **FIX-NOW** (a sentence in §4.2). State whether a C-table site takes the row.
- **F17 = RULINGCHECKS-6 + AGG-8b** (CONFIRMED): D155 Q-R9-7 is "one deny per (form, width)", with vrun-w16/w32 as precedent. Add `walk-vector-w32` and `walk-vector-w16`; the rule judges per level. **FIX-NOW.**
- **F18 = AGG-8a**: the levels_c.def op list lacks the variable shift §4.4 relies on and the `shrn` reinterpret cells. **NOTED.** Fix it in U2's text.

### Site map and register (architecture)
- **F13 = SITEMAP-3** (CONFIRMED): U0 omits every `mf_sink` filler (formhash.c's two sinks, 7 G2 generators, targets_check.c, arm_fixtures.c, and pcrec's witness). formhash.c without `simd_inline` gives a form hash blind to the vector piece (the K35 shape). **FIX-NOW** (under (B)).
- **F14 = SITEMAP-4 + SITEMAP-5** (CONFIRMED):
  - The length-accounting list stops at 4 files. Missing: internal.h's records, `pcrec_sb_splice` (which would drop a new counter), `vm_stmt.c` `vm_floor_add` (it assumes whole-line records), and `emit_compound.c:68`.
  - The C18 list is leg (c) only. Missing: leg (b), the `nbytes` arithmetic, the exclusivity lint, (d) routing_shape, `span_vector_identity.py`, libc_census, d27.py in U0, and about 14 mech rows that read selector/bracket text.
  - The spec list is missing match_api §6.3.10¶9 and limits.md §8.3¶3 (a bound row per new token).
  - **FIX-NOW.**
- **F15 = SITEMAP-7 + SITEMAP-8** (CONFIRMED): the note has no ride-along register disposition.
  - Rows to dispose: 47 (fires at the next MF_SITE_ABI event), 44 (a fourth selector writer), 56 (a membership chooser, window_text.c), 6c (a noted deviation on compile.c length readers), 7b/13, 49/43 (43 is stale: winsplit landed), and 48.
  - Roadmap triggers to dispose: [SIMD-SIZE-PARITY], [PILOT-SIMD] and [MEMFN-ENTRYSINK].
  - Three rows to propose: one description of the guarded kinds; a sink-capability check; the near-copy StrBuf bracket pairs.
  - **FIX-NOW** (the R1 ruling asked for the architect shape).

### Loop text and its checks
- **F19 = SOUNDNESS-2** (CONFIRMED, asm): under (B), gcc-16 -O2 reloads the stop bitmap (`ldr q28`) at the head of E-find's `for (;;)` on every find, which on the near-miss patterns means every near miss. The `vshlq` respelling does not touch that load. Under (C) the helper runs once per call. §4.4's "loads hoist" is false in the artifact. The §6 check "a table load inside the loop" does not say which loop. **FIX-NOW** (name the E-find loop in the check; either hoist the vectors into statement-scope declarations or price the reload in the rule).
- **F20 = PREMISE-4** (CONFIRMED, asm): a call shorter than one block costs the lead-in, the while compare, up to three final-block compares and a 32-byte table load, not "one compare". This is R-64's first named regime. **FIX-NOW** (state the real cost, or test `N - Q < VW` first).
- **F21 = PREMISE-5 + PREMISE-6** (CONFIRMED): the "x86 0 mismatches" evidence is a 16-lane SSSE3 truffle loop. It is not WV-w32's 32-lane loop (which has a 32-to-16 tail switch and cannot run under Rosetta) and not WV-w16's ranges loop (only its lane test was checked). The header's "d" axis does not exist. The plants have no switch. ASan sees reads past N only, never reads below the entry. **DOC** (state what is unchecked until G2 at U4; commit the plant switches).
- **F22 = RULINGCHECKS-11 + RULINGCHECKS-12 + AGG-1's divergence** (CONFIRMED, re-run): the final-block shift and the `N - VW >= q0` condition each make the other redundant.
  - S5652 (condition dropped) is an EQUIVALENT MUTANT for answers on NEON, x86 and ASan.
  - A pure unmask (S5650B) is equivalent too. S5650 as written fails only through a base-offset error. The pair fails (4.77M mismatches).
  - vany already ships the unmasked final block.
  - **FIX-NOW:** keep one guard and plant that one, or plant the pair. Name G2's READS layout L as the below-entry net with a reach floor.
- **F23 = RULINGCHECKS-13** (CONFIRMED by reading): the "one cloud mechrows run" is x86-only, so the q16 answer plants (S5650-S5655 at q16) are invisible there; on the Mac S5654 gives 8.5M mismatches. WV-w16 renders only at `-fmemfn-simd=x86-64`, which G2 must run, with a counted floor of sets with R_MAX + 1 ranges (the prototype has 2). **FIX-NOW** (§6/U4/U5).
- **F24 = RULINGCHECKS-14** (CONFIRMED): S5657's named net is inverted (an equality check passes when the deny is unread). The real net is memfn_arm.py's DIFFER class (floor + witness), which reaches only WV-w16 on the amd64 cloud. The q16 deny needs a pins cell like S4506's. **FIX-NOW.**
- **F25 = RULINGCHECKS-15** (CONFIRMED): S5660 has no net. `wf_ren_check` is never fed a violating table, so deleting the rule is equivalent. R-62's twin row (walk_table.md:78) has the same gap. **FIX-NOW** (one test fixture in U1, shared with R-62).
- **F26 = RULINGCHECKS-16** (SUSPECTED): G3 (the OFF sweep) reaches S5658 but not a predicate that admits the wrong level (WV-w32 at x86-64). **PLAN:** a plant row with its net named (probably the amended C18 leg run at every `--list-cpu-targets` row).
- **F27 = RULINGCHECKS-17** (CONFIRMED): S5661's "stamp census" is unnamed, and `stamp_mover_census.py` is a migration classifier. Name simd_guarded_check.py and C11's movers half, with reach counts. **FIX-NOW.**

### Process and doc
- **F28 = RULINGCHECKS-8:** D239's landing gates (code critic r391, full cloud suite) are not among the §9 units. **FIX-NOW** (add U7).
- **F29 = RULINGCHECKS-9:** Q-2's "not selected, as K-4 says" has no referent, and §4.2 renders WV-q16 at every armv8-a ON compile. Use "lands as CANDIDATE (D155 Q-R9-2), not ACCEPTED until add. 8.2". **FIX-NOW.**

## PROBED-AND-HELD (summary; per-lens detail is in review/)
- Splicing (soundness):
  - (B) and (C), each with scalar, NEON L=0 and NEON L=1 helpers: 143/143 byte-loop artifacts plus 38 crafted (d = 1, 2, 3, 9; RAISE windows; -i; utf8; high-half sets; D1w via `--memfn=no-fd-d1`), 0 mismatches.
  - 17.9M control calls x 6 variants, plus 217,200 short subjects (n 0..49, guard page after), with every start offset.
  - The kit was validated by 2 self-plants: 4,556 and 346 mismatches.
  - Exactly one host statement per artifact. `_lo` is read only to seed the cursor. The no-find value is the constant `subject_length`.
- §2 facts 1-3 and the route table (premise, 36 trace compiles): held. -fno-memfn-simd admits no level: held. `wf_renders` stays renderable under R-62's opening: held by construction. The §4.2 census figures: held.
- Owner quotes (rulingchecks, 5 checked): D239, R-64 ORDER and WITH R-62, D201 add. 2 and D147 add. 8.1 held verbatim. D147's layer rule agrees with §7's yardstick. So do D233 and D238's "new row, not an if".
- Plants (rulingchecks, 24 builds): S5650 (as written), S5651, S5653-S5656 and S5659 CAN-FAIL. S5652 and S5650B are EQUIVALENT. The §4.4 `vshlq` spelling gives 0 mismatches.
- Host survey (sitemap, 286 compiles including `--engine=vm`): one E-find walk per artifact, 0 at vm. The MLINE, LMHIT and VM-hat hosts were not reached by 36 probes (residue).
- Table census (aggregation): 475 declaration lines plus 20 .def files. The predicate opening, the WALK support row, formhash's entry and `simd_rows` were held as non-duplicates.

## Which lens caught what
- Q-1 framing: rulingchecks (F1, F2, F5). sitemap and aggregation found F3 independently. premise (F4).
- Interface: rulingchecks (F6), sitemap + rulingchecks (F7), aggregation + premise (F12, including the pre-existing drift).
- Second mechanisms: aggregation (F8-F11, F16, F18), with rulingchecks also finding F8 by the request/plan route.
- Site map and register: sitemap (F13-F15).
- Answer and loop: soundness (F0, F19), premise (F20, F21), rulingchecks + aggregation (F22).
- Checks: rulingchecks (F23-F27).

## By-id completeness
SOUNDNESS-1 to -2: F0, F19. PREMISE-1 to -3: F4; -4: F20; -5/-6: F21; -7: F12. RULINGCHECKS-1/-10: F1; -2: F2; -3: F5; -4: F6; -5: F7; -6: F17; -7: F8; -8: F28; -9: F29; -11/-12: F22; -13: F23; -14: F24; -15: F25; -16: F26; -17: F27. AGG-1: F8/F22; -2: F9; -3: F10; -4: F11; -5: F12; -6/-9: F3; -7: F16; -8: F17/F18; -10: F8. SITEMAP-1: F3; -2/-6: F7; -3: F13; -4/-5: F14; -7/-8: F15 (and -8(1): F12). COORD-1: F2.

## Recommendations to the launcher
- D27 spec-first author: RECOMMENDED at the build, for the §4.1 helper contract ("the least q' >= Q ... reads only [Q, N)") at each level, with guard pages on BOTH sides. Every critic-built control in this round guarded the end only, or reached below the entry only by a poison mask.
- Re-check staffing for rev 1: the ruling lens (F1/F2/F5 reframed), aggregation (F8-F10 homes), and one readiness critic per build unit. The readiness critic for U0 re-greps the length readers (F14).

## Lessons for the guide
- A design that places SIMD text inside a host statement gets a lens asking WHO WRITES THE STATEMENT. Two lenses found the kit writes it, which collapses (C)'s seam cost. The note had assigned it to pcrec.
- When a count decides between two coverage shapes, the premise brief asks for the quantity in the UNIT of work saved (bytes or tests), not in events. Here finds and bytes disagreed in both directions.
- A sabotage pair of mutually redundant guards: plant each alone AND the pair. Each alone is equivalent.

## Manager's ruling (kit manager, 2026-12-26)
- **Verdict accepted: NOT READY.** Q-1 as put to the owner on 2026-12-26 (slug `vector-loop-placement`) is WITHDRAWN; it returns, reframed, after rev 1 and its re-check.
- **F1 accepted, and it is the kit manager's error.** The lane's ruling R1 said (A) moves the default "which D239/D210 forbid"; neither does. The bar is R-64's NEED ("the default artifact does not move by a byte"), main's text, which main can lift; the owner's own rulings (D155 item 6's amendment, D201 add. 2 and add. 5) prescribe (A)'s shape. Rev 1 presents (A) as a candidate with its one-time measured byte move; main is asked whether it keeps its NEED.
- **FIX-NOW as proposed:** F0, F2-F10, F12-F17, F19, F20, F22-F25, F27-F29 (F1 as above). F3: add (B') and re-cost (C) as kit STMT text. F4: the bytes table, a checkable (C) condition, the trip-length histogram. F8-F10: an explicit home decision (vany's kernel generalised or two writers argued; fn_rows BODY/PREFIX; the (form, level) family) before any unit list.
- **DOC:** F11, F21. **NOTED:** F18 (in U2's text). **PLAN:** F26 (a plant row with its net named, at build).
- **For main:** F5 (does D239 cover U0's pcrec hunks under D212 add. 1, or does Q-1 carry a hold exception); F12's PRE-EXISTING drift (limits.md §8.3¶1's SIMD-off-figure sentence false at 56149479f: `\d{30}` 18966 OFF vs 18929 armv8-a, 18931 x86-64-v3) as a K entry, whatever Q-1's answer.
- **D27 author:** accepted in principle for the build (the helper contract at each level, guard pages on both sides).
- **Re-check (rev 1):** ruling lens, aggregation, one readiness critic per build unit; review number asked of main.
- **Process changes:** accepted: the premise row's "re-score a deciding count in the unit of work saved", and "who writes the host statement" for in-statement SIMD placements (both into the critic skill at main's merge, proposed in responses.md, since the skill is shared); "time a one-row subset before deferring a re-run"; "a TU of k variants counts as k builds". 
