# landctx2 report: R-55 design rev 1, fixing review r251 (kit, design only)

Lane landctx2 (opus), 2026-12-19, branch lane/landctx2 off lane/memfn-landctx (rev 0 03a7f61ef + the filed review
05cf32df6). Build tree: T = 6c2473822. The branch carries no code change past T (`git diff --stat 6c2473822 HEAD -- src
memfn cli lib` is empty). Deliverable: docs/design/memfn/landctx_design.md, PROPOSED rev 1. Every FIX-NOW item A-V and
DOC items W and X are applied, each marked `[r251 X]` inline, with a REVISION 1 block under the header.

PREMISE TEST (the brief's): HOLDS. precheck.c `landmark()` renders the member landmark of `(?<=abc)z` without calling
`verify_chain`. Commands, run at the build tree:
- `build/pcrec --features all -p rx -o $SC/abcz.c --pattern '(?<=abc)z'`: the artifact holds `landmark()`'s own
  `rx_mf1_q` memchr expression at entry (handoff_position) and at re-entry (landmark_position), and no `subject[cand`
  and no `__body` FUNC.
- The trace build (`PCREC_MF_ROUTE_TRACE=1 $SC/trb/pcrec ...`): `chosen=precheck_assign_byte`, no `SEL table=fn` walk,
  no `run_part_terms` record.
- `verify_chain`'s callers all take an `fn_in`, which only `fn_define` builds after that walk.
Full transcript: the note's "Today", PREMISE TEST 2.

## Finding map

One line per r251 id, then each critic id it consolidates. The section named is in landctx_design.md rev 1.

- A (member landmark path) -> "The landmark, the order and the decision" (THE SHAPE, THE EVALUATION ORDER, rules
  P1-P4, THE RECORD); also answers (3) and (4), "The readers raised" (`kit_pres_landmark`, `kit_pres_ctx`), "The render
  at the scalar layer" (`kit_ctx_chain`), "Today" PREMISE TEST 2.
  - SOUND-1 -> "The landmark, the order and the decision" THE SHAPE 1-3: the context stays in the entry; the member
    path's source is `kit_pres_landmark` + `kit_pres_ctx`; the writer is `kit_ctx_chain` with parameterised spellings;
    admission restricted to part 0 (P3).
  - PREMISE-1 -> answer (4) and "The render at the scalar layer": one NEW context-chain writer, called by `landmark()`
    and `verify_chain`'s tail; `verify_chain`'s 5 callers and bytes unchanged.
  - PREMISE-2 -> answer (3) KEPT readers list: `pres_layout_check`/`part_is_byte`, `only_byte`/`single_byte`/
    `byte_landmark`/`precheck_parts` keep their code; `preds[0]` is never widened.
  - SLOTS-1 -> answer (3) KEPT readers (gate.c CL_BACK, the three NONNEG/floor contract cells) + rule P3/PC1's contract
    (`[FLD_floor] = 0`) + the two re-worded comments.
  - SLOTS-2 -> THE EVALUATION ORDER (render row first on context-free `preds`, `pc` after it) and rule P3 (generic ->
    PC2 `why=render`, now true by construction).
  - SLOTS-3 -> "The readers raised": `kit_pres_landmark(s, cls)`, the one landmark-entry accessor;
    `pres_layout_check` reads it.
- B (vrun decline) -> "The render at the scalar layer" THE SIMD LAYER; rule P4; "Today" THE SIMD FACT; evidence table's
  layer row; U-c.
  - PREMISE-3 -> the same; the decision is "keep the context out of the part vrun admits", with PC2 at any FUNC
    carrying a rung, plus a define-time assertion and plant `pctx-rung-checked`.
- C (run_comment) -> "The render at the scalar layer" TEXT FACTS; "What moves bytes, abi and spec" (LC-1b bullet).
  - PREMISE-4 -> the same (run_comment listed as a KEPT reader; no comment byte moves; the `-fcomments` question
    answered).
  - SOUND-2 -> the same.
- D (`start` refusal) -> "The statement" refusals (run `start >= -MF_MAX_BACK` and `ctx_exact` bits >= w as NEW checks
  with witnesses).
  - PREMISE-5 -> the same; "Today" names window_check.c's `wf_check` as the only `start` bound today.
- E (kept-function contracts) -> "The readers raised" (by-value `kit_pres_run_span`); "The render at the scalar layer"
  (no context term in `run_part_terms`, so its MF_MAX_TERM count is unchanged).
  - PREMISE-7 -> the same, (a) and (b).
- F (bound writers) -> "The ASSIGN semantics and the read bound" THE BOUND'S HOMES; "The readers raised"
  (`kit_back_bound`); Q-7.
  - SLOTS-4 -> the same (one rule; the chain calls `pred_test`'s extracted helper; why PRE reads below `lo` while
    pffind may not: the host's stated floor).
- G (fd PRES slot, PCTX record) -> "The CHOICE table `pc`" WHY NOT AN FD SLOT, WHY A PCTX RECORD.
  - SLOTS-6 -> WHY NOT AN FD SLOT.
  - SLOTS-7 -> WHY A PCTX RECORD.
- H (general form vs Q-1) -> "General form and unlocks" ([CTX-FACTS-NEG] absent cell as an UNLOCK with a trigger);
  Q-1.
  - SLOTS-5 -> the same.
- I (unlock triggers) -> "Units" (LC-2, U-a, U-b, U-c triggers each name the record, column or run that produces the
  number, and who runs it); "The per-regime evidence plan" THE CARD'S COLUMNS.
  - SLOTS-9 -> the same.
- J (pcrec trace readers) -> "Notes to main (pcrec's side, unit 4)".
  - SLOTS-8 -> the same (MFPRES `runlen` = L with `ctx_w`; MFWSTMT own positions + `ctx=W`).
- K (spec hunks) -> "What moves bytes, abi and spec" THE SPEC HUNKS (match_api §6.3.7¶11, registry §6¶8a/¶8b, tuning
  §2.43¶3c, integration §14; cli.md hunk dropped; WHO, row by row).
  - RULING-1 -> the same.
- L (enumerating checks) -> "The enumerating checks the deny row meets" (a)-(d); the Units table's LC-1b and unit-4
  rows.
  - RULING-2 -> the same (the cli.md part is in K).
- M (abi wording) -> "Owed: the abi-wording rewording" (Q-5 withdrawn; grep command and its 6 hit lines in 3 files;
  lands before or with LC-1b; SKILL.md hunk proposed to main).
  - RULING-3 -> the same.
- N (unit ids) -> header UNIT NAMES; every unit reference (LC-0, LC-1a, LC-1b, LC-2).
  - RULING-4 -> the same.
- O (row 47 citation) -> answer (5), second bullet.
  - RULING-5 -> the same.
- P (R-55 Gate) -> header GATE MET.
  - RULING-6 -> the same.
- Q (oracle shares PCTX) -> "G2 tests and sabotage rows" THE EXPECTED CHOICE; plants `pctx-deny-ignored`,
  `pctx-never-pc1`.
  - EVIDENCE-1 -> the same.
- R (PC2 bytes) -> "G2 tests and sabotage rows" THE PC2 IDENTITY GATE; plant `pctx-loop-under-deny`.
  - EVIDENCE-2 -> the same.
- S (sabotage gaps) -> "G2 tests and sabotage rows" THE GENERATED SPACE and SABOTAGE ROWS (`pctx-chain-short`,
  `pctx-skip-inner`, `pctx-origin-scan`, `pctx-floor-run`, `pctx-wrong-entry`, `pctx-rest-leak`,
  `pctx-bound-member-only`, `pctx-bound-run-only`), and each row's layout.
  - EVIDENCE-3 -> the same, items (a)-(e).
  - EVIDENCE-8 -> THE LAYOUTS (U, L, A reused from g2_pres_run.c).
- T (kit card) -> "The per-regime evidence plan" (card row redefined: information only, reported with (b)1, one metric,
  entry-kind / 0-bit / hold-rate axes, THE CARD'S COLUMNS with the break-even column).
  - EVIDENCE-4 -> the same.
- U (G2 numbers) -> "Goals" G2 (restated over C-b1's eight stated K3 representatives against the census's B2 ratios;
  `(?<=ab)c+`, `(?<=ab)(?<=b)c` and flipspike's seed-fact numbers excluded with reasons).
  - EVIDENCE-7 -> the same.
- V (information bits) -> "The CHOICE table `pc`" INFORMATION BITS (`8 - ceil(log2|S|)` per position; `bits` the sum,
  `pbits` per position).
  - EVIDENCE-6 -> the same.
- W (pre-declared narrowing) -> answer (2), second bullet (facts listed: w, sets, marks; the `b0` form dropped).
  - EVIDENCE-5 -> the same.
- X (smaller doc items) -> as below.
  - PREMISE-6 -> answer (3) (a command whose output is 10; precheck.c's 5 part reads listed as KEPT readers).
  - SLOTS-10 -> "General form and unlocks" D198 (trigger fires; answered: N is a cover question, not a filter's).
  - EVIDENCE-8 -> THE LAYOUTS (as in S).
  - EVIDENCE-9 -> answer (2) third bullet and the evidence table's census row ("the same predicate", not the same
    instruction mix; a go/no-go census).

## Revision summary

- CLUSTER A, the shape (3 lines):
  1. The context stays in the landmark ENTRY. `ret_pred` maps to that entry through ONE accessor, `kit_pres_landmark(s,
     cls)`, which reads the presence decision's `cls->pres[]`: the head (order 0, verified, not the run) = P3's
     `set_pick` when no run is tested; the run when the FUNC part is kept. The context is read through `kit_pres_ctx`.
     `preds[0]` and every rendered part are never widened.
  2. `pc` is asked ONCE per site at define, after the render row (`select_arm` reads only the context-free `preds`)
     and, for a FUNC, after its BODY and PREFIX walks. The decision is recorded on the site, and both renders read the
     record. A generic render shows in PCTX as `row=PC2 render=generic why=render`.
  3. ONE context-chain writer, `kit_ctx_chain(subj, cand, ctx)`, takes the subject and candidate spellings as
     parameters. Its callers are `landmark()` (part 0 only) and `verify_chain`'s tail (scalar BODY rows only). Its
     bound is `kit_back_bound`, extracted from generic.c's `pred_test`.
  Every check rev 0 would have broken keeps its code: `pres_layout_check`'s one-term head, `single_byte`/`only_byte`/
  `byte_landmark`, gate.c CL_BACK and the NONNEG contract cells, `vrun_applies`, `run_comment`, `run_part_terms`.
  Two comments are re-worded (precheck.c's `[FLD_floor]` cell comment and ofsskip.c's "bounds its reads by `pos` and
  `n` only" header).
- B: the context is kept out of the part vrun admits. A run landmark whose FUNC carries a SIMD rung (or a non-scalar
  BODY) is PC2 at every level (rule P4), so `RX_MEMFN_FORMS` does not move, and the layer report counts those sites.
- New sabotage rows: 11 (B, Q, R, S); the existing 6 are kept. New gate: the PC2 identity gate (R). G2's expected
  choice now comes from stated facts (Q).
- Units renamed LC-0..LC-2. New refusals (D). The spec hunk list and owners (K) and the four enumerating checks (L)
  are named, and the abi rewording is an owed change (M).
- Re-verified at T with commands: the premise test, the vrun repro (`(?<=foo)(?i)bar` at `-fmemfn-simd=x86-64`:
  `chosen=vrun-w16`, FORMS "vrun@w16"; `(?<=item )done` reads PREFIX `none`, so r251's repro needed its `(?i)` form),
  the 10-reads command, MF_SITE_ABI 30, MF_MAX_BACK 8, MF_MAX_TERM 32, MF_CLASS_V 11, abi 116, 15 MF_OPT_DENY rows,
  `verify_chain`'s 6 call lines, and the bound writers.
- One SITE question raised (Q-7): window_text.c `wf_lower` is a third writer of the bound, and it lies outside both
  architecture notes' site maps. The shape itself uses only mapped sites (presence.c, precheck.c, ofsskip.c, generic.c,
  compose.c, finder.c, window_parts.c, options.def), so the STOP RULE did not fire.
- A point for the manager: the K ruling puts the spec hunks at unit 4, and the ruling text also says "the kit writes
  the kit-side ones". The note puts the NEW `pres-ctx` row's §6¶8a entry and the §6¶8b floor raise in LC-1b's commit.
  LC-1b is the change that adds the row; registry §6¶8 says the floor is "raised in every change that adds a kit row",
  and D80 says the same change. Everything describing the check's EFFECT is unit 4's. If the manager meant all of
  §6¶8a/¶8b at unit 4, LC-1b would add a caller-visible deny with no spec row.
- docs/design/memfn/CLAUDE.md's line now says rev 1. The history index (docs/dev/history/claude_md/docs__dev__lanes.md)
  gains this report's line.

## Open questions

Kept for main's ruling after the re-check (main 2026-12-19), each with its recommendation (the note's "Open
questions"):
- Q-1 (main): members in TERMS, the run in its SPAN, against the general form. Recommended: accept. Behind
  `kit_pres_ctx` the spelling has one kit reader, and the span form's extra "absent" cell has no stated position.
  Unlock: [CTX-FACTS-NEG].
- Q-2 (main): re-word row 47's [ARV-10-ONE-DENY] trigger to a layout event that touches a deny channel.
- Q-3 (main): LC-1b classifies its own row (D195). The other 15 rows stay with [KIT-DENY-CLASS].
- Q-4 (main/owner): a `--memfn=` row is not a public flag. Main's LEAN (not a ruling) agrees.
- Q-6 (main): carry the mark now, with the firewall and a G2 flip-every-mark control.
- Q-7 (main, NEW): moving window_text.c `wf_lower` onto `kit_back_bound` (one bound writer) is outside both site maps.
  Recommended: not in R-55's units; a byte-identical window-family cleanup at window_text.c's next mapped change.
- Q-5: WITHDRAWN (ruling M); now "Owed: the abi-wording rewording".

## STATE AT HANDOFF

- Done: landctx_design.md rev 1 and this report, committed on lane/landctx2; docs/design/memfn/CLAUDE.md's index line
  updated; the history index gains this report's line.
- Not run: any suite or timing (design only, no code changed; Mac numbers would be directional). No heavy runs, so
  the Mac suite lock was not taken. Probes: 2 pcrec builds (normal + trace) and 6 compiles, scratch only.
- Not edited (brief): memfn/CLAUDE.md, memfn/NOTES.md, the pcrec-memfn-manager SKILL.md. The rewording is listed as
  owed to the LC-1b unit, not to this lane.
- Scratch: /var/tmp/pcrec-claude/scratch/landctx2/ (builds, emitted artifacts, traces; safe to delete).
- Rulings file landctx2_rulings.md: re-read before each commit and before this report; it is empty, so the last entry
  applied is none.
- OWED: none.
