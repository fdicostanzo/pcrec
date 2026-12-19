# r252 memfn-landctx2-design (DESIGN mode, RE-CHECK) — DRAFT with PROPOSED dispositions

Coordinator: crit-memfn-landctx2-design (opus). Launcher: the memfn KIT manager (rules this draft). Date 2026-12-19.

## Subject

- docs/design/memfn/landctx_design.md, PROPOSED rev 1, commit b63117048 (branch lane/memfn-landctx). It fixes review
  r251 (rev 0 at 03a7f61ef). The kit's design for R-55: a reject-only LEFT CONTEXT check on PRE presence entries
  ([FLIP-LOSSES] unit 3).
- The critics got the rev 0 -> rev 1 diff as a file (R/subject/rev0_to_rev1.diff), plus the r251 draft and ruling.
- BUILD tree: main 6c2473822 (= origin/main; the subject branch has no code change against it). The review worktree
  was built once with gcc-16 at -j4. r251's run kit was reused and repointed: rk, the oracle, the find-all driver, the
  trace compiler kit/trb, premise_probe, and r251's sound-lens splice tools, now shipped as kit/splice. Sanity rows
  reproduced at setup: M1 0 diffs; M1 `nobound` faults; R1 0 diffs; the probe 6/6; MFPRES.
- Rulings frozen at 6c2473822: decisions.md, plan.md, requests.md, responses.md, dev_journal.md.
- FREEZE DRIFT: none. main, the subject branch and every ruling file were unchanged at hand-back.
- FREEZE NOTES:
  - PREMISE TEST 1 cites the denied docs/dev/lanes/landctx_evidence/premise.c. Critics used kit/premise_probe instead,
    which reproduces all five arms.
  - "kit-start: go" has no decision record. Its only record is main's 2026-12-19 priority note, which the subject reads
    correctly.
  - Q-4 quotes "main's stated LEAN ('not a public flag')". No record holds it at the freeze (RULING-2, verified by
    `git grep -i 'not a public flag' 6c2473822`: the one hit is an r1 critic text, not main).

## Verdict (proposed)

**NOT READY for a build go as written. One more text revision is needed, smaller than r251's. No answer-level defect
was found.**

The rev 1 shape holds at the answer level. The context never becomes a rendered term. It is decided once after the
render row and rendered by one parameterised writer. The soundness lens spliced rev 1's text literally into the real
artifact:
- 14 member and 16 run landmark patterns, plus 8 sites at `-fmemfn-simd=x86-64`;
- about 70,000 find-all runs;
- guard pages below 0 and above n;
- result vs libpcre2: 0 diffs, 0 faults.

Reach controls went red: `nobound` faults, `off1` and `floorlo` diff.

The open items are in the PLUMBING the fix added and in the CHECKS:
- F1, an LC-0 build-breaker: `kit_pres_landmark` is not `pres_layout_check`'s head. Substituting it fails
  `mf_define` on ON_MISS member heads and on lead+tested-run sites. Witnesses: `a.*z` and `[a-c]z.{0,3}done`.
- F2: the widened run loses its own-length floor in the seam.
- F3: the PC2 decision has no record for the close to print.
- F6 and F7: the G2 checks. As today's family checks, 4 of the 17 rows cannot go red, and no generated site reaches a
  member landmark.

## Lenses as run

| lens | model | one question | why chosen |
|---|---|---|---|
| premise | opus | is every "today" sentence of rev 1 true at the build tree, and does every KEPT function still have the property its new role needs (each landmark path's writer, term source and gate field contracts traced separately)? | design re-check of a new mechanism; r251's accepted premise-row lesson |
| fixind | opus | for each thing rev 1 ADDS, traced in today's code: read cycles, inputs not yet fixed, unstated sibling fields, unsized storage? Plus the two standing questions (sibling of a family; general form + unlocks) | RE-CHECK of a revised design (fix-induced row); the launcher asked for it |
| sound | opus | applied literally in the REAL artifact with every kept guard, does the rev 1 render move an answer or read outside [0, n)? Includes P4 at SIMD levels | a filter claiming answer identity; splice-into-artifact (r216); the launcher asked for cluster A and B |
| checks | opus | can each proposed check fail on its target with a reaching witness over a counted population, and is its control independent? The design's plants were this lens's alone | 17 sabotage rows (more than 5, so opus per §4); the launcher asked for R/S |
| ruling | opus | does rev 1 agree with every ruling in force (including the kit manager's five r251 points, read literally), and what follows from each owner-question recommendation? The only lens that verifies quotes | rulings relied on + caller-facing contract; main rules Q-1..Q-7 after this round |

Not staffed:
- complexity: the check is O(w) per hit with w <= 8, and a rejected hit resumes at c + 1 (held in r251).
- adversary: no trust boundary.
- cost-and-overlap: no build proposal.

## Which lens caught what

- F1 (landmark vs head): premise and fixind, independently, from code + trace.
- F2 (run `len` rule): premise and fixind, independently.
- F3 (PC2 record), F9 (producers), F14 (family), F15 (Q-7 record), F16(c) (window `pred` clear): fixind only.
- F4 (floor-decline home) and F5 (comment wording): premise only.
- F6, F7, F8, F10(a), F12, F16(e) (the card): checks only. Sound reached F7's fn-every-pos half from its own side.
- F10(b)(c), F11, F13 and the owner-question findings (F17-F19): ruling only.
- SOUND-2 (signatures): sound only.

## Status of r251 findings (union of the lenses' status lines)

| r251 | status | by | note |
|---|---|---|---|
| A | PARTLY | premise, fixind (PARTLY); sound (FIXED at answer level) | (i)-(iv) fixed; (v) the accessor is wired into `pres_layout_check` with the wrong answer (F1); the PC2 decision has no record (F3) |
| B | FIXED | premise, sound | SIMD trace reproduces; rung sites answer as the oracle at x86-64 |
| C | PARTLY | premise | the scaffolding no longer moves; the "stays TRUE" argument quotes "may begin", while K3 run sites print "begins ... one compare of the whole run per hit" (F5) |
| D | FIXED | premise | the `start` refusal is now stated; a new gap in the same validator is F2 |
| E | FIXED | premise, fixind | by-value view; no context in `run_part_terms` (callers hold a local, not just `->` to `.`, cosmetic) |
| F | FIXED | fixind, sound | `kit_back_bound`, one reading of §14.7; family residue in F14/F15 |
| G | FIXED | fixind | |
| H | FIXED | ruling | |
| I | PARTLY | fixind (PARTLY); checks (FIXED) | resolved to PARTLY: fixind's code claims verified (MFPRES is per site, written only after `mf_define`; a declined PRE site is never defined), F9 |
| J | FIXED | ruling | |
| K | PARTLY | ruling | F11 |
| L | PARTLY | ruling, checks | F10 |
| M | PARTLY | ruling | F13 |
| N, O, P, W | FIXED | ruling | |
| Q | PARTLY | checks | F6, F8 |
| R | FIXED | checks | caveats folded into F7/F8 |
| S | PARTLY | checks | F6, F7 |
| T | FIXED | checks | the card's driver loop is F16(e) |
| U | PARTLY | checks | F12 |
| V | FIXED | checks | |
| X | PREMISE-6 FIXED; SLOTS-10 PARTLY (F17); EVIDENCE-8 FIXED; EVIDENCE-9 FIXED | premise, ruling, checks | |

## Findings, consolidated, with PROPOSED dispositions

### F1. `kit_pres_landmark` answers the LANDMARK, but `pres_layout_check` needs the HEAD. "Same answer, so byte-identical" is false, and LC-0 would fail `mf_define` (PREMISE-1, FIXIND-1) — design (LC-0 build-breaker) — **FIX-NOW**

Verified by the coordinator:
- compose.c:724-764 computes `head` as the verified non-run entry with `order == 0`, for EVERY handoff and whether or
  not a run is tested. It then requires `preds[0]` to be that entry's byte (with the span's own need under `trun`).
- Witness `a.*z`:
  - trace: `chosen=precheck` (ON_MISS), FD pred=0 `link=v1p0m1o0`;
  - rev 1's rule (lines 320-325) gives -1, so `head = -1`;
  - the refusal at :735 fires ("no run is tested and a member is verified, yet no presence link is the HEAD").
- Witness `[a-c]z.{0,3}done`:
  - trace: `chosen=precheck_assign` (ASSIGN), pred 0 the LEAD `v1p0m1o0`, pred 5 the run `v1p0m0o1`;
  - the rule gives the RUN entry, `span_byte` reads its zeroed `term[0]`, and :742 refuses.
- `z\w*done` (lead + run, ON_MISS) refuses at :747.
- Result: LC-0's byte-identity gate goes red on a large share of PRE sites.

Fix:
- Two accessors.
- `kit_pres_head` is today's loop, for any handoff. It is read by `pres_layout_check` and mirrored by pcrec's
  `req_pres_head`.
- `kit_pres_landmark` is defined on it: FUNC at `ret_pred` gives the run; a byte part 0 at `ret_pred` gives
  `kit_pres_head`; anything else gives -1.
- Line 355's step 3 reads the head accessor.
- Line 680's note to main says which question `req_pres_head` mirrors.

### F2. The relaxed `pres_run_check` keeps its `len` rule over the WIDENED span. The run's 2-position floor is lost, the cap becomes w + L, and two "NEW" run refusals already exist (PREMISE-3, FIXIND-4) — design (seam refusal hole) — **FIX-NOW**

Verified at compose.c:604-618:
- `w->len < 2 || w->len > MF_WSPAN_POS` reads w + L once widened. So `start` -1 `len` 2 (L = 1) and `start` -2
  `len` 2 (L = 0) pass.
- With L = 0, the by-value own view advances `set` past the host's `len`-entry storage.
- :610 (core covers every position) and :612-618 (an empty set or a `table_ref`, at every index) already exist for the
  run.

Fix:
- LC-1a states the run's own length L = `len - w` in 2..MF_WSPAN_POS, and `len <= MF_WSPAN_POS` or a context cut (a
  pcrec rule for unit 4).
- The refusal list separates kept-with-new-domain checks from new ones.
- The refusal witnesses are L = 0 and L = 1 at w = 1 and w = 2.

### F3. `pc`'s decision has storage only under PC1, but `kit_pc_close` must print the landmark's PC2 decision made earlier in `precheck_define`/`fn_define` (FIXIND-3) — maintenance/trace — **FIX-NOW** (text)

- Verified: kit.h `site_rec` (:255-291) has `fn_pick` and no decision, reason, body row or rung count.
- `nr` (the rung count) is local to `fn_define` (ofsskip.c:814).
- For the subject's own example (`(?<=foo)(?i)bar` at x86-64), the close would re-ask with `pc_in`'s "none" body and
  rungs. That gives `why=body`, not `why=rung`, so the layer report's `why=rung` population (U-c's input) undercounts,
  and `pc` is asked twice.

Fix:
- A small by-value `site_rec.pc` on EVERY landmark site, holding: decided, row, why, render, body, rungs, checked.
- The PC1-only pointer to the copied sets stays.
- The close asks only where `decided` is 0.
- Name it as `fn_pick`'s sibling.

### F4. PC1's `[FLD_floor] = 0` can never decline; the real guard is the KEPT render-row and BODY-row cells, and the reword list misses two sentences (PREMISE-4) — design (one home) + doc — **FIX-NOW** (text)

- Verified: precheck.c:457 (both precheck rows) and ofsskip.c:1106 (FN_BODY_SERVES) already hold `[FLD_floor] = 0`.
- `select_arm` checks these at define, before `row->define`. So a stated floor reaches `pc` only as
  `render=generic`, and PC1's own cell is dead.

Fix:
- Say the floor decline is held by those kept cells.
- Reword them to "nothing below 0 / no stated floor".
- Drop PC1's duplicate cell, or keep it as a belt with no claim that it declines.
- Fix the citations:
  - "ofsskip.c's header sentence" quotes :90 (`ofs_fn_applies`'s comment); the header's own sentence is :47.
  - :1106 is unlisted.
  - The full list is precheck.c:457 and ofsskip.c:47, :90, :1106.

### F5. TEXT FACTS argues "may begin" stays true, but the exact and masked run branches print "begins ... one compare of the whole run per hit" (PREMISE-2) — doc / abi accounting (D76/D94/D207) — **FIX-NOW** (text)

- Verified: `(?<=item )done` at `-fcomments` prints "... at which the 4-byte run every match contains begins inside
  [pos, n) ... one compare of the whole run per hit".
- Under PC1, on "xdone item done" the function returns 11, while the run's bytes begin at 1.

Fix: either argue the claim against the "begins" and per-hit sentences as they read, or rule both an explicit
completeness gap. Otherwise own the reword and its abi step, and say which unit carries it.

### F6. The G2 oracle's comparison is not stated as EXACT. Today's family check is one-sided, and under it `chain-short`, `skip-inner`, `never-pc1` and the untraced half of `trace-lies` stay GREEN. An exact oracle at a run landmark needs the reply's verified extent (CHECKS-1, CHECKS-2) — design (check adequacy) — **FIX-NOW**

- Verified: g2_pres_run.c `pres_check` (:650-672) checks only `out >= floor && out <= want`.
- The checks lens's kit-level direct-call harness ran 2,496,457 calls per build: `short` 62,962 exact / 0 one-sided,
  `skipinner` 62,954 / 0, unspliced 462,496 / 0; `origin` is red both ways.
- Matcher-level drills vs libpcre2 are GREEN for all of them, as expected for a filter: the DFA re-verifies.

Fix:
- State EQUALITY (out == the oracle's c; NOMATCH iff the oracle's NOMATCH) as a NEW check, not `pres_check`.
- Name the one kit reply the run-landmark oracle may read (the verified extent, FAM-2's practice, controlled by C2),
  and say why it is independent of the context decision. Or restrict exact run checks to whole-extent sites with a
  counted floor.

### F7. No generated site reaches the MEMBER landmark, and no axis names the FUNC's BODY row: `fn-every-pos` is admitted by P4 but reached by nothing (CHECKS-3, SOUND-1) — design (reach, K35/[MECH-REACH]) — **FIX-NOW** (text)

- Verified: g2_pres_gen.c sets `ret_pred` only on the run part (:895-899, :986-987). So `byte_landmark` never holds in
  the family, and `precheck_assign_byte` is never chosen.
- That leaves five member rows (`bound-member-only`, `floor-lo`, `wrong-entry` at a member, `pick-leak`,
  `loop-under-deny`) and the member arms of Q and R with no reachable site.
- Sound searched 30 patterns: fn-memchr (k = 0 and k >= 1) and fn-pair were reached; fn-every-pos by none.

Fix:
- A new generator layout: ASSIGN, `ret_pred` 0 on the head byte, with the run absent or untested. Give it its own reach
  counter and floor, and do not disturb today's hash-pinned site stream (run_g2_pres.sh :193-195).
- The BODY row is an axis with a per-row reach floor. Otherwise P4 drops `fn-every-pos` (PC2 `why=body`) until a site
  reaches it.

### F8. THE EXPECTED CHOICE's inputs omit `on_miss_leaves` (and the precheck rows' other declining cells), so G2's existing GENERIC pass would be mis-predicted PC1 (CHECKS-4) — design (control independence) — **FIX-NOW** (XS)

- Verified: precheck.c:442 `[FLD_on_miss_leaves] = CM(YES)` on every precheck row.
- G2's generic pass (`on_miss_leaves` 0, FLOOR_GENERIC 318) is exactly the population where P3 fails.

Fix:
- The derivation names the stated facts that decide the render row: handoff, `on_miss_leaves`, the deny set and the
  declining cells.
- The PC2 identity gate adds "generic by `on_miss_leaves` 0" as a cause.

### F9. The named producers for the PCTX join and for the U-b and LC-2 triggers are not in the record named (FIXIND-2) — design (r251 I) — **FIX-NOW** (text)

Verified:
- memfn_sites.c `pres_record` (:823-837) prints ONE line per defined site, keyed by DelegSite id. It has no entry
  index, no handle and no sets.
- It is called only after `mf_define` succeeds (:951).
- A site whose PRE admission DECLINED returns before any define (emit_dfa.c:1703-1709). So U-b's population has no
  MFPRES line, and LC-2 needs sets that MFPRES does not carry.

Fix:
- Join PCTX to FD on (art, site, entry), and PCTX to MFPRES per site only (or ask main for an entry column at unit 4).
- U-b and LC-2 read pcrec's LC fact row (`--emit-facts`), joined with `<PREFIX>_REQ_WHY`. Whether that row is written
  where the admission declines is for unit 4 to state.

### F10. The enumerating checks: (d) is silent too, a fifth enumeration is unnamed, and `pc` fires register row 46 (CHECKS-5, RULING-5, RULING-6) — maintenance — **FIX-NOW** (text)

- (a) The REACH walk is gate.c `reach_print`'s hand chain of four `*_row_contract`s (:907-913). rows_check.py only
  reads its output. Tables walked by `kit_walk` outside that chain already exist. So a `pc` table missing from both
  passes silently. List (d) with (c) as silent, and name gate.c as its home.
- (b) scripts/emit_sweep.py `IDENT_MEMFN` (:4038) is a hand list feeding the record-first identity arms. It is
  verified: no check ties it to `--list-axes`, and `run-verify-wide` (inert, like `pres-ctx` at LC-1b) is in it.
  Add (e) at LC-1b (silent if missed). From unit 4 on, the `memfn-pres-ctx` arm is the CORPUS check of "denied =
  today's bytes", so line 604's "emit_sweep cannot see it" holds only before unit 4.
- (c) architecture.md register row 46 ([ARV-8-REACH-TABLES]: "the next new declared table") FIRES on `pc`. It is
  verified at :658. Take it or answer it, as rev 1 does for row 47 and D198. gate.c is outside the maps Q-7's premise
  relies on.

### F11. The spec-hunk owner/commit text contradicts itself and departs from the K ruling's letter without saying so; ¶11 has three falsified clauses (RULING-4) — doc (contract, D80) — **FIX-NOW** (XS)

- Lines 544-545 say "main lands it with unit 4's commit". Lines 554-558 say the row hunks "land in LC-1b's commit".
- On the merits LC-1b is right by D80: the row becomes an accepted option and a `--list-axes` row there, with the
  `run-verify-wide` precedent. So the design states that reading, flags it for the kit manager to confirm, and deletes
  the contrary clause.
- §2.43¶3c's "new scalar row named" half is a row hunk (LC-1b), not unit 4's.
- Verified at match_api.md:2573-2577: ¶11 also says "(where that is the whole run, `c` is the least occurrence)" and
  "or `n` when there is no candidate, and then no occurrence". Both are false under PC1. Name all three clauses.

### F12. G2 goal covers 8 of C-b1's 12 stated patterns; the five K>0 handoffs (both RUN-site cells among them) and the control are neither measured nor excluded (CHECKS-6) — doc/design — **FIX-NOW** (XS)

- The run landmark render has no goal reading.

Fix: cover all 12 with their census ratios, or exclude each with a reason (e.g. the control is PC2 by P4 at
`-fmemfn-simd`).

### F13. The Owed rewording list misses memfn/docs/responses.md:12-13: "the abi event it rode (pcrec abi N -> N+1)" (RULING-7) — maintenance/doc — **FIX-NOW** (XS)

- Verified. It is the template R-55's own `done:` will follow, and R-55 rides no pcrec abi event.
- Fix: add it, and widen the stated grep to `memfn/` with the history exclusions named.
- The kit owns the file.

### F14. SIBLING OF A FAMILY: `set_at`'s signed-offset spelling is the third writer beside generic.c `at` and window_text.c `wf_at` (FIXIND-5) — maintenance — **FIX-NOW** (XS, text)

- Name the family.
- Spell `set_at`'s index through `wf_at` (already non-static), or promote one helper.
- Byte identity holds either way.

### F15. Q-7's structure: the move is a byte-identical three-line edit; the deferral's trigger has no record home; the family omits window_text.c's three-way guard (FIXIND-7) — maintenance — **DOC**

- Say plainly that the deferral rests on the site-map procedure alone.
- Name the record the deferral lands in (an architecture.md register row; the ruling lens concurs).
- Name `wf_pos_test`'s floor half (window_text.c:155-158) as a member or a non-member.

### F16. Smaller items — **DOC** unless marked

- (a) SOUND-2: the helper signatures differ between "The readers raised" and "The render": `kit_back_bound(kb, cand,
  d, fl)` vs `(cand, w)`; `set_at` 5 args vs 4; `kit_ctx_chain` 4 vs 3. Fix: one signature each, and state "fl =
  none" at the chain. **FIX-NOW (XS)**.
- (b) RULING-8: Q-6 is ruled by D212 ("A union (hull) position ... crosses marked NOT exact") and R-55 Asked (1). By
  the Q-5 precedent it becomes a "ruled" line. The header (line 750) omits Q-7.
- (c) FIXIND-6 (SUSPECTED, not verified): a WINDOW site's host `pred` is checked by window_check.c `wf_old_fields`,
  not by `pres_span0_clear`. So "`ctx_exact` must be 0 on every non-pspans predicate" needs a third clear site, or a
  narrower "every". The same gap exists today for `omin`/`member_order`.
- (d) The by-value view's callers hold a local plus `&v`, not just `->` to `.` (premise E note, fixind). Cosmetic.
- (e) CHECKS-7 (SUSPECTED): the card's `dins_hit` folds the per-call cost of every rejected hit into the check's cost.
  Name the card's driver loop, and count per-call instructions separately.

### Owner-question findings (main rules Q-1..Q-7 after this round; these are recommendations on their merits)

#### F17. D198's revisit trigger is self-answered on a misreading: the owner's N is a FILTER-extent judgement in his words (RULING-1) — design/doc — **FIX-NOW** (XS)

- D198 (a) and (d) are verified by the ruling lens word for word: "the hull positions can be used to extend a short
  span and get something to filter candidates".
- "Off the cover path UNTIL a reader offers the kit exact plus hull positions" is conditional on exactly this event.
- The outcome (check every stated position; dropping hull past N is a narrowing, so the owner first) is consistent with
  D212. The reason and the venue are not.

Fix: the trigger FIRES. List it as an open question for main/the owner, with the card's per-position bits and
hold-rate columns as its data. Do not mark it "ANSWERED".

#### F18. Q-4: main's quoted lean has no record, and the recommendation does not face the ruled lean's "Every other lever is test-only (D195)" (RULING-2) — design (owner-facing) — **FIX-NOW** (S, text)

Fix:
- Drop or source the quote.
- Quote the ruled lean's test-only clause, and the arch question's "a kit-side turn-off is also a pcrec.h bit".
- State both readings and what each commits. The caller-facing row at LC-1b. Or a test-only lever, which needs
  ARV-10's channel first, which [KIT-DENY-CLASS]'s status says is "the lever channel, not an options row".
- Make Q-2 and Q-3 conditional on Q-4.
- Blast radius: THE DENY bullet, and checks (a)-(c) (a test-only lever is not a `--list-axes` row).

#### F19. Q-2 recommends re-wording row 47's trigger so that this event no longer fires it; the record's practice is to ANSWER a fired trigger and keep it (RULING-3) — design — **FIX-NOW** (XS)

- "The next MF_SITE_ABI layout event" is a batching trigger. ARV-10 is itself an MF_SITE_ABI event, and kit RM-1's
  step is next.
- The precedent: [FLAG-DEMOTE]'s firing was answered, not re-worded.

Fix: "fires at LC-1a; recommended: answered, not bundled (reason (5)); trigger kept". Make it conditional on Q-4.

Q-1: HELD on its merits (ruling). Q-3: held as a reading, conditional on Q-4 (F18). Q-7: HELD on its merits, but its
premise "needs only mapped sites" is false as stated, because of gate.c (F10(c)). It should be recorded as a register
row (F15).

## PROBED-AND-HELD (union, with counts)

Soundness (sound): rev 1's text was spliced literally; splice.py was diffed against rev 1 first and no divergence
needed a new splice.
- Member landmark: 14 patterns, entry + re-entry, about 2,250-3,600 runs each.
- Run landmark: 16 patterns over fn-memchr (k = 0 and k >= 1, including a 17-position run at offset 8) and fn-pair.
- `-fmemfn-simd=x86-64` under Rosetta: 5 no-rung sites spliced PC1, and 3 rung sites (vrun@w16, PC2).
- Result: 0 diffs, 0 faults. Guard pages on both sides. w 1..8; subject length 0..65; START 0..n.
- Reach controls: nobound faults (M1 62, P1 9, P7 26, x86 XR1 8); off1 diffs (P1 4, P4 12); floorlo diffs (M1 9; min
  "cAabcz" START 3). So the reads below `lo` are REQUIRED.
- Held by reading: the resume at c + 1 in every body; the upper guard precedes the chain; cand is the entry's position
  0 even where the derived part drops leading positions; `landmark()` has no non-memchr branch.

Premise (premise, fixind): every command rev 1 prints reproduces at the review tree:
- `kit_pres_run_span` with 4 callers;
- the 10-read command;
- precheck.c `term[0]` at 55/61/63/124/273;
- gate.c:316;
- the `verify_chain` callers;
- MF_SITE_ABI 30 on 2 branches; MF_MAX_BACK 8, MF_MAX_TERM 32, MF_CLASS_V 11; abi 116;
- 15 deny rows; window_check.c:61;
- the bound-writer grep;
- the Owed grep;
- PREMISE TEST 2 and the SIMD fact.

Both landmark paths were traced (writer, term source, render, gate cells). The kept predicates were checked by name
grep: every hit reads `preds`, the derived part or the head byte, never a context. `fn_define`'s order holds: BODY,
PREFIX and rungs before `body->render`. `site_rec` regrowth keeps an arena pointer valid. `r->cls` is written before
`row->define`. Only the precheck caller of `fn_define` can carry a landmark.

Checks (checks):
- Layouts U/L/A are reused as stated.
- RED as stated: no-bound and bound-at-one-site (L faults); off-by-one; origin-scan; floor-lo; floor-run; rest-leak;
  deny-ignored.
- `pick-leak` is detected more strongly than stated: `pres_layout_check` refuses at define.
- `run-view` reds on any widened run (the firewall).
- `rung-checked` is reached by the assertion plus per-level identity.
- `loop-under-deny` is reached only by the identity gate, as the design says.
- Enumerating checks (a) and (b) exist and go red; (c) is silent, as the design says.
- The firewall control is independent.
- The G2 goal ratios for K3 match flipcen.
- Bits match flipcen :58-59.

Rulings (ruling): 17 owner and record quotes held word for word (1 unsourced, F18). Pairs that held:
- D212 FILTER vs the firewall;
- D212 hull mark vs `ctx_exact`;
- `flip-recovery-bar` vs "no narrowing";
- `flip-build-go` scope;
- D211 DIS-5 vs two MF_SITE_ABI events;
- D207 vs "NOT a pcrec abi event" / (B) re-pin;
- D80 vs the row hunk at LC-1b (on the merits);
- D147 add. 9;
- D168 cells;
- D186/D210 vs P4;
- registry §6¶7 vs a row born inert (`run-verify-wide`);
- [KIT-DENY-CLASS] correctly raised.

Kit manager's five r251 points: accepted (held), W (held), N (held), M (PARTLY, F13), K (PARTLY, F11).

Compile budget used: sound about 160/450, checks 22/150, premise 21/80, fixind about 21/80, ruling 0/40.

## By-id completeness

| id | disposition | consolidated as |
|---|---|---|
| PREMISE-1, FIXIND-1 | FIX-NOW | F1 |
| PREMISE-3, FIXIND-4 | FIX-NOW | F2 |
| FIXIND-3 | FIX-NOW | F3 |
| PREMISE-4 | FIX-NOW | F4 |
| PREMISE-2 | FIX-NOW | F5 |
| CHECKS-1, CHECKS-2 | FIX-NOW | F6 |
| CHECKS-3, SOUND-1 | FIX-NOW | F7 |
| CHECKS-4 | FIX-NOW | F8 |
| FIXIND-2 | FIX-NOW | F9 |
| CHECKS-5, RULING-5, RULING-6 | FIX-NOW | F10 |
| RULING-4 | FIX-NOW | F11 |
| CHECKS-6 | FIX-NOW | F12 |
| RULING-7 | FIX-NOW | F13 |
| FIXIND-5 | FIX-NOW | F14 |
| FIXIND-7 | DOC | F15 |
| SOUND-2 | FIX-NOW | F16(a) |
| RULING-8 | DOC | F16(b) |
| FIXIND-6 | DOC (SUSPECTED) | F16(c) |
| CHECKS-7 | DOC (SUSPECTED) | F16(e) |
| RULING-1 | FIX-NOW | F17 |
| RULING-2 | FIX-NOW | F18 |
| RULING-3 | FIX-NOW | F19 |

Verification: inline by the coordinator (§6.2's allowance). Every CONFIRMED finding is a code or record quote or a
one-call trace, and the calls are in .coord/v.
- Re-quoted: compose.c:724-764 and :600-618; g2_pres_run.c:650-672; g2_pres_gen.c:893-900 and :984-988; precheck.c
  :438-460; ofsskip.c :47/:90/:1106; memfn_sites.c :823-837/:951; emit_dfa.c :1703-1709; kit.h site_rec;
  emit_sweep.py :4038 and :4170; architecture.md :658; responses.md :12-13; match_api.md :2570-2578.
- Re-run: the trace compiler on `a.*z` (precheck, ON_MISS), `[a-c]z.{0,3}done` (precheck_assign, lead + run) and
  `z\w*done` (precheck, ON_MISS, lead + run); `-fcomments` on `(?<=item )done` ("begins").
- The `not a public flag` git grep: one hit, a critic text.
- CHECKS-1's numbers come from the checks lens's own harness (checks/tools/kexact.c). They were not re-run, but the
  one-sided form is confirmed by the quote.
- Not verified: FIXIND-6 (SUSPECTED; text fix) and CHECKS-7 (SUSPECTED; information-only card).

Contradicting statuses: I was FIXED (checks) vs PARTLY (fixind). It is resolved to PARTLY on fixind's code claims,
which were verified.

## Lessons for the guide (proposed)

1. A fix that introduces an ACCESSOR and substitutes it into an existing reader under a byte-identity claim: the
   fix-induced brief asks for the substituted reader's question to be stated in one line next to the accessor's, then
   run over the reader's whole population (all handoffs, all layouts). Here two lenses found F1 independently. One line
   would have aimed it, and a trace over ON_MISS sites settles it in one compile.
2. Check adequacy for a FILTER (reject-only) design: COMMON states that every under-checking plant returns a superset
   that the end-to-end oracle cannot see (the DFA re-verifies), so the design's checker must be an EXACT kit-level
   comparison. The checks lens should name the existing family check's direction (one-sided vs exact) first. Here
   CHECKS-1's kit-level harness made 4 rows' greenness concrete in minutes, while matcher drills were uniformly green.

## Manager's ruling (kit manager, 2026-12-19)

- **Verdict: NOT READY; one more text revision (rev 2).** No answer-level defect: the rev 1 splice held over ~70k find-all runs (member, run, x86-64 SIMD sites), and the reach controls went red.
- **Every proposed disposition is ACCEPTED as drafted.**
  - FIX-NOW: F1-F14, F16(a), F17, F18, F19. DOC: F15 and F16(b)-(e).
  - F1: two accessors (`kit_pres_head` = today's loop, `kit_pres_landmark` defined on it), with witnesses `a.*z`, `[a-c]z.{0,3}done`, `z\w*done` in LC-0's identity gate.
  - F16(b): Q-6 becomes a "ruled" line (D212, R-55 Asked (1)).
  - F18: main's Q-4 lean is SOURCED, not dropped. It is main's message to the kit, 2026-12-19, recorded in the kit journal the same day and in main's own record when main rules. Rev 2 states both readings (caller-facing row vs test-only lever, D195) and makes Q-2/Q-3 conditional on Q-4.
  - F19: the trigger FIRES at LC-1a and is answered, not re-worded.
  - F15: Q-7's deferral is proposed as an architecture.md register row (main's file; text in the design for main to file).
- **Next:** the fix lane landctx3 (opus, fresh) writes rev 2. Then a SIZED re-check (2 critics: premise/fix-induced on F1-F5 and F14, checks on F6-F8 and F10), number from main.
- **Process changes ACCEPTED:** lesson 1 (accessor substitution under a byte-identity claim) into pcrec-critic SKILL.md and critics.md; lesson 2 (a filter design's checker must be an EXACT kit-level comparison) into critics.md.
