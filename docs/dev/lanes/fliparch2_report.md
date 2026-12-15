# fliparch2 report: [FLIP-LOSSES] architecture note rev 2 (review r235 applied)

Lane fliparch2 (opus, 2026-12-15), a FRESH architect (did not write rev 1). Note:
docs/design/dfa_engine/flipcand_arch.md, STATUS DRAFT rev 2. TREE T = 1f5c74b23 (this branch's base, lane/fliparch
HEAD); `git diff --stat` of src/memfn/lib/cli is empty against both rev 1's 45aa532be and main 99287bba9, so every site
was re-derived at the same code. Review read: docs/dev/reviews/2026-12-15-r235-flipcand.md + its critic texts
(main 99287bba9). Compiles: one `make build/pcrec` at T in this worktree, four single compiles, one 555-key census
under `scripts/boxlock run` (C11b). Scratch: $PCREC_TMPDIR/scratch/fliparch2/ (not committed).

## Fixes by id

Each is marked `[r235 C-n]` in the note.
- C-1: (b) restated as D168's pattern fact {set, includes-absent, exact} relative to the landmark, independent of K
  and priming (D157). Its home is the ONE ruled producer (D168 add. 4: req.c `rb_look_item`); D168's revisit-when
  argued NOT met. known.c `cc_entry` reclassed: a machine reading, not a producer, and the CONTROL by
  [CTX-SIDES-PRODUCER]'s shape (S18). [CTX-SIDES-PRODUCER], [CTX-FACTS-NEG] (K1's negative lookbehinds are its
  scope), [KIT-VERIFY], [MATCH-KNOWN] cited and disposed; rev 1's S11 SHARED row is resolved by the record (P-3
  states why no row). Whether (b) is [KIT-VERIFY]'s build (which would fire [MATCH-KNOWN]'s trigger) is the owner
  CONFIRM `flip-verify-home`.
- C-2: the seam carries BOTH kit-answer branches: A = the L3 run uncut ([L3-CONS-REENTRY], D191 add. 3 crossed; the
  ASSIGNed candidate and K move, S9 CHAIN->TABLE, RM-4); B = a negative-start term on PRE (refused on member spans
  today, C8b: a kit SEAM event, row 47). Truncation's premises stated (per-position conjuncts, the core rule,
  absence) and never silent (D161 add. 9, the constant's own trigger). Text round trip split: the fact yes, the
  frame no; MFWSTMT/MFPRES omit `omin` (S23). H7 restated as a fact question. RE-SEED reply bit added as a seam
  (S20). Contract doc + binding tests named.
- C-3: RM-1 is an ENUMERATION with caller-stated filters; the 7 loops' 5 sets listed; joiners at byte identity
  (`unanch_start`, `reseed_cell_accepts`, precondition (8)) vs non-joiners; scanedge.c `seedtgt[]` added (S19);
  checks by anchor location (C26); which image E reads moved to H3.
- C-4: RM-3's readers are five: `pf_open`, `pf_close`, block-fires, the stay-skip exclude (`prefilter_owns_start`,
  S16) and `dfa_start_is_scan_head`/`emit_scan_loop` (S17); `pf_open`'s `last == -1` premise to H4; `collect` to
  H5; the column is a SELECTOR resolved against the machine and one column with checkers `reseed-kind`; checks by
  anchor (S227, S4487 added; S813/S814/S4443/S4444 marked semantic, not RM-3's); the plant-less bodies named.
- C-5: `s0-fresh-charge` NOT CARRIED (re-ran the repro at T: 3-arm `s0_fresh=budget` + `"none"`, 1-arm `=1` +
  `"handoff"`); RM-2 keeps today's compare; the per-state fact is E's own record change, handed to the design with
  three generic writers (reset, `dfa_copy`, `pcrec_scanedge_dfa`'s remap after the fact is computed); no plant in
  `pcrec_dfa_s0_fresh` said.
- C-6: RM-1..RM-3 CONDITIONAL on "the design adopts E as a built row" (P-4 if not); gate instrument named per unit
  (emit_sweep.py streams + the deny arm, product_check.c, run_product_emit.sh).
- C-7: roadmap areas disposed one by one by their Ride-along triggers lines (A-SEAM, H-SITES, H-ABI, A-PLAN,
  H-COUNTS, A-HYB, A-SKIP, A-POSDOM); row 52 NOT CARRIED + a proposed WHERE correction (`dfa_s0_reentered` is an
  edge INTO `s0`); P-1 noted-deviation row for the S8 edge; checkers rows 3, 6, 8, 9, 10, 11 disposed; RM-4 covers
  the peek and A-SEAM's step first; row 22's reason restated; rows 1, 40, 47 (MF_SITE_ABI), 48 disposed; WHERE
  drift reported for rows 1 (:11642) and 10 (:6142); AGG-4 as proposed row P-2.
- C-8: K-sign family added as S11 (C16: 20 lines); S3405, S809 named under RM-4.
- C-9: `flip-recovery-bar` RESTATED: the owner's speed-gate words quoted whole with its three allowances, D208 add.
  4 (`tag-loss-bar`, "A") as precedent, the spike table's dense x0.27 -> x0.69 (EP x0.54; about 2.6x / 2.0x today's
  time) with the sweep's x0.13 -> x0.29 beside it. Flag budget lifted to its own owner wait `flip-flag-budget`
  (58 bits used, 5 free, one more public deny fires [IFACE-PUSH]; [FLAG-DEMOTE] not built; D206's "plenty of option
  bits" does not hold at T). D82 removed; D195 and D144 item 4 cited. D186 add. 2's random-like regime and D147's
  both layers added to H6.
- C-10: D169 add. (compile-time narrowing, default vs the walk), D148 add. 3 (`(?<=\w) *a` + the compile-only fuzz
  arm on H3's list; crossed at S13), D11's EOL premise (H4), D63 corrected (consequence for U-b), D151, D190, D172,
  D187 add. 1, D161 add. 3/4/7/9/10/14 (MLINE's `{\n}` at -1 as an existing reader), D206 add. 5 (`lkb-pos`), the
  "jitloss-into-flip" ruling, the full owner quote (RULING-11).
- C-11: the window bound and the derivation moved to H1; U-a's trigger is H8's census naming a VM mover.
- C-12: FIRST-slot `handoff-attempts*` rows named (S22); C11b re-ran the entry census at T: 296 at `s0 == 0`, 17 at a
  nonzero constant, 242 none (313 with an entry test); S6's writer corrected (dfamemo.c 563/565 in
  `pcrec_build_min_dfa`; `build_dfa_body` is dfa.c's reset at 3700).
- AGG-5 iv (ruled PLAN): H11 (`pf_window_of`'s `parked` premise under a non-`s0` entry).

Review claims corrected while re-deriving them at T (the note uses the T reading):
1. RULING-5 cites "D187 add. 1" for the per-span verify-exactly flag; at T that flag is D172's (D187 add. 1 is
   "lossy cubes are a reader's method").
2. RULING-3 cites "D161 add. 4/14" for "never pre-selects"; the words are D161 add. 9's.
3. FIRSTUNIT-3 puts S4030 in `seed_cell_at`; at T its SAB_BEFORE first line sits in `seed_primed_applies` (7265).
4. S813, S814, S1701, S463: their SAB_BEFORE first lines match in both `emit_req_landmark_move` and
   `emit_req_handoff_rest` (SAB_COUNT disambiguates); the note says so.
Findings I could not apply: none. One item is the owner's, not mine: whether [MATCH-KNOWN]'s trigger fires
(`flip-verify-home`).

## Self-check

- T frozen at 1f5c74b23; every C-n re-run at T (C1-C27), counts from greps; "at least" on name-list counts (FORM line,
  S5's 7).
- Every record a finding cited was re-read at T before use: D168 + add. 4, D191 add. 3, D195, D206 + add. 4/5, D208
  add. 4, D169 add., D148 add. 3, D11, D63, D151, D161 add. 3/4/7/9/10, D172, D186 add. 2, D144 item 4, D147;
  architecture.md's gate text; the spike's table and verdict lines; the journal's three owner quotes; plan rows
  [CTX-SIDES-PRODUCER], [CTX-FACTS-NEG], [KIT-VERIFY], [MATCH-KNOWN], [FLAG-DEMOTE], [LOOK-LOCATE],
  [L3-CONS-REENTRY]; register rows 1, 6c, 10, 21, 22, 30, 40, 47, 48, 52; roadmap trigger lines; checkers.md rows
  3/6/8/9/10/11; memfn.h's `omin` text; sabotage anchors (own script over all 1,707 rows).
- Every CHAIN->TABLE/SHARED/ACCESSOR/WIDEN row is a (conditional) remodel unit, a proposed register row (P-1, P-2,
  P-4) or the feature's own change (S10, S15, S23, the per-state fact).
- No algorithm, layout or schedule outside "What the design step must decide" (rev 1's window bound and derivation
  moved there, C-11).
- Plan rows cited by TAG only; no spec section cited; no `plan.md:N` cite.
- No build of product code; no `src/` edit.

## STATE AT HANDOFF

STATE: done. Branch lane/fliparch2; note rev 2 + this report committed with the history-index line. Rulings file
docs/dev/lanes/fliparch2_rulings.md: EMPTY at every checkpoint (no R-n applied). Owed: none. Next: the manager's
ARCHITECTURE-mode critic round on rev 2; the three owner questions (`flip-recovery-bar` restated,
`flip-flag-budget`, `flip-verify-home`) relay through owner.md once the note is accepted.
