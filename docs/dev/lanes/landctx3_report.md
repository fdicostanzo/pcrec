# landctx3 report: R-55 design rev 2, fixing review r252 (kit, design only)

Lane landctx3 (opus), 2026-12-19, branch lane/landctx3. Build tree: T = 6c2473822 (= origin/main). The branch carries
no code change past T (`git -C /Users/claude/pcrec/worktrees/landctx3 diff --stat 6c2473822 HEAD -- src memfn cli lib`
is empty). Deliverable: docs/design/memfn/landctx_design.md, PROPOSED rev 2. Every r252 FIX-NOW item (F1-F14, F16(a),
F17, F18, F19) and DOC item (F15, F16(b)-(e)) is applied, each marked `[r252 Fn]` inline, with a REVISION 2 block
under the header mapping F1-F19 and their critic ids to sections. Rev 1's r251 fixes are kept; the PARTLY ones
(A, C, I, K, L, M, Q, S, U, X/SLOTS-10) are closed by the F-items the REVISION 2 block names.

PREMISE TEST (the brief's, r252 F1): HOLDS, and it is stronger than r252 stated. Commands, at T in this worktree, with
SC=/var/tmp/pcrec-claude/scratch/landctx3:
- builds: `make CC=gcc-16 -j10`; trace build `make -s -j10 CC=gcc-16 BUILD_DIR=$SC/trb CFLAGS="-O2 -g
  -DPCREC_CAND_TRACE -DMF_TRACE" all`;
- per witness: `PCREC_CAND_TRACE=1 PCREC_MF_ROUTE_TRACE=1 $SC/trb/pcrec --features all -p rx -o $SC/w.c --pattern P`,
  reading the define-phase `END table=arms`, `FD slot=PRES` links and the `req-handoff`/`req-gate` CANDTRACE records;
- the PLANT `rev1sub`: a `git archive` copy in $SC/rev1sub with rev 1's landmark rule substituted for the head loop in
  `pres_layout_check` (docs/dev/lanes/landctx3_evidence/f1_rev1sub.py), built with `make -s -j10 CC=gcc-16`;
- script and full output committed: docs/dev/lanes/landctx3_evidence/f1_premise.sh, f1_premise.out.
Result: today's HEAD is the verified, order-0 non-run entry (pred 0) on `a.*z` (ON_MISS, `precheck`), on
`[a-c]z.{0,3}done` (ASSIGN, `precheck_assign`, the LEAD in front of the tested run at pred 5) and on `z\w*done`
(ON_MISS, the lead plus the run). Rev 1's rule gives -1, the run entry and -1 on those three. Under rev1sub, `mf_define`
refuses all three, with the three refusals r252 quotes. It also refuses `(?<=item )done`, the pure run landmark with
no verified member: rev 1's rule hands `head` the run, and the "first part is not the HEAD member" refusal follows.
Only the byte landmark `(?<=abc)z` agrees. All five compile at T.

Spec-history note: `make test-spec-history` is red on this branch, and not because of this lane. The red comes from
line cites of match_api in the two filed review files, docs/dev/reviews/2026-12-19-r251-memfn-landctx-design.md:168
and docs/dev/reviews/2026-12-19-r252-memfn-landctx2-design.md:249. They were filed before this lane and are left
untouched. This lane's files pass. `make -s test-plan-lint` passes.

## Finding map

Each r252 id, the critic ids it consolidates, and where rev 2 fixes it. Section names refer to landctx_design.md rev 2.

- F1 (PREMISE-1, FIXIND-1): "The readers raised" now has two accessors. `kit_pres_head` is today's loop moved, read
  by `pres_layout_check` and mirrored by `req_pres_head`. `kit_pres_landmark` is defined on it. Also fixed: (3) of
  the answers (the two questions); "The landmark, the order and the decision" step 3; "Today" PREMISE TEST 3; the
  LC-0 row of "Units" (gate witnesses, plant `pctx-head-is-landmark`); "Notes to main".
- F2 (PREMISE-3, FIXIND-4): "The statement". The run's own length is L = `len + start` >= 2, and `len` <=
  MF_WSPAN_POS. The refusals are split into new ones and kept ones whose domain widened. Witnesses: L = 0 and L = 1 at
  w = 1 and w = 2. The context cut at the cap is a unit-4 rule ("Notes to main").
- F3 (FIXIND-3): THE RECORD. `site_rec.pc` is a by-value record on every site, a sibling of `fn_pick`. Evaluation step
  5: `kit_pc_close` asks only where `decided` is 0, and prints a decision made in `fn_define` (`why=rung`) from the
  record. Plant `pctx-pc-reask`.
- F4 (PREMISE-4): THE FLOOR. The decline is held by the kept cells precheck.c:457 and ofsskip.c:1106. PC1's duplicate
  cell is dropped. (3) of the answers lists all four comment sentences: precheck.c:457 and ofsskip.c:47, :90, :1106.
- F5 (PREMISE-2): TEXT FACTS. The "begins" branches become FALSE under PC1. `run_comment` gains one PC1 form, and its
  PC2 text stays as today. The `-fcomments` move happens at unit 4, so unit 4 carries a pcrec `abi` step. Also
  updated: "What moves bytes, abi and spec", standing question 3, the unit-4 row, plant `pctx-comment-pc2`.
- F6 (CHECKS-1, CHECKS-2): THE EXACT CHECK is new. It asserts equality (NOMATCH iff the oracle has no match) and is not
  `pres_check`. Plants that prove it can fail where a one-sided check cannot: chain-short, skip-inner, never-pc1 and
  trace-lies (r252's 62,962 / 62,954 / 462,496 exact diffs against 0 one-sided). THE ORACLE now reads two kit picks:
  the head member and the run's verified extent. Both are decided before `pc` and pinned by the firewall control.
- F7 (CHECKS-3, SOUND-1): THE GENERATED SPACE gains the MEMBER-LANDMARK SITE layout. It is a separate stream with its
  own seed, so today's `SITE_HASHES` do not move, and it has its own reach floor. The BODY row becomes an axis with a
  per-row floor, and `fn-every-pos` falls to PC2 if unreached. Reach plants: `pctx-no-member-sites`,
  `pctx-no-every-pos`. The member rows now name the member layout.
- F8 (CHECKS-4): THE EXPECTED CHOICE's inputs now include the handoff, `on_miss_leaves`, the deny set, and the
  `[FLD_denies]` and floor cells. THE PC2 IDENTITY GATE adds "generic by `on_miss_leaves` 0" as a cause. Rule P3 names
  the same inputs. Plant `pctx-generic-pc1`, plus a control-on-the-control run on the generic pass (318 sites).
- F9 (FIXIND-2): (4) of the answers. PCTX joins FD on (art, site, entry) and MFPRES per site only. In "Units", U-b and
  LC-2 read pcrec's LC fact row (`--emit-facts`) and `<PREFIX>_REQ_WHY`. "Notes to main" asks for an entry column in
  MFPRES.
- F10 (CHECKS-5, RULING-5, RULING-6): "The enumerating checks". (c), (d) and (e) are silent. The home of (d) is gate.c
  `reach_print`. (e) is `IDENT_MEMFN`. Register row 46 fires, and Q-9 answers it. The PC2 gate's "emit_sweep cannot
  see it" now applies only before unit 4.
- F11 (RULING-4): THE SPEC HUNKS follow one rule. Row hunks land at LC-1b (D80) and effect hunks at unit 4. The
  departure from the ruling's letter is flagged for the kit manager. All three ¶11 clauses are named, and ¶3c is split.
- F12 (CHECKS-6): "Goals" G2 covers all 12 stated patterns, using B1 ranges from flipcen_evidence/cells.out.tsv. Ten
  member patterns are covered and the control is the only run reading. Three gap-aligned patterns are excluded because
  B1 states nothing (B1 = A, x1.000). The control at `-fmemfn-simd` is excluded by P4.
- F13 (RULING-7): "Owed". responses.md:12-13 and memfn/src/plan_cost.def:21-22 are added. The grep is widened to
  `memfn/`, with the history exclusions named.
- F14 (FIXIND-5): "The readers raised". `set_at` spells its index through `wf_at`, and the family (`wf_at`,
  generic.c `at`, the one-offs) is named. Also noted in THE BOUND'S HOMES.
- F15 (FIXIND-7): Q-7 states that the deferral rests on the site-map procedure alone, gives the text of its
  architecture.md register row for main to file, and records `wf_pos_test`'s floor half as a non-member (also in THE
  BOUND'S HOMES).
- F16(a) (SOUND-2): one signature per helper, in "The readers raised"; `fl` = NULL at the chain; the render section
  uses those signatures.
- F16(b) (RULING-8): Q-6 is RULED, and the questions header lists every open question.
- F16(c) (FIXIND-6): "The statement". `wf_old_fields` is the third clear site. Its `omin`/`member_order` gap is closed
  in the same hunk. This was SUSPECTED and not run here.
- F16(d) (premise/fixind E notes): the callers hold a local view and pass `&v`.
- F16(e) (CHECKS-7): the card's driver loop is named, and a per-call cost cell is added. `dins_*` is reported raw and
  net. This was SUSPECTED.
- F17 (RULING-1): D198's trigger FIRES and is not answered here. The owner's (a) and (d) are quoted. The question is
  Q-8, to the owner, with the card's bits and hold-rate columns as its data.
- F18 (RULING-2): Q-4 sources main's lean (its message of 2026-12-19, kit journal) and quotes the ruled lean's
  "test-only" clause and the "pcrec.h bit" sentence. Readings (A) and (B) are given, with what each commits. Q-2 and
  Q-3 are conditional on Q-4. THE DENY and the checks say what (B) drops.
- F19 (RULING-3): (5) of the answers and Q-2. The trigger fires at LC-1a and is answered "not bundled" for reason (5).
  The trigger is kept, and rev 1's re-wording is withdrawn.

## Revision summary

- The one design correction: the part<->entry map is TWO questions, so it has two accessors. Rev 1 substituted the
  landmark for the head. That would have broken `mf_define` on most PRE sites, the pure run landmark included, and
  PREMISE TEST 3 shows it. The rest of rev 1's shape is unchanged at the answer level: the context stays in the entry,
  `pc` is asked once after the render row and rungs, and one parameterised chain writer renders it. r252's sound
  splice held over about 70k runs.
- The seam (LC-1a) re-bases the run's length rule on its own positions and sorts the refusals into new ones and kept
  ones whose domain widened. It adds a third clear site.
- Decision storage (F3): a by-value `site_rec.pc`, so `pc` is asked once and the trace prints what was decided.
- One floor home (F4): the kept render-row cells. PC1 has no dead cell.
- The comment text (F5): rev 1's "no comment moves" was wrong for the K3 and control run sites. Rev 2 owns the reword,
  and unit 4 carries a pcrec `abi` step (the next number at landing). This changes rev 1's "no abi step" claims in
  "What moves", standing question 3 and the unit-4 row.
- Checks (F6-F8): an EXACT kit-level comparison, a member-landmark generator layout, and a BODY-row axis with reach
  floors and reach plants. The expected choice's render inputs now mirror the arms walk. There are 7 new sabotage rows:
  head-is-landmark, generic-pc1, pc-reask, comment-pc2, and the 2 reach plants. The existing rows now name EXACT and the
  member layout.
- Records and plumbing (F9-F13): the real join keys and producers; the silent enumerations named; one rule for the
  spec hunks; the owed list widened.
- Owner-facing (F17-F19): D198 is a question for the owner (Q-8), not answered. Q-4 has two readings with their
  commitments, and Q-2 and Q-3 are conditional on it. Row 47 is answered, not re-worded. Q-6 is ruled.
- NEW open questions: Q-8 (D198/N), Q-9 (register row 46) and Q-10 (unmapped sites: gate.c `reach_print`,
  window_check.c `wf_old_fields`, trace_format.md).
- Also edited: docs/design/memfn/CLAUDE.md's one line for the note, now rev 2.

## Open questions

These are in the note's "Open questions", each with a recommendation. Main rules them after the sized re-check.
- Q-1 (main): terms spelling for members, span for the run. Recommended: accept. Unchanged from rev 1.
- Q-4 (main/owner): a caller-facing `--memfn=` row (A) or a test-only lever (B). Recommended: (A), put to the owner
  with the ruled lean's text. (B) needs ARV-10's lever channel first.
- Q-2 (main, conditional on Q-4): row 47 fires at LC-1a. Under (A): answered, not bundled, trigger kept. Under (B):
  ARV-10 is sequenced before LC-1b.
- Q-3 (main, conditional on Q-4): [KIT-DENY-CLASS]. Under (A), LC-1b classifies its own row. Under (B), the trigger
  does not fire.
- Q-6: RULED (D212, R-55 Asked (1)).
- Q-7 (main): `wf_lower` stays out of R-55. Its register row text is proposed for main to file in architecture.md;
  this lane did not edit that file.
- Q-8 (main, to the OWNER, NEW): D198's trigger fires: does N apply to (b)'s filter? No recommendation on N itself;
  put it with (b)1's verdict and the card's columns.
- Q-9 (main, NEW): register row 46 fires on `pc`. Recommended: answered, not taken; a fifth `reach_print` pass;
  trigger kept.
- Q-10 (main, NEW): sites neither accepted architecture note maps (gate.c `reach_print`, window_check.c
  `wf_old_fields`, trace_format.md). Recommended: admit them as named ride-alongs.
- For the kit manager to confirm (F11): this note reads "kit-side spec hunks" as landing at LC-1b, by D80, for the row
  hunks only.

## STATE AT HANDOFF

STATE: done. The design is committed: rev 2 at 1e27bbf70, evidence at 71c2881ff, and this report is in the following
commit. Rulings file docs/dev/lanes/landctx3_rulings.md: empty at every re-read, before each commit and before this
report. Last entry applied: none.
Validation: design and measure only. The F1 premise test ran with 5 witnesses on T plus the plant `rev1sub` (output
committed), along with the control's default BODY/PREFIX trace (`fn-pair`, PREFIX `none`, FORMS "none"). That makes
about 20 compiles, under the lock threshold, so the suite lock was not taken. No `make test` was owed or run.
`make -s test-plan-lint` passes. `make test-spec-history` is red only because of the two filed review files named
above, which predate this lane.
No jobs were queued and no worktree was reused with pending jobs.
OWED: none
