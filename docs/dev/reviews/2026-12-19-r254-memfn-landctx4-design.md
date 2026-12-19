# r254 memfn-landctx4-design (DESIGN mode, SIZED ONE-CRITIC RE-CHECK) — DRAFT with PROPOSED dispositions

Coordinator: crit-memfn-landctx4-design (opus). Launcher: the memfn KIT manager (rules this draft). Date 2026-12-19.

## Subject

- docs/design/memfn/landctx_design.md, PROPOSED rev 3, commit 81d4bbb50 (branch lane/memfn-landctx, head d0272ce84 =
  the lane report on top, denied). It fixes review r253 (rev 2 at 1e27bbf70). The kit's design for R-55: a reject-only
  LEFT CONTEXT check on PRE presence entries ([FLIP-LOSSES] unit 3).
- The critic got the rev 2 -> rev 3 diff as a file (R/subject/rev2_to_rev3.diff) and the r251-r253 drafts with their
  rulings.
- BUILD tree: main 6c2473822. The subject branch has no code change against it (`git diff --stat 6c2473822
  lane/memfn-landctx -- src cli lib memfn/src tests` prints nothing). The review worktree was built once with gcc-16
  (rc 0). r253's run kit was reused and repointed; sanity: R1 `(?<=item )done` splice drill 2226 runs, 0 diffs; rev 3's
  PREMISE TEST 4 command reproduces (comment line 183, `rx_reqrun__body` 189, `rx_reqrun` 203).
- NEW at setup (§3, a design's PROTOTYPE built from its text): the coordinator built rev 3's THE FUNC DEFINE'S TWO
  HALVES at LC-0 (no `ask`) in a `git archive` copy (kit/proto/apply_split.py: `fn_plan` in kit.h with a forward
  `struct fn_row`, `ofs_fn_decide`/`ofs_fn_render`, `fn_define` = decide + render, `precheck_define` = decide;
  `run_comment`; render), and the plant `pctx-split-order` (decide; render; `run_comment`). Both compile warning-free.
- COORDINATOR'S OWN SWEEPS (emit_sweep, T = the review tree's pcrec as reference, PCREC_BOXLOCK=0, Mac suite lock held):
  - T vs split, plain byte (c-default, c-vm, emit-ir, composition): **0 movers, 0 asymmetric**, 8,091 argv rows
    (7,421 both-ok) + 489 composition files. rc 0.
  - T vs split, `-fcomments` byte (c-default, c-vm, composition): **0 movers**. rc 0.
  - T vs split, `-fcomments -e utf8`: **0 movers**. rc 0.
  - T vs split, `-fcomments -fmemfn-simd=x86-64` (c-default, c-vm): **0 movers, 0 asymmetric**. rc 0.
  - T vs plant `pctx-split-order`, `-fcomments` byte: **RED** (rc 1), 2,136 movers on c-default and 771 on c-vm (2,908 mover lines). The plant can fail on the corpus, as rev 3 says.
- Rulings frozen at 6c2473822 (decisions.md, plan.md, requests.md, responses.md, dev_journal.md), identical at the
  subject commit. FREEZE DRIFT: none in code or rulings; origin/main has ea27ee01c (one dev_journal line, no code, no
  ruling), present before the round began. Re-checked at hand-back: main, origin/main and the subject branch unchanged; no code or ruling file moved.
- FREEZE NOTES: the kit manager's r253 rulings are recorded at the end of the r253 draft on the subject branch
  (docs/dev/reviews/2026-12-19-r253-memfn-landctx3-design.md, "Manager's ruling"). Rev 3 cites them faithfully
  (PFX-1 shape (i), CHECKS-2 G2SITE join with no reply field, F11 RULED line).

## Verdict (proposed)

**READY WITH LISTED TEXT FIXES — for the LC-0 build go. LC-1b's G2 check plumbing needs the same text fixes before
ITS build starts; none needs another critic round.**

- PFX-1's split holds. The critic traced every sink, every caller of `fn_define`, every state the decide half writes
  and every reader. The coordinator's prototype of the text is byte-identical to T over the whole corpus, plain and
  `-fcomments`, byte and utf8, and the `-fcomments -fmemfn-simd=x86-64` arm. `pctx-split-order` can fail (`-fcomments` arm only, as rev 3
  says).
- What is missing is all text, and none is answer-level for pcrec:
  - LC-0 moves the anchor line of three mech sabotage rows (S691, S692, S695) and does not name them (FIXIND-4).
  - The G2SITE join that CHECKS-2 rests on attributes by BLOCK, and the comments-open render (CHECKS-3) adds defines to
    the same stream; rev 3 states no separator (FIXIND-1). It also does not run on the lever and deny passes, while
    rev 3 says "per target and level" and holds EXACT "in EVERY pass" with a rung column read from it (FIXIND-2).
  - THE COMMENTS-OPEN RENDER works only in a FRESH art per extra define; the text does not say so, and the obvious
    reading refuses every answer art (FIXIND-3).
  - `pctx-comment-before-decide` depends on an unstated `row` encoding (FIXIND-5, SUSPECTED).
- These are answer-level for the CHECKS (a wrong rung column picks the wrong reading for THE EXACT CHECK), so each must
  be in rev 3.1's text before LC-1b's build go. They do not touch LC-0, except FIXIND-4.

## Lenses as run

| lens | model | one question | why chosen |
|---|---|---|---|
| fix-induced (fixind) | opus | for PFX-1, CHECKS-2 and CHECKS-3, does what each fix ADDS (split, call order, record, join, second render, sink, plants, floors) hold when traced in today's code, and can each check it adds fail? Sub-parts: (a) PFX-1 emission order per sink, every state the decide half writes and its readers, every caller by grep, `fn_plan`, the plants; (b) the G2SITE join's records and reach, the second define's effect on the art | launcher's staffing (one opus critic, the fix-induced lens); §4 RE-CHECK row; r253 lesson 1 (emission order of every writer on the sink) and lesson 2 (comment gate as a reach precondition) built into the brief |

Not staffed: a second critic. Setup found no fix the one lens could not reach: the remaining r253 ids are quote/grep
items (coordinator, below), and the split's corpus identity was the coordinator's own job (prototype + sweeps), which
freed the critic from re-proving identity (§3, DUAL identity sweep precedent r232).

Critic: launched 17:18, complete ~17:27 (file complete, CRITIC COMPLETE, lanecheck run; final reply undelivered, as
expected for a nested agent). Compile use: about 9 pcrec compiles + 6 gcc builds of 300.

## Status of r253 findings

| r253 | status | by | note |
|---|---|---|---|
| PFX-1 | PARTLY | fixind + coordinator sweeps | split holds: decide writes no sink byte (`o` read for `brackets` only; the PREFIX fit test renders into its own counting sink), `run_comment` reads no decide state, MFTRACE order unchanged, callers complete (precheck.c:274, ofsskip.c:962, window_find.c:289 + window_ren.c:210's row pointer, wrappers :781/:787), `fn_plan` needs only a forward `struct fn_row` in kit.h, lifetimes valid across `run_comment`; corpus identity 0 movers. Open: FIXIND-4 (mech anchors), FIXIND-5 (plant encoding) |
| PFX-2 | FIXED | coordinator | THE ASK POPULATION stated (rev 3 "THE ASK POPULATION": `kit_pres_landmark >= 0` AND w >= 1); P1 is the asker's precondition; step 5 and `pctx-pc-reask` re-worded; no stale "once per site with a landmark" left (grep: only l.626's new wording); `pctx-ask-everywhere` added |
| PFX-3 | FIXED | coordinator | granularity FUNCTION stated; S24 quoted exactly at T ("named, not edited: the kit's sites, D146"); 17 + 10 + 15 = 42, 38 distinct (4 recurrences) recounted; recommendation re-sized to an S24 addendum. Note: the LC-0 list will need the three mech rows of FIXIND-4 if the addendum lists checks |
| PFX-4 | FIXED | coordinator | `wf_at` at window.h:474/:489; ofsskip.c:61 and generic.c:40 include kit.h only; window.h:66 includes kit.h, so moving the two lines keeps window_*.c seeing it; verify_chain's table branch and RUN branch dispositions stated |
| PFX-5 | FIXED | coordinator | membership family named: leaf `kit_set_test` (generic.c:106), choosers `wf_member`->`wf_member_of` (window_text.c:105/:87), generic.c `member_test` (:133), verify_chain; why not `wf_member` (needs a `wf_rc` plan) stated; register row text extended |
| PFX-6 | FIXED | coordinator | one signature each (l.542, 547, 578); every call (l.579-580, 819-822, 842) matches it, `kb` temporaries stated |
| PFX-7 | FIXED | coordinator | memfn.h:665-666 quoted; w + L <= 40; no cut asked of unit 4 (Units row and "Notes to main" both say so); `mf_run_reply` re-wording in LC-1a's hunk |
| PFX-8 | FIXED | coordinator | (a) FN_BODY's cell read inside the decide half; (b) window_text.c:158/:160 (grep confirms); (c) finder.c:880 quoted; (d) scan-less branch PC1 clause written |
| CHECKS-1 | FIXED | coordinator | third reply (verified member set, `c.pres[i].verify`, `mem[]` g2_pres_gen.c:626) and the "PROVIDED every verified member ... occurs in `[lo, n)`" clause in THE ORACLE and THE ASSIGN SEMANTICS; `pctx-rest-leak` re-tied |
| CHECKS-2 | PARTLY | fixind | the named records exist with the fields read (`END table=arms phase=define chosen=precheck_assign_byte`, BODY then PREFIX `END table=fn`; slots told apart by order, no slot field); but the block join absorbs the extra defines (FIXIND-1) and does not run on lever/deny passes (FIXIND-2) |
| CHECKS-3 | PARTLY | fixind | feasible, all five `run_comment` branches drawn (1,068 texts over 3 targets); but only in a fresh art per extra define, unstated (FIXIND-3), and its records collide with the join (FIXIND-1); `pctx-cmt-closed` fails only if the reach count classifies the branch FROM THE TEXT, which rev 3's wording supports |
| CHECKS-4 | FIXED | coordinator | (f) added: d27_frame.c:303/:459-463/:1486-1487, Makefile:485; run_presence.sh:195's three-deny list DECIDED (joins at unit 4) |
| CHECKS-5 | PARTLY | coordinator (from FIXIND-1/-2) | the text now derives the rung at every pass from the RUNG reply and withdraws rev 2's sentence; `pctx-rung-by-target` added. But the RUNG reply is the G2SITE join's PREFIX record, so it inherits FIXIND-1 (wrong block) and FIXIND-2 (no join on lever passes). Closed by their fixes; no separate finding |
| CHECKS-6 | FIXED | coordinator | "16 patterns; LC stated on 14, B1 on 11" (r253's verified sentence), 14 - 11 = 3 gap patterns |
| CHECKS-7 | FIXED | coordinator | gate.c:911-913 hand chain; 5 after LC-1b; the four `kit_walk` window tables confirmed (window_stop/frame/margin/span.c); TAKEN condition (i)-(iii) stated; main rules Q-9 |
| CHECKS-8 | FIXED | coordinator | `why=body` cause added with witnesses; g2_pres_gen.c:607 the only `mf_lever` (`run-tie-left`); `mfind_holds` ofsskip.c:453/:487; UNREACHED fallback stated |
| r253 F11 reading | FIXED | coordinator | FLAGGED bullet now a RULED line, wording matches the ruling |

## Findings, with PROPOSED dispositions

All five are fixind's. The coordinator re-checked the code citations inline (no verifier agent; every CONFIRMED item is
a quote, a grep or a one-probe claim): tests/mech/sabotages/S691:25, S692:22, S695:25 carry the split line as
SAB_BEFORE (S728's anchor survives); run_g2_pres.sh:551-554 (`d3_pass` passes LEVER 0, DENY 0) and :998 (`if [ "$lev"
= 0 ]`); run_part_census.py `blocks()` (a block is every line since the previous G2SITE); compose.c:1502 (`mf_art_end:
handle %u defined, never used`).

### FIXIND-1. The G2SITE join attributes by BLOCK; THE COMMENTS-OPEN RENDER adds two defines per widened run-landmark site to the same stream — design (check correctness, answer-level for the checks) — **FIX-NOW** (S, text)
- A block is every trace line since the previous `G2SITE` line (run_part_census.py `blocks()`). G2SITE prints right
  after the answer define, BEFORE its uses (g2_pres_gen.c:997-1006). So site N's use records already sit in block N+1,
  and blocks already carry other arts' define records (the F14 controls).
- Measured at T (trace generator, generic, 400 + 300 wide): 558 blocks with (1 `run_part_terms`, 2 fn ENDs, 2 arms
  ENDs), 18 with (0, 0, 1).
- Each extra define (the comments-open render, its twin) writes one `run_part_terms`, BODY and PREFIX `END table=fn`
  (and from LC-1b `table=pc` and PCTX). Wherever they go, the BODY counter counts 3 per site or credits the next site,
  the rung column has 3 candidates or the wrong site's, and D3's RECORDS check (`len(recs) != 1`) goes red.
- Proposed: key the join on the answer define's art (`G2SITE id=N art=<id>`, count only that art's records), or run
  the extra defines after a distinct marker the parsers skip. State it in both sections; keep D3's RECORDS over the
  answer define only.

### FIXIND-2. The join does not run "per target and level": `d3_pass` runs on the lever-0 pass of each target and the generic pass only — design (check reach, answer-level for the checks) — **FIX-NOW** (S, text; S build at LC-1b)
- run_g2_pres.sh:551-554 passes LEVER 0 and DENY 0 to the trace generator; :998 calls it only `if [ "$lev" = 0 ]`;
  the deny pass (:1085) never calls it. "level" in that loop is the `run-tie-left` LEVER, not a SIMD level.
- Rev 3 says the join runs "per target and level" and holds THE EXACT CHECK "in EVERY pass", reading the rung
  column from the join. On a lever pass the lever moves the run decision's tie, so it may move the BODY row and the
  rung; lev 0's column is not evidence there.
- Proposed: extend `d3_pass` to the lever (and a `no-pres-ctx` deny) pass in LC-1b's build item, or restrict the
  rung-dependent reading to the joined passes and name the lever pass's rung source. Correct the "per target and level"
  sentence either way.

### FIXIND-3. THE COMMENTS-OPEN RENDER does not say which ART the extra defines run in; only a fresh art per define works — design/doc (check correctness) — **FIX-NOW** (XS, text)
- Probe at T (critic, generic, seed 20261110): (a) a second define in the answer's art: `mf_art_end` refuses every
  answer art (`handle 2 defined, never used`, 356 of 356 ASSIGN sites), the site file changes, and the second text lacks
  the once-per-art word-load helpers on 256 of 356 sites. (b) a fresh art per extra define (same prefix, not ended):
  0 failures, site file byte-equal to the plain run (SITE_HASHES' file cannot move), 356 of 356 deterministic.
- Proposed: state (b): each extra define (widened and twin) in its own fresh art, same prefix, the SAME `fn_name` hook
  (the twin's function name must equal the widened site's, or every PC2 compare differs on the name), never ended or
  ended only after a matching use; its trace records kept out of the join (FIXIND-1).

### FIXIND-4. LC-0's split rewrites the anchor line of mech sabotage rows S691, S692, S695 — maintenance ([MECH-REACH]) — **FIX-NOW** (XS text; S at LC-0)
- All three have `SAB_BEFORE='    if (fn_head(art, h, p, x.body_fn, o) || body->render(art, h, &x, o)) return -1;'`,
  the first sink write of today's `fn_define` (ofsskip.c:812): exactly the split line. S695's SAB_AFTER also spells
  the decide-half locals. S728's anchor (`if (nr) fn_note_form(art, rung, nr);`) survives. Rev 3's LC-0 row and its
  byte-identity statement name no mech row.
- Whether the line survives depends on how the render half spells its locals, which rev 3 does not pin (the
  coordinator's prototype reads `pl->x`, and the anchor is gone).
- Proposed: LC-0's row adds "S691, S692, S695 re-aimed at the render half's first write (same intent), each shown
  DETECTED in LC-0's commit", or pins the render half's local spelling so the anchors stay byte-equal. LC-0's gate
  names the three rows either way. Q-10's LC-0 list gains them if the S24 addendum lists checks.

### FIXIND-5. SUSPECTED: `pctx-comment-before-decide` reds only through an unstated encoding of `site_rec.pc.row` — design (check strength), low — **FIX-NOW** (XS, text)
- THE RECORD gives `row` as "PC1/PC2" with "zero = undecided" for the record but no values for `row`. If PC1 encodes
  as 0, an undecided record reads as PC1: under the plant every comment prints the PC1 form and the named detector stays
  green (only `pctx-comment-pc2` would catch it, under another plant's name).
- Rev 3 says the read cycle is removed "by construction, not by a sentence", but nothing at define checks the order.
  Before unit 4 the corpus cannot see a regression either (every site is PC2).
- Proposed: state `row`'s values with 0 reserved, or have readers test `decided` first. Better: `run_comment` (and the
  render half) `kit_fail` when reached on a site of THE ASK POPULATION whose record is undecided. Then the order is a
  define-time refusal on every compile and the plant reds by refusal.

## PROBED-AND-HELD (union, with counts)

- Prototype identity (coordinator): T vs split, 0 movers / 0 asymmetric on every stream of plain byte, `-fcomments`
  byte, `-fcomments` utf8 and `-fcomments -fmemfn-simd=x86-64` (8,091 argv rows each; 489 composition files, 40 producing). Plant: RED with 2,136 + 771 movers. See
  Subject.
- Smoke (coordinator, 7 patterns x 2 flags x 3 trees = 42 compiles): split SAME on all 14; plant DIFF on every
  FUNC-part pattern (`(?<=item )done`, `[a-c]z.{0,3}done`, `z\w*done`, `(?<=foo)(?i)bar`, `(?<=fo[a-z]o)done`), SAME on
  `a.*z` and `(?<=abc)z` (no FUNC part).
- PREMISE TEST 4 (critic): split byte-equal to T plain and `-fcomments`; plant equal plain, DIFF `-fcomments` (the
  comment moves to after `rx_reqrun`).
- Emission order per sink, T and split (critic): DEFINE sink identical; OFS FIND and window callers run decide+render
  back to back; MFTRACE fn SEL/ROW/END records come from decide in both; `run_comment`, pcrec's `sink_cmt_open` and
  `note_tag` write no trace (memfn_sites.c:389-400).
- Decide-half state and readers (critic): `site_rec.fn_pick` (read at use/agreement, window_ask.c:410), `art->fn_body`
  (formhash.c:650-684, after define), arena names (render only), `art->words` (restored by the fit test). No reader runs
  between decide and render. `fn_plan` pointers valid across `run_comment` (no `art->sites` regrowth inside a define).
- Failure path (critic): pcrec's `kit_check` (memfn_sites.c:752) fails the compile on any refusal; no host compares a
  refused define's partial sink.
- Trace records (critic): `(?<=abc)z` -> `END table=arms ... phase=define chosen=precheck_assign_byte`; `(?<=item
  )done` -> one `run_part_terms`, BODY `chosen=fn-memchr`, PREFIX `chosen=none`. The F14 controls never choose
  `precheck_assign_byte`, so the member counter is not polluted by them.
- `run_comment` branches through a comments-open sink, today's ASSIGN sites, 3 targets (critic, 1,068 texts): stretch
  156, whole-masked 420, whole-exact 114, nterm > 1 360, scan-less 18. None UNREACHED.
- The three comment plants are distinct (PC2 compare / PC1 check / LC-0 byte identity).
- Coordinator greps for PFX-2..8, CHECKS-1, 4-8 (status table above).
- Witness sizes: pcrec witnesses up to 15 bytes of pattern; generator 400 + 300 wide sites, seed 20261110, up to 3
  targets.

## By-id completeness

| id | lens | status | disposition |
|---|---|---|---|
| FIXIND-1 | fixind | CONFIRMED (coordinator re-read run_part_census.py `blocks()`, g2_pres_gen.c:997-1006) | FIX-NOW |
| FIXIND-2 | fixind | CONFIRMED (run_g2_pres.sh:551-554, :998) | FIX-NOW |
| FIXIND-3 | fixind | CONFIRMED (probe; compose.c:1502 message) | FIX-NOW |
| FIXIND-4 | fixind | CONFIRMED (three SAB_BEFORE lines; prototype grep 0) | FIX-NOW |
| FIXIND-5 | fixind | SUSPECTED (no code exists) | FIX-NOW (text) |

## Lessons for the guide (proposed)

1. A design that adds a SECOND define (a second render, a twin) to a generator whose checks join a trace stream by
   MARKER BLOCKS: the check-adequacy/fix-induced brief asks where each extra define's records land in the block, and
   which art it runs in (once-per-art helpers, `mf_art_end`'s defined-never-used refusal). Here (FIXIND-1, FIXIND-3)
   both were unstated and either one reddens the join or the site stream.
2. A remodel that SPLITS a function at a line: grep tests/mech/sabotages for that line (and the neighbouring lines) as
   SAB_BEFORE before calling the unit's gate complete. The split line is often the first sink write, which is where
   sabotage rows anchor (FIXIND-4: three rows).
3. Setup practice that paid: a coordinator-built PROTOTYPE of a byte-identical remodel from the design text, plus the
   dual identity sweep (~4 min per arm), freed the one critic from re-proving identity; it finished in about 9 minutes.

## Manager's ruling (kit manager, 2026-12-19)

- **Verdict ACCEPTED: READY WITH LISTED TEXT FIXES for the LC-0 build-go question.** The same fixes must be in before LC-1b's build. No further critic round.
  - The PFX-1 split holds: a prototype of the text gives 0 movers on four corpus arms, and plant pctx-split-order goes red.
- **FIXIND-1..5 are FIX-NOW, text only.** A small fix lane (landctx5) applies them to rev 3.1; the kit manager checks each fix by quote.
  - FIXIND-5: the record's `row` field reserves 0 for "undecided".
  - FIXIND-4: S691, S692 and S695 are named in LC-0's gate.
- **Process change ACCEPTED:** when a revision splits a function, grep the tests/mech SAB_BEFORE anchors on the split line and name them in the unit's gate.
- **Next:**
  - The question set (Q-1..Q-10; Q-6 ruled; Q-8 to the owner) goes to main at the rev 3.1 commit.
  - The BUILD GO for LC-0 is asked of the owner via main after main rules the questions.
  - The D27 G2 author is launched at the go.
