# R-55: the landmark context on PRE presence entries (the kit's design)

STATUS: rev 3.1, READY WITH TEXT FIXES APPLIED (r254); build go pending (owner via main). LC-1b built (lane lc1b) and
its review r257's text fixes applied in place (lane lc1bfix, 2026-12-20), each marked `[r257 ID]`: THE RECORD's `entry`
and PCTX's `render` source (CONTRACT-1); the tested run that is not the landmark (SOUND-1, "The ASSIGN semantics"); the
sabotage rows' ids, the runner-only rows and `pctx-rung-checked`'s detector (CHECKS-2, CHECKS-3).

REVISION 3.1 [r254, lane landctx5, sonnet, 2026-12-19]: text only, five fixes to review r254
(docs/dev/reviews/2026-12-19-r254-memfn-landctx4-design.md), each marked inline: [r254 FIXIND-1] the G2SITE join keyed per
art (THE REACH COUNTERS' SOURCE); [r254 FIXIND-2] the join's real coverage (lever-0 and generic passes) and the lever/deny
passes' rung source (THE EXACT CHECK, THE REACH COUNTERS' SOURCE); [r254 FIXIND-3] a fresh art per extra define (THE
COMMENTS-OPEN RENDER); [r254 FIXIND-4] mech rows S691, S692, S695 named in LC-0's gate (THE FUNC DEFINE'S TWO HALVES, Units);
[r254 FIXIND-5] `site_rec.pc.row` reserves 0 for undecided (THE RECORD).

Was: rev 3 (lane landctx4, opus, 2026-12-19), fixing review r253
(docs/dev/reviews/2026-12-19-r253-memfn-landctx3-design.md, verdict NOT READY, one small revision; the kit manager
accepted every disposition as drafted and CHOSE PFX-1's shape (i), the split of `fn_define`). Was: rev 2 (lane
landctx3, 1e27bbf70), fixing review r252 (docs/dev/reviews/2026-12-19-r252-memfn-landctx2-design.md); rev 1 (lane
landctx2, b63117048), fixing review r251
(docs/dev/reviews/2026-12-19-r251-memfn-landctx-design.md); rev 0 (lane landctx, 03a7f61ef). Design only: no build go
(R-55's own words, "design first"; the owner's "kit-start: go" of 2026-12-19 started the kit's session, it is not a
build go). A sized re-check round comes before any build. Answers kit request R-55 (memfn/docs/requests.md, "R-55
(main, 2026-12-15)" and "Priority note (main, 2026-12-19)"). Main's [FLIP-LOSSES] unit 4 (the lookbehind filter)
builds on the answers in the first section, so that section leads.

GATE MET [r251 P]: R-55's **Gate** (C-b1 first; main withdraws the request if (b) stops at the census) is met: C-b1
PROCEED (dev_journal 2026-12-18, "flipcen DONE"; docs/dev/lanes/flipcen_report.md); the order is the 2026-12-19
priority note's. The kit's ledger carries no separate verdict notice.

UNIT NAMES [r251 N]: this note's units are LC-0, LC-1a, LC-1b and LC-2 (rev 0 called them KR-0..KR-2). KR-1 (D211) =
R-55 = these units. "KR-2" in D211 and flipcand_design.md is main's R-54 amendment, not a unit of this note. "LC"
alone (no number) stays pcrec's name for the stated lookbehind context fact (flipcand).

TREE: T = 6c2473822 (main). This lane's branch carries no code change past T (`git -C
/Users/claude/pcrec/worktrees/landctx4 diff --stat 6c2473822 HEAD -- src memfn cli lib` prints nothing). Every "today"
claim below carries its command, run at T (rev 1's in /Users/claude/pcrec/worktrees/landctx2, rev 2's in
/Users/claude/pcrec/worktrees/landctx3, rev 3's in /Users/claude/pcrec/worktrees/landctx4; build: `make CC=gcc-16
-j10`; trace build: `make -s -j10 CC=gcc-16 BUILD_DIR=$SC/trb CFLAGS="-O2 -g -DPCREC_CAND_TRACE -DMF_TRACE" all`, with
SC=/var/tmp/pcrec-claude/scratch/landctx2 for rev 1, .../landctx3 for rev 2 and .../landctx4 for rev 3; rev 3's
commands are run from the worktree root). Mac (aarch64), so no timing here is a verdict.

READS: rev 0's list (R-53, R-54 + Amendment 1, R-55 and the priority note; flipcand_design.md rev 2.4 and
flipcand_arch.md rev 3; flipspike_report.md; flipcen_report.md; spans_arch.md rev 3 on lane/memfn-spans;
integration.md §14.5, §14.7, §15.3-§15.5, §17, §18, §20; memfn.h; the kit's compose, presence, precheck, ofsskip,
finder, window_parts files; emit_dfa.c, memfn_sites.c; trace_format.md; D146, D147, D157, D168, D186, D195 (+add. 1),
D198, D207, D210, D211, D212), plus review r251 and its five critic texts, and at T: precheck.c whole, gate.c's class
rule, generic.c `pred_test`, window_text.c `wf_lower`, pffind.c `pf_use_ok`, vrun.c `vrun_applies`, ofsskip.c
`fn_define`, compose.c `define_sel`/`window_route`/`pres_layout_check`, finder.c `fd_pres`, options.def,
g2_pres_run.c's layouts, registry.md §6, tuning.md §2.43, match_api.md §6.3.7. Rev 2 adds: review r252 and its five
critic texts; at T: compose.c `pres_run_check`/`pres_layout_check` whole, emit_dfa.c `req_pres_head` and the pre-check
layout writer, precheck.c `run_comment` and the precheck rows' common `serves`, ofsskip.c `fn_define` and its header,
kit.h `site_rec`, g2_pres_gen.c's layouts and generic pass, g2_pres_run.c `pres_check`, memfn/tests/run_g2_pres.sh,
memfn_sites.c `pres_record`, gate.c `reach_print`, emit_sweep.py `IDENT_MEMFN`, window_check.c `wf_old_fields`,
window_text.c `wf_at`/`wf_pos_test`, generic.c `at`, flipcen_evidence/cells.out.tsv and hand_lc.out.txt,
flipcand_arch.md's `flip-flag-budget` question, plan.md [ARV-10-ONE-DENY], [KIT-DENY-CLASS], [ARV-8-REACH-TABLES],
architecture.md register rows 46-47, memfn/docs/responses.md's protocol. Rev 3 adds: review r253, its two critic texts
(pfx, checks) and the kit manager's ruling; at T: ofsskip.c `fn_define`, `fn_select`, `fn_rungs`, `ofs_fn_fits`,
`verify_chain`, `ofsskip_define`; precheck.c `precheck_define`, `run_comment`, `set_rest`, `precheck_use`;
window_find.c `b_fn_define`; window.h's `wf_at` declaration; window_text.c `wf_at`, `wf_member`, `wf_member_of`,
`wf_pos_test`; generic.c `at`, `member_test`, `kit_set_test`; kit.h `fn_in`; g2_pres_gen.c `sk_cmt_open`, its lever and
`G2SITE` lines; g2_pres_run.c `pres_check`; memfn/tests/run_g2_pres.sh (`TARGETS`, `d3_pass`, `FLOOR_D3`);
tests/memfn/d27_frame (the deny draw, floors.tsv); tests/memfn/run_presence.sh; scripts/emit_sweep.py's `-fcomments` arm;
the `## Site map` sections of flipcand_arch.md rev 3 and spans_arch.md rev 3 (lane/memfn-spans).

## REVISION 3 (r253 finding -> the section that fixes it)

Every correction is marked inline `[r253 ID]`. Every r251 and r252 fix stays. r253's "Status of r252 findings" table
named F3, F5, F6, F7, F14 and F16(a) PARTLY; the items below close them (F3 by PFX-1 and PFX-2, F5 by PFX-1, PFX-8(d)
and CHECKS-3, F6 by CHECKS-1, F7 by CHECKS-2, F14 by PFX-4 and PFX-5, F16(a) by PFX-6). The one design change of rev 3
is PFX-1's: the kit manager CHOSE shape (i), so `fn_define` splits into a DECIDE half and a RENDER half at LC-0, and
`run_comment` reads the decision between them.

| r253 | fixed in |
|---|---|
| PFX-1 | "Today" (PREMISE TEST 4: the emission order); "The landmark, the order and the decision" (THE FUNC DEFINE'S TWO HALVES; THE EVALUATION ORDER step 4 lists `run_comment` as a reader; THE READERS OF THE RECORD); "Units" (LC-0's split and its byte-identity statement over every caller); "The render at the scalar layer" (TEXT FACTS read the decision written before them); sabotage rows `pctx-split-order`, `pctx-comment-before-decide` |
| PFX-2 | "The landmark, the order and the decision" (THE ASK POPULATION: sites with a landmark entry of w >= 1; P1 is the ask's precondition; PCTX `why=role` with no ask); "The CHOICE table `pc`"; `pctx-pc-reask` |
| PFX-3 | Q-10 (granularity stated: FUNCTION; the list re-derived by the stated command; recommendation re-sized: an addendum to flipcand_arch.md's S24 row) |
| PFX-4 | "The readers raised" (`wf_at`'s declaration moves from window.h to kit.h at LC-0; the `kb` temporary per position; verify_chain's table branch reads the same index temporary, its RUN branch a named one-off) |
| PFX-5 | "The readers raised" and THE BOUND'S HOMES (the MEMBERSHIP family named: three choosers over one leaf; `set_at` is verify_chain's own, extracted, not a fourth; why it is not `wf_member`); Q-7's register row |
| PFX-6 | "The readers raised" (one signature per helper with its `art` and its `kb` temporaries); "The render at the scalar layer" |
| PFX-7 | "The statement" (the cut cannot fire today; the kept `len > MF_WSPAN_POS` refusal is the guard; LC-1a's memfn.h hunk re-words `mf_run_reply`'s indexes and `n` as the run's OWN); "Notes to main"; "Units" (unit 4's row) |
| PFX-8 | (a) THE FLOOR; (b) THE BOUND'S HOMES and Q-7 (window_text.c:158/:160); (c) "The readers raised"; (d) TEXT FACTS (the scan-less branch's PC1 clause) |
| CHECKS-1 | "G2 tests and sabotage rows" (THE ORACLE reads THREE replies: the verified member set added; the ASSIGN oracle statement gains "every verified member other than the landmark occurs in `[lo, n)`"); "The ASSIGN semantics"; standing question 2 |
| CHECKS-2 | "G2 tests and sabotage rows" (THE REACH COUNTERS' SOURCE: the trace generator joined by `G2SITE`, as D3's census is; no reply field, as ruled) |
| CHECKS-3 | "G2 tests and sabotage rows" (THE COMMENTS-OPEN RENDER: a second define per widened run-landmark site through a sink whose comment gate is open, outside the hash-pinned stream; its reach floor; plants `pctx-comment-pc2`, `pctx-comment-before-decide`, `pctx-cmt-closed`) |
| CHECKS-4 | "The enumerating checks the deny row meets" ((f) `test-memfn-d27frame`; run_presence.sh's hand list decided) |
| CHECKS-5 | "G2 tests and sabotage rows" (THE EXPECTED CHOICE derives the rung at every pass from the RUNG reply; "in EVERY pass" now holds; plant `pctx-rung-by-target`) |
| CHECKS-6 | "Goals" (G2's count sentence) |
| CHECKS-7 | Q-9 (row 46's cells re-counted; the condition under which ARV-8 is TAKEN) |
| CHECKS-8 | "G2 tests and sabotage rows" (THE PC2 IDENTITY GATE's causes gain `why=body`, with witnesses and a reach count) |
| r253 F11 reading | "What moves bytes, abi and spec" (the FLAGGED bullet is now a RULED line) |

## REVISION 2 (r252 finding -> the section that fixes it)

Every correction is marked inline `[r252 Fn]`. Every r251 fix of rev 1 stays; r252's "Status of r251 findings" table
named A, C, I, K, L, M, Q, S, U and X (SLOTS-10) PARTLY, and the F-items below close them (A by F1 and F3, C by F5, I by
F9, K by F11, L by F10, M by F13, Q by F6 and F8, S by F6 and F7, U by F12, X/SLOTS-10 by F17).

| r252 | critic ids | fixed in |
|---|---|---|
| F1 | PREMISE-1, FIXIND-1 | "The readers raised" (`kit_pres_head` and `kit_pres_landmark`, two questions); "The landmark, the order and the decision" (step 3); "Today" (PREMISE TEST 3); "Units" (LC-0's gate witnesses); "Notes to main" (`req_pres_head` mirrors the HEAD) |
| F2 | PREMISE-3, FIXIND-4 | "The statement" (the run's own length L; refusals split kept-with-new-domain / new; witnesses L = 0, 1 at w = 1, 2) |
| F3 | FIXIND-3 | "The landmark, the order and the decision" (THE RECORD: by-value `site_rec.pc` on every site, `fn_pick`'s sibling; the close asks only where undecided) |
| F4 | PREMISE-4 | "The landmark, the order and the decision" (THE FLOOR: held by the kept render-row and BODY-row cells; PC1's duplicate cell dropped); (3) of the answers (the four comment sentences) |
| F5 | PREMISE-2 | "The render at the scalar layer" (TEXT FACTS: the run comment becomes FALSE under PC1; reworded under PC1 only; the `abi` step rides unit 4); "What moves bytes, abi and spec"; standing question 3 |
| F6 | CHECKS-1, CHECKS-2 | "G2 tests and sabotage rows" (THE EXACT CHECK, new, not `pres_check`; the run oracle reads the reply's verified extent) |
| F7 | CHECKS-3, SOUND-1 | "G2 tests and sabotage rows" (THE GENERATED SPACE: the member-landmark layout and the BODY-row axis, each with a reach counter and floor) |
| F8 | CHECKS-4 | "G2 tests and sabotage rows" (THE EXPECTED CHOICE's inputs; THE PC2 IDENTITY GATE's causes) |
| F9 | FIXIND-2 | (4) of the answers (the joins); "Units" (U-b's and LC-2's producers); "Notes to main" |
| F10 | CHECKS-5, RULING-5, RULING-6 | "The enumerating checks the deny row meets" ((d) silent, home gate.c; (e) `IDENT_MEMFN`; register row 46); Q-9 |
| F11 | RULING-4 | "What moves bytes, abi and spec" (THE SPEC HUNKS: one owner/commit text; ¶11's three clauses; ¶3c split) |
| F12 | CHECKS-6 | "Goals" (G2 covers all 12 stated patterns) |
| F13 | RULING-7 | "Owed: the abi-wording rewording" (responses.md protocol, plan_cost.def; the widened grep) |
| F14 | FIXIND-5 | "The readers raised" (`set_at` spelled through `wf_at`; the signed-offset family named); THE BOUND'S HOMES |
| F15 | FIXIND-7 | Q-7 (the deferral rests on the site-map procedure; its register row text; `wf_pos_test`'s floor half a non-member) |
| F16(a) | SOUND-2 | "The readers raised" and "The render at the scalar layer" (one signature per helper; `fl` = none at the chain) |
| F16(b) | RULING-8 | "Open questions" (Q-6 ruled; the header lists every open question) |
| F16(c) | FIXIND-6 | "The statement" (`wf_old_fields` the third clear site) |
| F16(d) | premise/fixind E notes | "The readers raised" (callers hold a local view) |
| F16(e) | CHECKS-7 | "The per-regime evidence plan" (the card's driver loop; per-call cost counted apart) |
| F17 | RULING-1 | "General form and unlocks" (D198's trigger FIRES, not answered); Q-8 |
| F18 | RULING-2 | Q-4 (main's lean sourced; both readings and what each commits); THE DENY; Q-2 and Q-3 conditional |
| F19 | RULING-3 | (5) of the answers; Q-2 (row 47 fires at LC-1a; answered, not bundled; trigger kept) |

## REVISION 1 (r251 finding -> the section that fixes it)

| r251 | critic ids | fixed in |
|---|---|---|
| A | SOUND-1, PREMISE-1, PREMISE-2, SLOTS-1, SLOTS-2, SLOTS-3 | "The landmark, the order and the decision" (the whole cluster-A shape); (3) and (4) of the answers; "The readers raised"; "The render at the scalar layer"; "Today" (premise test) |
| B | PREMISE-3 | "The render at the scalar layer" (RUN LANDMARK, THE SIMD LAYER); "The landmark, the order and the decision" (rule P4); "What moves"; evidence table's layer row |
| C | PREMISE-4, SOUND-2 | "The render at the scalar layer" (TEXT FACTS); "What moves" |
| D | PREMISE-5 | "The statement" (refusals) |
| E | PREMISE-7 | "The readers raised" (by-value view); "The render at the scalar layer" (no context term in `run_part_terms`) |
| F | SLOTS-4 | "The ASSIGN semantics and the read bound" (THE BOUND'S HOMES) |
| G | SLOTS-6, SLOTS-7 | "The CHOICE table `pc`" (WHY NOT AN FD SLOT, WHY A PCTX RECORD) |
| H | SLOTS-5 | "General form and unlocks"; Q-1 |
| I | SLOTS-9 | "Units" (each trigger names its producer); "The per-regime evidence plan" (the card's columns) |
| J | SLOTS-8 | "Notes to main (pcrec's side)" |
| K | RULING-1 | "What moves bytes, abi and spec" (the spec hunks) |
| L | RULING-2 | "The enumerating checks the deny row meets" |
| M | RULING-3 | "Owed: the abi-wording rewording" (Q-5 withdrawn) |
| N | RULING-4 | header (UNIT NAMES); every unit reference |
| O | RULING-5 | (5) of the answers |
| P | RULING-6 | header (GATE MET) |
| Q | EVIDENCE-1 | "G2 tests and sabotage rows" (THE EXPECTED CHOICE) |
| R | EVIDENCE-2 | "G2 tests and sabotage rows" (THE PC2 IDENTITY GATE) |
| S | EVIDENCE-3, EVIDENCE-8 | "G2 tests and sabotage rows" (rows, generator cases, layouts) |
| T | EVIDENCE-4 | "The per-regime evidence plan" (the kit card, redefined) |
| U | EVIDENCE-7 | "Goals" (G2) |
| V | EVIDENCE-6 | "The CHOICE table `pc`" (INFORMATION BITS, one definition) |
| W | EVIDENCE-5 | (2) of the answers (the `b0` form dropped) |
| X | PREMISE-6, SLOTS-10, EVIDENCE-8, EVIDENCE-9 | "Today" (the command that prints 10); "General form and unlocks" (D198); "G2 tests" (layouts); evidence table (C-b1 wording) |

The one design change of rev 1 is cluster A's shape: THE CONTEXT NEVER BECOMES A TERM OF ANY RENDERED PART. The kit
reads it from the landmark ENTRY through one accessor at define, decides it once in the `pc` table AFTER the render row
(and, for a FUNC, its SIMD rungs) is fixed, records the decision on the site, and renders it through one new chain
writer. Every check rev 0 would have broken (`pres_layout_check`'s one-term head, precheck.c's `single_byte`,
`only_byte`, `byte_landmark`, the gate's NONNEG contracts and CL_BACK class, `vrun_applies`, `run_comment`,
`run_part_terms`' MF_MAX_TERM count) keeps its code and its bytes. They are listed below as KEPT readers, each with the
reason it stays true.

## Answers to R-55's Asked items

**(1) The vocabulary: YES, it is R-53's per-offset byte-set statement, read as a CHECK; a SEAM event
(`MF_SITE_ABI` 30 -> 31), not a row event.**
- The statement the kit renders from is ONE per-offset vocabulary today: `mf_pred`'s conjunction of terms, each an
  `MF_T_SET` term at an `offset` from the candidate (`offset >= -MF_MAX_BACK`, memfn.h `mf_term`; refused below it in
  compose.c's `pred_kinds`), each REQUIRED or OPTIONAL (§14.5). R-53's k-position find is that conjunction at offsets
  0..k-1 (spans_arch.md rev 3). The landmark context is the SAME per-offset statement at offsets -w..-1, need
  OPTIONAL (§14.5: "the kit may test an OPTIONAL term or not"), never the scanned term. §14.5's RETURN/ASSIGN rule
  already states R-55's semantics, with `floor` "0" by default (§14.7). The RUN entry states it in span form
  (`mf_wspan`), which the kit already reads per position. So the goal holds: ONE per-offset statement, R-53's. [r251 A]
  The statement is the HOST's per-offset vocabulary. The kit does NOT copy it into a rendered part's terms (rev 0 did,
  and that broke the kept checks). It reads it through `kit_pres_ctx` and renders it through `kit_ctx_chain`, below.
- It is a SEAM event because the HOST seam refuses the widened entry today and does not carry the mark (premise test
  below), and neither `mf_term` nor `mf_wspan` has an EXACT/HULL field. Relaxing the refusals changes the MEANING of
  `mf_site.pspans`, and adding the mark changes its LAYOUT. Both are what `MF_SITE_ABI` numbers ("layout and meaning of
  every struct below", memfn.h). One step, 30 -> 31.
- THE SPELLING (one span per entry, the owner's `context-producer-home`, "foobar" at index -3): each entry widens in
  the spelling it already uses for its own positions. A MEMBER states w OPTIONAL one-position SET terms at offsets
  -w..-1, ascending, then its one byte at offset 0 (`nterm` w + 1). The RUN states its one span with `start` -w and
  `len` w + L. The mark is one new field appended LAST to `mf_pred`'s presence block: `uint8_t ctx_exact`, bit i set
  iff offset -(i + 1) is EXACT. w is never stated twice. This is the spelling of the PSPANS ENTRY (the host's
  statement). The RENDERED parts (`preds`) do not change shape (cluster A). Whether members should take the span form
  instead is Q-1, argued under "General form and unlocks".
- The mark is part of the fact (D212). Its kit reader in this request is the PROOF FIREWALL, plus the trace and G2.
  The one decision reader it is carried for is [MATCH-KNOWN]'s proof half, which is parked; carrying it now is ruled (D212, R-55 Asked (1); Q-6 RULED [r252 F16(b)]).

**(2) The CHOICE row: a new kit table `pc` (presence context), two rows, first form "check whenever stated, at the
landmark, where the scalar render admits it".**
- PC1 `ctx-check` and PC2 `ctx-skip`: the exact conditions, and the point where they are asked, are rules P1-P5 under
  "The landmark, the order and the decision" [r251 A]. Under PC1 every context position is checked at every landmark
  hit; under PC2 the site's bytes are today's exactly, held by a gate (R).
- [r251 W] The stated facts a later narrowing COULD read: w, each position's set (from which its information bits,
  defined once under "The CHOICE table", follow), and the marks. The FIRST FORM conditions on none of them beyond
  "stated" (flipcand's first form; D77). This note proposes NO narrowing form and no threshold. A regime that loses
  goes to the owner before any narrowing is designed (D212 `flip-recovery-bar`; flipcand rev 2.4 V2: "no narrowing is
  designed, proposed in a row or built, before that discussion"). Rev 0's pre-declared `b0` form is DROPPED.
- Per-regime evidence: the verdict is [FLIP-LOSSES]'s (b)1 verdict under flipcand's frozen rule (arm A = main at unit
  4, arm B = "LC stated, the kit renders PC1"). The row is the only thing that moves bytes there, so the unit's verdict
  IS the row's evidence. The kit adds its own information-only card ("The per-regime evidence plan"). [r251 X /
  EVIDENCE-9] Already in hand: census C-b1, hand-edits of THE SAME PREDICATE (`c >= W`, a table per offset, resume at c
  + 1), NOT the same instruction mix: one `rx_lc_ok` helper with a table load per position against the kit's inline
  compare chain, instructions:u only, one run per cell. It PASSES in all five regimes with 0 LOSE (flipcen). It is a
  go/no-go census. The card and (b)1 are the evidence.

**(3) Today's code: the RUN recognizers take the widened layout unchanged; the readers of the entry's positions do
not; three accessors fix them, and no RENDERED part changes shape.**
- `kit_pres_run` (presence.c) and pcrec's `req_pres_run` (emit_dfa.c, through `pcrec_memfn_pres_kind`) both
  recognize the run by LAYOUT: the LAST entry with `nalt == 1 && nterm == 0`. A widened run keeps that layout. A
  widened member (`nalt` 0, `nterm` w + 1) is never mistaken for it. (r251's premise and slots lenses re-read both,
  H2.)
- Every reader of the run's POSITIONS reads span index j as offset j: `kit_pres_picks` (P2/P3/P4, the run decision, the
  landmark admission), finder.c's `fd_pres` and its coverage rule, precheck.c's run length for `run_comment`, and
  `run_part_terms`. All reach the span through ONE accessor, `kit_pres_run_span` (4 callers: `grep -n
  'kit_pres_run_span' memfn/src/*.c` prints finder.c:815, precheck.c:273, presence.c:261, window_parts.c:143 and the
  definition presence.c:95). Raised, it returns the OWN-positions view BY VALUE [r251 E].
- `kit_pres_picks` and its siblings read a member's byte as `term[0]`. There are 10 such reads, and [r251 X /
  PREMISE-6] this command prints exactly them: `{ grep -n 'term\[0\]' memfn/src/presence.c; grep -n 'term\[0\]'
  memfn/src/finder.c | grep -v 'site->pred'; grep -n 'span_byte(&s->pspans' memfn/src/compose.c; } | wc -l` -> 10
  (presence.c 77, 268, 274, 292, 323; finder.c 850, 930, 945; compose.c's two `span_byte` calls in
  `pres_layout_check`). In a widened member `term[0]` is the outermost context position. One accessor,
  `kit_pres_member_term` (the term at offset 0; the kit's mirror of pcrec's LANDED `req_pres_byte`), fixes all 10.
- [r251 A] The RENDERED parts are NOT readers of the context. Under rev 1 they never carry it. pcrec writes `preds[0]`
  as one term from the gate byte (emit_dfa.c `req_site_define`: `pcrec_memfn_term_byte(&p[np].term[0], 0, gate,
  gate_need); p[np++].nterm = 1;`), and `run_part_terms` writes the derived run part from the own-positions view. So
  these are KEPT readers, byte for byte, whose properties stay true. Command for the precheck.c part reads: `grep -n
  'term\[0\]' memfn/src/precheck.c` -> 55, 61, 63, 124, 273.
  - precheck.c `only_byte` (:55), `single_byte` (:61, :63), `byte_landmark` (:124), `precheck_parts`.
  - compose.c `part_is_byte` (`nterm == 1`) inside `pres_layout_check`.
  - gate.c's class rule (`grep -n 'offset < 0) return CL_BACK' memfn/src/gate.c` -> :316).
  - The three NONNEG contract cells: precheck.c `[FLD_preds] = CM(NONNEG)`, `[FLD_floor] = 0`, ofsskip.c `[FLD_pred]
    = CM(NONNEG)`.
  - vrun.c `vrun_applies` (`nterm != 1` declines, :233).
  - precheck.c `run_comment` (branches on `p->nterm > 1`).
  - window_parts.c `run_part_terms`' MF_MAX_TERM count.
  - ofsskip.c `ofs_fn_applies` and precheck.c `run_part` (both refuse a negative offset).
  [r252 F4] Four comment SENTENCES keep their code but are re-worded at LC-1b, because they become false under PC1
  (the context reads go below `pos`, down to 0) and two of them become the LOAD-BEARING statement of the floor decline
  (THE FLOOR, below): precheck.c:457 (the precheck rows' `[FLD_floor] = 0` cell, "a run part's function reads nothing
  below `pos`"), ofsskip.c:1106 (FN_BODY_SERVES' `[FLD_floor] = 0` cell, "the body reads nothing below `pos`"),
  ofsskip.c:47 (the file header, "its reads are bounded by `pos` and `n`") and ofsskip.c:90 (`ofs_fn_applies`'
  comment, "The function bounds its reads by `pos` and `n` only"). Each becomes "reads nothing below 0; serves no
  stated floor (§14.7)". ofsskip.c:1020 (`ofsskip_ct`, the OFS FIND site's cell) stays true: that arm never gets a
  context. Command: `grep -n 'FLD_floor' memfn/src/precheck.c memfn/src/ofsskip.c` -> precheck.c:457, ofsskip.c:1020,
  :1106; `sed -n '47p;90p' memfn/src/ofsskip.c`. Kit C comments are not emitted bytes: no `abi` step.
- [r252 F1] The part<->entry map has TWO questions, not one: "which entry is the HEAD part" (part 0: the verified
  non-run entry with `order == 0`, for ANY handoff, the landmark byte or the [K82] LEAD in front of a tested run), read
  by compose.c `pres_layout_check` and mirrored by pcrec's `req_pres_head`; and "which entry is the LANDMARK" (what
  `ret_pred` names), read only by `pc`. Rev 1 answered the second and substituted it for the first; that breaks
  `mf_define` (PREMISE TEST 3). Rev 2 names two accessors, the second defined on the first ("The readers raised").
- So: YES after one byte-identical kit refactor (LC-0), NO today. With it, a pick moves nothing. No context position
  enters P2, P3, P4, the run decision, the landmark admission or any rendered part (the firewall). So B1 changes ONE
  axis, and flipcand's V1 INVALID case (F) cannot arise from the kit.

**(4) The CORE bounds test: one compare, `c >= w`, in front of the context chain, written by ONE new chain writer
(`kit_ctx_chain`, ofsskip.c, beside `verify_chain`) that BOTH landmark renders call, with the subject and candidate
spellings as parameters; YES, the trace names whether it checked.** [r251 A]
- Every context position is CORE and the positions are contiguous from -w, so `c - w >= 0` is the whole lower bound.
  Reads above c are below c < n. The bound is written by the kit's shared below-candidate bound helper ("THE BOUND'S
  HOMES", below), and is part of PC1's render, not a row of its own. A failed compare rejects the hit, and the search
  goes on from c + 1.
- [r251 A / PREMISE-1] Today the member landmark does NOT reach `verify_chain`. precheck.c `landmark()` prints its own
  memchr statement expression from the hooks (premise test, "Today"), and `verify_chain` hard-codes `subject[cand +
  %d]` (ofsskip.c). So rev 1 adds ONE writer of the CONTEXT chain, parameterised by the subject's and the candidate's
  text. `landmark()` calls it with `h->s` and its loop's candidate name. `verify_chain` calls it with `subject`/`cand`
  as its tail, only where the define handed the FUNC a context (`fn_in.ctx`, PC1 only). `verify_chain`'s own terms,
  its 5 callers and its bytes are unchanged. Its per-position SET spelling (a byte compare for one member,
  `kit_set_test` for a wider tableless set) is extracted at LC-0 into one helper both writers call (`set_at`, whose
  index is spelled through window_text.c `wf_at`, [r252 F14]).
- Trace: the `pc` decision writes the standard `MFTRACE SEL/ROW/END table=pc` records (`chosen=PC1` is "checked"). The
  define's close writes one `MFTRACE PCTX` record per stated context, whether checked or not (format under "The CHOICE
  table"). A trace build only. PCTX is the kit's record of what it CHECKED, and why not where not. [r252 F9] It joins
  the kit's FD slot=PRES record on (art, site, entry): FD prints `art= site= pred=` with the define handle and the
  pspans index (finder.c `fd_pres`), the same keys PCTX prints. pcrec's MFPRES line (memfn_sites.c `pres_record`) is
  ONE line per DEFINED site, keyed by pcrec's DelegSite id (`PRE`), with no handle and no entry index; PCTX joins it
  PER SITE only (the artifact's one PRE site). A per-entry join needs an entry column in unit 4's MFPRES append, which
  "Notes to main" asks for.

**(5) Not the same event: R-55's `MF_SITE_ABI` step (31) is its own, first; kit RM-1's walker-kind field is a later,
separate step. [FLAG-DEMOTE] is no longer in the way; register row 47's remaining trigger FIRES at LC-1a, and the
recommended answer is "considered, not bundled", with the trigger kept.**
- Two events, as flipcand's register row 47 defaults: R-55's step is on `mf_site.pspans` (the PRE site), kit RM-1's
  on the ADVANCE site (D211 DIS-5 (ii)). The priority note puts R-55 first, and R-54's design is not written. Bundling
  would hold main's unit 4 on it. Each step's reader list is found by grep in its own change (D94).
- [r251 O] [FLAG-DEMOTE] LANDED (D195 addendum 1, main 5a55e750e) and KEPT the memfn deny map one map
  (flag_demote_map.md: "Rows 15 and 47 are carried as before (... 47: the memfn deny map stays one map)"). Row 47
  stays open ([ARV-10-ONE-DENY] not started). So R-55 is not ordered against [FLAG-DEMOTE], and R-55's step is row
  47's next event.
- [r252 F19] Row 47 ([ARV-10-ONE-DENY]) also triggers on "the next MF_SITE_ABI layout event", and LC-1a's step is
  that event. That trigger is a BATCHING trigger: ARV-10 is itself an `MF_SITE_ABI` event (plan.md [ARV-10-ONE-DENY]:
  "kit (MF_SITE_ABI) + pcrec edit in the same commit"), so each seam step is the moment to weigh doing ARV-10 in it.
  The record's practice is to ANSWER a fired trigger and keep it: the row's first trigger ([FLAG-DEMOTE]'s opening)
  fired and was answered in [KIT-DENY-CLASS]'s status ("The kit (2026-12-15): ARV-10 is not in flight; when it opens it
  takes the lever channel, not an options row"), not re-worded. So the recommended answer (Q-2) is: FIRED at LC-1a;
  considered; NOT bundled, because bundling holds main's unit 4 on an unrelated design (the first bullet); trigger
  KEPT, so kit RM-1's seam step meets it again. Rev 1's re-wording proposal is WITHDRAWN. The answer is conditional on
  Q-4: if Q-4 is answered "test-only", ARV-10's lever channel is the deny's only home and ARV-10 is no longer
  unrelated (Q-2). The new options row also meets [KIT-DENY-CLASS]'s trigger (Q-3, also conditional on Q-4).

## Goals

Priority for conflicts: G1 > G3 > G2 > G4.

- G1 (every caller): no answer moves. Measure: G2's presence family with stated contexts against an independent
  scalar reference loop, 0 differences, and the expected CHOICE derived from stated facts (Q); pcrec's (b)1 gate
  (answer identity against libpcre2 on the corpus, `make test-axes`, the flip population). Margin: zero.
- G3 (the owner's `flip-recovery-bar`, D212): no regime slower than today beyond noise, judged per regime by
  flipcand_design.md's frozen verdict rule (x1.044 floor). A losing regime goes to the owner before any narrowing.
- G2 [r251 U, r252 F12] (bench users of DFA-hosted lookbehinds, [FLIP-LOSSES] (b)): the kit's render keeps the
  census's recovery. Measure: on each (b)1 cell of a pattern whose LC census C-b1 STATED under arm B1, arm B's
  instructions:u ratio B/A is at most the census's B1 ratio for the same pattern and regime times x1.044 (flipcand's
  floor). It is read as a goal reading, not a verdict. [r253 CHECKS-6] C-b1's census carries 16 patterns; LC is
  stated on 14, and B1 states it on 11 (docs/dev/lanes/flipcen_evidence/hand_lc.out.txt lists the 16; cells.out.tsv
  carries the 14; the 3 B1 gap patterns read x1.000 on all 8 cells). Each of the 16 is covered or excluded here, with its per-pattern B1 range over its 8 cells
  (command: per (pattern, arm) min/max of the `B/A` column of docs/dev/lanes/flipcen_evidence/cells.out.tsv; landmark
  kind from hand_lc.out.txt):
  - COVERED, member landmark (`precheck-assign-byte` + the loop): the eight K3 representatives `(?<=abc)z`,
    `(?<*abc)z`, `(?<=abc)x`, `(?<=aaa)b`, `(?<=aaaa)x`, `(?<=ab)x`, `(?<=a[bc])x`, `x(?<=ax)` (x0.425-0.921; dense
    and LIT x0.43-0.52, rare x0.82-0.83); and two K>0 handoffs with no gap alignment, `b?(?<=ab)c` (x0.398-0.838) and
    `(?<=ab)d|xd` (x0.738-0.844).
  - COVERED, run landmark (the FUNC body's tail): the control `(?<=foo)(?i)bar` at the default (x0.791-1.017; PC1 by
    P4 there, BODY `fn-pair`, no rung). It is the RUN render's only (b)1 goal reading.
  - EXCLUDED from (b)1's goal, with reasons: `(?<=ab)c?d` (member), `(?<=qz)x?a:` and `(?<=ab)\d{4,8}c` (both RUN
    sites): their LC has a gap alignment, so B1 states NOTHING (B1 = A, x1.000 on all 8 cells) and the kit renders
    nothing new under (b)1. Their B2 ranges (x0.415-0.850, x0.777-1.005, x0.886-1.004) are (b)2's, read only if V4 runs
    (b)1+(b)2 jointly. The control at `-fmemfn-simd`: PC2 by P4 (a SIMD rung), so no goal reading; the layer report
    counts it. `(?<=ab)c+` and `(?<!xc)x(?!ab)...`: LC EMPTY (flipcen item 2). `(?<=ab)(?<=b)c`: not among C-b1's 14.
    flipspike's B numbers (48-57%): a seed fact (`pv[256]` from the prime/seed/next tables), a different mechanism from
    a stated context, not a target of this note.
- G4 (maintainers): one home per question. One per-offset statement (the host's), one accessor per entry kind plus
  the head and landmark accessors (the second defined on the first, [r252 F1]), one context-chain writer, one
  below-candidate bound helper, one CHOICE table asked once per site. The unwidened entry (472 of 860 census entries carry no context) keeps today's bytes exactly. Every PC2 site
  keeps today's bytes exactly (gate R). Measure: emit_sweep byte identity with no context stated, at every unit; the
  PC2 identity gate on G2's widened sites.

Non-goals: the proof half ([MATCH-KNOWN], D161 add. 16, parked); a check at presence-only entries, on the set rest, or
on ON_MISS sites (an UNLOCK, U-a); a context to the RIGHT of an entry; any SIMD-layer check (D210; U-c), including at
a run landmark whose FUNC carries a SIMD rung (PC2 there, rule P4); context mass in the landmark admission or in any
pick (U-b); any public flag bit (`flip-flag-budget`).

## Today (premise test and numbers)

PREMISE TEST 1 (rev 0's, HOLDS; re-run by r251's premise, slots and evidence lenses): the composer REFUSES all three
widened shapes in `kit_presence_check` (compose.c), and the public port `mf_pres_ports` refuses them through it:

    gcc-16 -O1 -std=gnu11 -Imemfn/include -o $SC/premise docs/dev/lanes/landctx_evidence/premise.c build/libpcrec.a && $SC/premise
    A control: member z, omin 0 (today)          kit_presence_check: ACCEPTED | mf_pres_ports rc=0
    B member z, omin -3                          ... `omin` is below the attempt start ... | rc=-1
    C member z widened: terms -3..0 'abcz'       ... a member presence span is ONE term (`pspans`, PR-5) | rc=-1
    D control: run 'done' start 0 (today)        kit_presence_check: ACCEPTED | mf_pres_ports rc=0
    E run widened: 'item done' start -5          ... the run presence span's positions are occurrence-relative (`start` 0) | rc=-1

PREMISE TEST 2 [r251 A(i), the brief's premise test] HOLDS: precheck.c `landmark()` renders the member landmark of
`(?<=abc)z` without calling `verify_chain`. Commands:

    build/pcrec --features all -p rx -o $SC/abcz.c --pattern '(?<=abc)z'
    grep -n "_mf[0-9]*_q\|subject\[cand\|__body" $SC/abcz.c
    129: size_t handoff_position = ({ const void *rx_mf1_q = subject_length > search_from ? memchr(subject + search_from, 122, ...
    171: landmark_position = ({ const void *rx_mf1_q = subject_length > scan_position ? memchr(subject + scan_position, 122, ...
    PCREC_MF_ROUTE_TRACE=1 $SC/trb/pcrec --features all -p rx -o $SC/abcz_t.c --pattern '(?<=abc)z' 2>$SC/abcz.trace >/dev/null
    grep -o "MFTRACE [A-Za-z_]* table=[a-z_]*" $SC/abcz.trace | sort | uniq -c
       3 END table=arms / 184 END table=fd / 3 SEL table=arms / 184 SEL table=fd   (no SEL table=fn; REACH lines aside)
    grep -E "chosen=precheck|run_part_terms" $SC/abcz.trace
    MFTRACE END table=arms art=1 site=1 phase=define chosen=precheck_assign_byte ...   (and phase=use; no run_part_terms)

The text is `landmark()`'s own `<prefix>_mf<H>_q` memchr expression, at entry and at re-entry. No `subject[cand` and no
`__body` FUNC appear in the artifact. The trace shows no `SEL table=fn` walk. `verify_chain`'s callers are ofsskip.c's
BODY renders (`pair_body`, `memchr_body`, `every_pos_body`) and, through `ofs_verify_chain`, vrun.c's two FUNC renders
(`grep -n 'verify_chain(' memfn/src/*.c`: ofsskip.c 227, 372, 402, 422; vrun.c 617, 647). Each takes an `fn_in`,
which only ofsskip.c's `fn_define` builds for a render, after its `table=fn` walk. So `verify_chain` is never reached.
No `run_part_terms` record exists either: `wf_parts_prepare` does not run, because the site states no window and no
derived run part.

THE SIMD FACT [r251 B]:

    PCREC_MF_ROUTE_TRACE=1 $SC/trb/pcrec --features all -p rx -fmemfn-simd=x86-64 -o $SC/v.c --pattern '(?<=foo)(?i)bar' 2>&1 >/dev/null | grep -E "run_part_terms|END table=fn"
    MFTRACE END table=fn ... phase=define chosen=fn-pair ...                     (the BODY slot)
    MFTRACE END table=fn ... phase=define chosen=vrun-w16 ... moved_from=vrun-w32 (the PREFIX slot: a SIMD rung)
    MFTRACE run_part_terms art=1 site=1 part=0 hint=0 terms=0:RUN:3
    grep RX_MEMFN_FORMS $SC/v.c  ->  #define RX_MEMFN_FORMS "vrun@w16"   (at default: "none")

`vrun_applies` admits only a part of ONE RUN term (vrun.c:233, `if (p->nterm != 1 || p->plan_hint != 0) return 0;`).
The same command on `(?<=item )done` reads `chosen=fn-memchr` and PREFIX `chosen=none` (FORMS "none"), so the SIMD rung
depends on the run, as r251 found for its `(?i)` form.

PREMISE TEST 3 [r252 F1] (the head vs the landmark), at T in /Users/claude/pcrec/worktrees/landctx3, with
SC=/var/tmp/pcrec-claude/scratch/landctx3. Script and output committed: docs/dev/lanes/landctx3_evidence/f1_premise.sh
and f1_premise.out (`SC=$SC TREE=. sh docs/dev/lanes/landctx3_evidence/f1_premise.sh`). Per witness it runs
`PCREC_CAND_TRACE=1 PCREC_MF_ROUTE_TRACE=1 $SC/trb/pcrec --features all -p rx -o $SC/w.c --pattern P`, keeps the
define-phase `END table=arms` and `FD slot=PRES` records (link `vVpPmMoO`: verify, proof, members, order) and the
`req-handoff`/`req-gate`/`req-site` CANDTRACE records, then compiles P with build/pcrec and with the PLANT `rev1sub` (a
`git archive` copy in $SC/rev1sub whose `pres_layout_check` takes `head` from rev 1's landmark rule,
docs/dev/lanes/landctx3_evidence/f1_rev1sub.py, built with `make -s -j10 CC=gcc-16`):

| witness | handoff, row | today's HEAD (FD) | rev 1's rule gives | T | rev1sub (`mf_define` refusal) |
|---|---|---|---|---|---|
| `a.*z` | ON_MISS, `precheck`; gate `byte` | pred 0 `v1p0m1o0` (verified, order 0) | -1 (ON_MISS) | compiles | "no run is tested and a member is verified, yet no presence link is the HEAD" |
| `[a-c]z.{0,3}done` | ASSIGN, `precheck_assign`; gate `lead-optional`, site `run` | pred 0 `v1p0m1o0` (the LEAD); run pred 5 `v1p0m0o1` (tested) | the RUN entry (5) | compiles | "its first part is not the HEAD member its presence links lead with" (`span_byte` of the run's zeroed `term[0]`) |
| `z\w*done` | ON_MISS, `precheck`; lead + tested run | pred 0 the LEAD; pred 5 the run | -1 | compiles | "its run part (the FUNC part the kit derives) is not where the run's tested link orders it" |
| `(?<=item )done` | ASSIGN, `precheck_assign`; gate `none`, site `run` | none (members `v0`, unverified); run pred 4 `v1p0m0o1` | the RUN entry (4) | compiles | "its first part is not the HEAD member ..." |
| `(?<=abc)z` (control) | ASSIGN, `precheck_assign_byte`; gate `byte` | pred 0 `v1p0m1o0` | pred 0 (agrees) | compiles | compiles |

So rev 1's substitution fails `mf_define` on ON_MISS member heads, on every lead + tested-run site, and on the pure
run landmark too (`(?<=item )done`, R-55's own run example: no member is verified, so today's `head` is -1 and the
layout starts at the FUNC part, while rev 1's rule hands it the run). Only the byte landmark agrees. Today's HEAD is
the verified non-run entry with order 0 on every witness that has one, whatever the handoff; that is the question
`kit_pres_head` answers.

PREMISE TEST 4 [r253 PFX-1] (the emission order on the define sink), at T in /Users/claude/pcrec/worktrees/landctx4,
SC=/var/tmp/pcrec-claude/scratch/landctx4. HOLDS as r253 found: `run_comment`'s bytes precede every byte `fn_define`
writes, on the same sink.

    build/pcrec --features all -fcomments -p rx -o $SC/item.c --pattern '(?<=item )done'   (rc 0; header "abi 116")
    grep -n 'NECESSARY-RUN SEARCH\|rx_reqrun__body\|^static inline size_t' $SC/item.c
    183:/* [OPT-REQPOS] THE NECESSARY-RUN SEARCH: the first position >= `pos` at     (run_comment)
    189:static inline size_t rx_reqrun__body(const unsigned char *subject, size_t n, size_t pos)   (fn_define: BODY)
    203:static inline size_t rx_reqrun(const unsigned char *subject, size_t n, size_t pos)          (fn_define: selector)

The per-part order is precheck.c `precheck_define`'s (`grep -n 'run_cmp_prepare(art\|h->note(h->u, o, i)\|run_comment(h\|
ofs_fn_define(art' memfn/src/precheck.c` -> 269, 270, 272, 274 in `precheck_define`, 374 in `precheck_use`):
`run_cmp_prepare` (the run compare's helpers), pcrec's `note`, `run_comment`, then `ofs_fn_define`, whose BODY walk,
PREFIX walk and `fn_rungs` (P4's inputs) run inside it (ofsskip.c `fn_define`). So rev 2's "each define writes
`site_rec.pc` BEFORE its render reads it" was true of the FUNC render and FALSE of `run_comment`: a READ CYCLE. The
callers of `fn_define` (`grep -n 'fn_define\(_at\)\?(art' memfn/src/*.c` at T): precheck.c:274 (`precheck_define`),
ofsskip.c:962 (`ofsskip_define`, the OFS FIND arm), window_find.c:289 (`b_fn_define`, the window family), and the two
wrappers ofsskip.c:781 (`ofs_fn_define` -> `ofs_fn_define_at`) and :787 (`ofs_fn_define_at` -> `fn_define`). Facts the
split rests on (each a command at T):
- `fn_define` writes nothing to its sink before `fn_head`: `o` is READ once at the top (`o->simd_open &&
  o->simd_close`, into `fn_in.brackets`), and its first write is `fn_head(art, h, p, x.body_fn, o)` after the walks
  (`sed -n '790,830p' memfn/src/ofsskip.c`). The PREFIX walk's fit test (`ofs_fn_fits`) renders a helper into its OWN
  counting sink (`mf_sink c`, `fit_cmt_open` answers closed), never `o`.
- `run_comment` reads only its arguments (`h`, `p`, `i`, `whole`, `n`, `o`), no art state and no trace:
  `sed -n '/^static void run_comment/,/^}/p' memfn/src/precheck.c | grep -c 'trace\|MFTRACE\|art'` -> 0.
- scripts/emit_sweep.py already sweeps a `-fcomments` arm ([SWEEPARM]; `grep -n 'fcomments' scripts/emit_sweep.py`),
  so LC-0's byte identity covers the comment bytes on the corpus.

Other facts at T (each command run at the build tree):
- `MF_SITE_ABI 30` on main and the kit branch lane/memfn-r51 (`git show <b>:memfn/include/memfn.h | grep '#define
  MF_SITE_ABI'`); r251 checked 5 of 5 branches. `MF_MAX_BACK 8`, `MF_MAX_TERM 32`, `MF_CLASS_V 11` (`grep -n '#define
  MF_MAX_BACK\|#define MF_CLASS_V\|#define MF_MAX_TERM' memfn/include/memfn.h`).
- The artifact abi: 116 (`head -1 $SC/abcz.h`: "Generated by pcrec 0.2.0-beta (abi 116)").
- `MF_OPT_DENY` rows: 15 (`grep -c 'MF_OPT_DENY,' memfn/src/options.def`); registry.md §6¶8b's `memfn` section floor:
  16.
- The run's `start` bound: `start < -MF_MAX_BACK` is refused only by window_check.c `wf_check` (over `s->alts`, `grep -n
  'start. < -MF_MAX_BACK' memfn/src/window_check.c` -> :61). A pspans run meets only `pres_run_check`'s `start != 0`
  (compose.c). A member's offsets meet `pred_kinds`' `offset < -MF_MAX_BACK` (compose.c).
- Below-candidate bound writers today: generic.c `pred_test` (`cand >= d`, or `cand >= FL + d` under a floor),
  window_text.c `wf_lower` (the hoisted core bound's lower half, `C >= |clo|` or `C >= F + |clo|`), and window_text.c's
  three-way guard for a non-core position. pffind.c `pf_use_ok` holds a below-candidate FIND term to `floor` = `lo`'s
  text (`grep -n 'offset < 0\|>= %s + ' memfn/src/generic.c memfn/src/window_text.c memfn/src/pffind.c`).
- The census (flipcen_report.md C-b1): LC stated on 388 of 860 PRE entries. Lengths: 1: 145, 2: 123, 3: 66, 4: 22,
  5-8: 22, longer than 8: 10 (cut, 124 offsets lost to `MF_MAX_BACK`). Information bits EXACT 5,876, HULL 812 (`8 -
  ceil(log2 |S|)` per offset). 6 entries are all-256 (0 bits).

## The design

### The statement (unit LC-1a, the seam event, `MF_SITE_ABI` 31)

Facts pcrec states per presence entry, appended to today's rules (memfn.h `mf_pred`'s PRESENCE CLASS paragraph and THE
RUN paragraph are re-worded in the same change):
- MEMBER, widened: `nterm` = w + 1 (1 <= w <= MF_MAX_BACK). `term[0..w-1]` are the CONTEXT: `kind` MF_T_SET, `offset`
  -w + i (ascending, contiguous), `need` MF_OPTIONAL, a non-empty set, `table_ref` 0; `ppm_lo/ppm_hi` UNREAD on a
  context term (no kit reader, D77; review r256 F2).
  `term[w]` is the member's own term exactly as today (offset 0, one byte, its stated need). `omin` stays >= 0.
- RUN, widened: `alts[0].spans[0].start` = -w, `len` = w + L, `set[0..w-1]` the context, `set[w..w+L-1]` the run as
  today. `core` STATED, `core_lo` 0, `core_len` w + L. `verify` NO; `table_ref[j]` 0. `omin` keeps its meaning for
  position 0 (span index w). [r252 F2] THE RUN'S OWN LENGTH is L = `len + start` (= `len` - w). Today's rule "the run
  presence span is 2..MF_WSPAN_POS positions" (compose.c `pres_run_check`, `w->len < 2 || w->len > MF_WSPAN_POS`) is a
  fact about the RUN's own positions, which `kit_run_decide` and `run_part_terms` rely on. Under LC-1a it is restated
  over L: 2 <= L, and `len` = w + L <= MF_WSPAN_POS. Left as written it would read w + L: w = 1 with L = 1, and w = 2
  with L = 0, would pass, and with L = 0 the by-value own view's `set` would point past the host's `len`-entry storage
  (memfn.h: "`len` entries, HOST storage"). The cap stays on the whole span (the host storage is `len` entries).
  [r253 PFX-7] It CANNOT bind today: w <= MF_MAX_BACK 8 and pcrec's pre-check run is 32 or fewer (memfn.h, above
  `#define MF_WSPAN_POS 4095`; `grep -n '32 or fewer\|define MF_WSPAN_POS' memfn/include/memfn.h` -> 665, 666), so w + L
  <= 40. The KEPT `len > MF_WSPAN_POS` refusal is the guard; no cut rule is asked of unit 4 (a branch with no witness,
  D77, [MECH-REACH]). If pcrec's run cap is ever raised past MF_WSPAN_POS - MF_MAX_BACK, the refusal fires first and
  that change states its own rule. The kit never shortens a run.
  [r253 PFX-7] LC-1a's memfn.h hunk also re-words `mf_run_reply`'s invariants ("scan < n ...; ver_lo + ver_len <= n;
  n <= MF_WSPAN_POS"): the reply's indexes are the run's OWN positions (the by-value view's, "The readers raised") and
  its `n` is L, not the widened span's `len`. Every host reader indexes own positions today (pcrec over `ReqRun`, G2's
  run reader over `pt->at + j`), so no reader moves; the sentence is what keeps a widened-run G2 generator from setting
  `pt->at` to span index 0 instead of index w (off by w).
- BOTH: `ctx_exact` (new, `uint8_t`, appended LAST): bit i set iff offset -(i + 1) is EXACT. `ctx_exact` must be 0 on
  every predicate that is not a pspans entry. [r252 F16(c)] The clear checks are THREE, not two: compose.c
  `pres_pred_clear` and `pres_span0_clear` (the site's own `pred`, through `site_check`), and window_check.c
  `wf_old_fields` (a WINDOW site's host `pred`, which `site_check` never sees: compose.c's `define_sel` skips it where
  `wplan` is set, and `window_route` replaces `*s` with the kit's translated site). All three gain `ctx_exact`, each with
  a refusal witness. `wf_old_fields` has the same gap today for `omin` and `member_order` (`pres_span0_clear`'s other
  two fields); LC-1a closes them in the same hunk (pcrec zero-initializes both on every builder, so LC-1a's corpus byte
  identity is the check that pcrec never trips them). [SUSPECTED in r252, not run here: a hand-built window site
  stating `pred.ctx_exact` = 1 is the refusal witness that confirms it.]
- [r251 D, r252 F2] Refusals, each naming its field, each with a refusal witness in G2's refusal table. NEW checks:
  - a MEMBER context position's EMPTY set (D187: the entry would never hold; a pcrec bug, never a filter);
  - a member context term that is not OPTIONAL, not one position, not ascending-contiguous to offset -1, or offers a
    table;
  - a widened run whose `start` is below `-MF_MAX_BACK` (today nothing bounds a pspans run's `start` but `start != 0`,
    which LC-1a relaxes to `-MF_MAX_BACK <= start <= 0`);
  - a run whose OWN length L = `len + start` is below 2 (re-based from `len`). Witnesses: L = 0 and L = 1 at w = 1 and
    w = 2 (`start` -1 `len` 1, `start` -1 `len` 2, `start` -2 `len` 2, `start` -2 `len` 3);
  - `ctx_exact` bits at or above w (both kinds), and `ctx_exact` non-zero on a non-pspans predicate (the three clear
    sites above).
  KEPT run checks whose DOMAIN widens to the context indexes (already in `pres_run_check`, not new; their G2 witnesses
  move to a context index):
  - `len > MF_WSPAN_POS` (now w + L);
  - `core_lo != 0 || core_len != len` (now "the CORE covers the context");
  - an EMPTY set or a `table_ref` at ANY span index j < `len` (now context indexes included).
  A member's `offset < -MF_MAX_BACK` is already refused by `pred_kinds` (kept, not new). A full (256) context position
  is LEGAL: it states only the bound c >= w.
- UNWIDENED entries are today's statement byte for byte (w = 0, `ctx_exact` 0). Every reader goes through the
  accessors below.

### The readers raised (unit LC-0, before the seam, byte-identical)

- `kit_pres_run_span` [r251 E(a)]: returns the run's OWN-positions view BY VALUE, an `mf_wspan` with `start` 0, `len`
  L, `core_lo` 0, `core_len` L, and `set`/`table_ref` advanced by w. No arena, no signature change beyond the return
  type, and the accessor is asked per define and per `mf_ask` at no allocation. [r252 F16(d)] Three of the 4 callers
  hold the span as a (nullable) POINTER today (finder.c:815 and presence.c:261 through `run >= 0 ? ... : NULL`, both
  passing it on as `kit_wspan_at`'s `const void *` source [r253 PFX-8(c)] (finder.c:880, `kit_run_decide(...,
  kit_wspan_at, rs, rs->len, NULL)`); window_parts.c:143), so the edit is "hold a local
  view and pass `&v`", not only `->` to `.`. The run reply holds indexes only, so no pointer to the local outlives it.
- `kit_pres_member_term(p)`: a member's term at offset 0 (`term[nterm - 1]`). It is the only reader of a member's own
  byte. The 10 reads go through it.
- `kit_pres_ctx(s, i, out)`: entry i's context as a by-value view `kit_ctx { unsigned w; uint8_t exact; const uint8_t
  *set[MF_MAX_BACK]; }`, `set[0]` at offset -w. It is the ONE reader of a context, for both spellings (a member's
  terms 0..w-1, the run's span indexes 0..w-1). w is 0 on every entry before LC-1a.
- [r252 F1] TWO accessors for the part<->entry map, two questions, the second defined on the first:
  - `kit_pres_head(s, cls)`: "which entry is the HEAD part" (part 0), for ANY handoff and whether or not a run is
    tested: the non-run entry with `cls->pres[i].verify` and `cls->pres[i].order == 0`, or -1. It IS today's loop in
    `pres_layout_check` (compose.c: `if ((int)i != run && c->pres[i].verify) { member = 1; if (c->pres[i].order ==
    0) head = (int)i; }`), moved, not re-derived, so `pres_layout_check` reading it is byte-identical by construction.
    That entry is the landmark byte where no run is tested, and the [K82] LEAD (need = the span's own) in front of a
    tested run. finder.c's head rule is the WRITER of that order (it writes exactly one verified order-0 non-run
    entry, finder.c `fd_pres`) and stays. pcrec's `req_pres_head(s, cls, false)` (emit_dfa.c) is pcrec's MIRROR of
    THIS question (first such entry; the same entry, since the finder writes one). `pres_layout_check` reads
    `kit_pres_head` and nothing else for its `head`.
  - `kit_pres_landmark(s, cls)`: "which entry is the LANDMARK" (what `ret_pred` names), or -1, read off the class the
    presence decision wrote (`cls->pres[]`), never re-derived:
    - `ret_pred` names the FUNC part (`preds[ret_pred].fn_ref`): the run entry (`kit_pres_run(s)`); pcrec makes it the
      landmark exactly when the run is tested under a handoff (emit_dfa.c: `if (handoff) s->ret_pred = (uint8_t)np;`
      on the run part);
    - `ret_pred` is 0 and `preds[0]` is a byte part: `kit_pres_head(s, cls)` (pcrec: `if (handoff && !nrun)
      s->ret_pred = (uint8_t)np; /* the byte IS the landmark */`);
    - anything else (ON_MISS, `ret_pred` MF_NO_PRED, no pspans): -1.
    Its readers are `pc` (rule P1, THE ASK POPULATION), `precheck_define`/the FUNC's decide half `ofs_fn_decide`
    [r253 PFX-1] (which context to hand the render) and `kit_pc_close`. It is NOT read by `pres_layout_check`.
  LC-0's byte-identity gate names the witnesses of PREMISE TEST 3 (`a.*z`, `[a-c]z.{0,3}done`, `z\w*done`,
  `(?<=item )done`, control `(?<=abc)z`): each compiles at LC-0 with the same artifact bytes as at T, and the plant
  `rev1sub` (head := the landmark) is the check's proof that it can fail (4 of 5 refused at T).
- [r252 F16(a), r253 PFX-6] ONE signature per helper, written once here; every call below uses it. The kit's text
  primitives write into a `kb` (an arena buffer); a writer whose output is the SINK builds each piece in a `kb`
  TEMPORARY initialised on `art->a` (an out-of-memory `kb` is a `kit_fail`) and puts it to the sink, as verify_chain's
  `kit_set_test` branch does today (ofsskip.c `verify_chain`: `kb byte, test; kb_init(&byte, art->a); ...
  o->puts(o->u, test.p)`). So the sink writers take `art`:
  - `kit_back_bound(kb *b, const char *cand, unsigned d, const char *fl)` [r251 F]: the kit's one spelling of "a CORE
    read d below the candidate holds only if the candidate is at least d (above the floor)". It writes `cand >= d`, or
    `cand >= FL + d` when `fl` (a floor text) is non-NULL. generic.c `pred_test`'s negative-offset branch becomes its
    call (byte-identical; the caller keeps its own `used |= PARAM_FL`). At the context chain `fl` is NULL: PC1 serves
    no stated floor (THE FLOOR).
  - `int set_at(mf_art *art, mf_sink *o, const char *subj, const char *cand, int32_t d, const uint8_t *set)`:
    verify_chain's per-position SET spelling for a TABLELESS set, extracted: one `kb` index temporary holding `subj[` +
    `wf_at(&idx, cand, d)` + `]`, then `== b` for one member, else `kit_set_test(&test, set, idx.p)` into a second
    temporary; the result put to `o`. [r252 F14] The index is spelled through window_text.c `wf_at(kb *b, const char
    *c, int32_t k)` (already non-static), the kit's writer of "the candidate text at signed offset d" (`cand + d`,
    `cand - |d|`, bare at 0). That is a FAMILY with two identical members today, generic.c `at` (static, `long`) and
    window_text.c `wf_at` (`int32_t`), plus one-offs at window_find.c and vrun.c; `set_at` JOINS it through `wf_at`
    rather than becoming a third writer. Byte-identical for d >= 0 (verify_chain's `subject[cand + %d]` and
    `subject[cand]` are exactly `subject[` + `wf_at(cand, d)` + `]`). Folding generic.c `at` onto `wf_at` is the same
    cleanup as Q-7's and goes with it.
    [r253 PFX-4] VISIBILITY: `wf_at` is declared only in the window family's private header (`grep -n 'wf_at'
    memfn/src/window.h` -> 474 `#define wf_at MF_NS(wf_at)`, 489 the prototype), and ofsskip.c and generic.c include
    only kit.h (`grep -n '#include' memfn/src/ofsskip.c memfn/src/generic.c`). LC-0 MOVES the two lines (the `MF_NS`
    define and the prototype) from window.h to kit.h, beside `kit_set_test`'s (kit.h, `#define kit_set_test`); the
    definition stays in window_text.c, and every `window_*.c` still sees it (window.h includes kit.h). It is a
    window.h and kit.h edit, and a site of Q-10's list. Byte-identical: a declaration moves.
    [r253 PFX-4] verify_chain's OTHER index spellings after the extraction: its TABLE branch (`%s[subject[cand + %d]]`,
    ofsskip.c `verify_chain`) reads the SAME index temporary (`tbl[` + `subject[` + `wf_at` + `]` + `]`,
    byte-identical for d >= 0), so verify_chain spells the candidate index once, through `wf_at`, on all three set
    branches; a context position never offers a table, so `set_at` has no table branch. Its RUN branch
    (`run_cmp_render(art, t, "subject + cand", t->offset, o)`) passes a pointer base and an offset, the run compare's
    own interface (runcmp.c), and stays a NAMED one-off: a context never holds a RUN term.
    [r253 PFX-5] THE MEMBERSHIP FAMILY ("is the byte at candidate + d in set S", index plus test) is a second family
    beside the index family. Its LEAF is one writer, `kit_set_test` (generic.c, declared in kit.h; a tableless exact
    test). Its CHOOSERS (which spelling a position takes: one-member compare, a table, or the leaf) are three at T:
    window_text.c `wf_member` -> `wf_member_of` (the window plan's per-position table, `rc->used` bits), generic.c
    `member_test` (pcrec's member hook, else the leaf) and ofsskip.c `verify_chain` (one-member compare, the term's
    `table_ref`, else the leaf). `set_at` is verify_chain's chooser EXTRACTED, and verify_chain calls it, so the count
    stays three: it is not a fourth. It is not `wf_member` because `wf_member` takes a `wf_rc` (a window PLAN, its
    `off[]`/`table[]` per plan index and its `used` bits); a context has no plan and no table. Unifying the three
    choosers is not this note's (their table sources differ by kind); it is named in Q-7's register row.
  - `int kit_ctx_chain(mf_art *art, mf_sink *o, const char *subj, const char *cand, const kit_ctx *ctx)` (ofsskip.c,
    beside `verify_chain`): one `kb` temporary `bnd`, `kit_back_bound(&bnd, cand, ctx->w, NULL)` put to `o`, then, for
    d = w..1, ` && ` and `set_at(art, o, subj, cand, -(int32_t)d, ctx->set[w - d])`.
- What the kit derives (never stated): w, each position's information bits, the check order and form.

### The landmark, the order and the decision [r251 A, B]

THE SHAPE, in three lines:
1. The context stays in the landmark ENTRY. The kit maps `ret_pred` to that entry through `kit_pres_landmark` and
   reads its context through `kit_pres_ctx`. `preds[0]`, the derived run part and every rendered term are never
   widened.
2. `pc` is asked ONCE per site that has a landmark entry with a stated context (THE ASK POPULATION [r253 PFX-2]), at
   define, at the first point where its last input is fixed: after the render row, and for a FUNC after its BODY and
   PREFIX walks, which [r253 PFX-1] the FUNC define's DECIDE half runs BEFORE anything of the part is printed. Its
   outcome is recorded on the site record, and every render and comment reads only that record, after it is written.
3. The ONE context-chain writer, `kit_ctx_chain`, takes the subject and candidate spellings as parameters. It is
   called by `landmark()` (part 0 only) and by `verify_chain`'s tail (the FUNC's scalar BODY rows only).

THE EVALUATION ORDER at `mf_define` (compose.c `define_sel`, today's order, unchanged up to step 4):
1. `window_route` -> `wf_parts_prepare` writes the derived run part's terms from the OWN-positions view. No context is
   written; `run_part_terms` emits the same `MFTRACE run_part_terms` record as today.
2. `site_check`, then `select_arm` picks the RENDER ROW. It reads `preds` only, which carry no context, so the gate's
   classes (NONNEG, never CL_BACK) and every row's predicate answer exactly as today. This removes r251's circularity:
   the row is picked on facts the context cannot change.
3. `kit_class`, `fd_pres` (the presence links; firewall: no context), `pres_layout_check` (its `head` through
   `kit_pres_head`, today's loop moved, [r252 F1]; it never reads `kit_pres_landmark`).
4. `row->define` (compose.c `row->define(art, h, def, file_scope)`) [r253 PFX-1]:
   - the MEMBER landmark: precheck.c `precheck_define` asks `pc` where `byte_landmark(s)` holds (the row is
     `precheck_assign_byte`; part 0 only), before its per-part loop. Its one render, `landmark()`, runs at the USE
     (`precheck_use`), after the define has closed; no define-sink writer reads this decision.
   - the RUN landmark: for the FUNC part that `ret_pred` names, `precheck_define` runs, in this order: the FUNC's
     DECIDE half (`ofs_fn_decide`: the BODY walk, the PREFIX walk and `fn_rungs`, then the `pc` ask with the chosen
     BODY row and rung count; it writes `site_rec.pc` and sets the plan's `fn_in.ctx` to the context view iff PC1);
     then `run_comment` (a READER: it prints the form `site_rec.pc.row` names, TEXT FACTS); then the FUNC's RENDER half
     (`ofs_fn_render`, a READER through `fn_in.ctx`). THE FUNC DEFINE'S TWO HALVES, below, is the split.
   Each ask writes its decision into `site_rec.pc` (THE RECORD) BEFORE any reader runs, PC1 or PC2. THE READERS OF THE
   RECORD and their order on the sinks (r253's lesson 1: every writer on the sink, in emission order):
   - DEFINE sink, per FUNC part: `run_cmp_prepare`'s helpers (no reader), pcrec's `note` (no reader), [DECIDE: the
     ask, no bytes], `run_comment` (reads `row`), the BODY helper / level blocks / selector (read `ctx` through
     `fn_in.ctx`; `pctx-rung-checked`'s assertion reads `rungs`).
   - USE sink: pcrec's `note`, then per part `run_line` (no reader: the FUNC call is the same call), `landmark()`
     (reads `row` and `ctx`), `gate()` and `set_rest()` (no reader: PC2 by role).
   - after `row->define`: `kit_pc_close` (reads `decided`), then PCTX (reads every field).
   No reader precedes its writer on any sink: the cycle r253 found (PREMISE TEST 4) is removed by construction, not by
   a sentence. Plant `pctx-comment-before-decide` targets its return.
5. NEW, after `row->define`: `kit_pc_close(art, h)` reads `site_rec.pc`. [r252 F3, r253 PFX-2] It asks `pc` ONLY on a
   site in THE ASK POPULATION whose `site_rec.pc.decided` is 0, that is a landmark site whose render row is not a
   landmark row (`generic`, by the deny, `on_miss_leaves` 0 or a stated floor), with that row as the render and
   BODY/rungs "none", and records the result the same way. So `pc` is asked exactly once per site of THE ASK
   POPULATION and on no other site, and a decision made in the FUNC's decide half (P4's `why=rung`, `body=fn-pair`,
   `rungs=1` for `(?<=foo)(?i)bar` at `-fmemfn-simd=x86-64`) is PRINTED from its record, never re-derived from a
   "none" input (which would print `why=body` and undercount the layer report's `why=rung` population). The close then
   writes one PCTX record per entry with w >= 1 on EVERY site, asked or not: the landmark's decision from the record,
   and PC2 `role=lead|rest|presence|test` for every other entry, read off the class with NO ask (`why=role`).

THE ASK POPULATION [r253 PFX-2]: `pc` is asked on exactly the sites where `kit_pres_landmark(s, cls) >= 0` AND that
entry's context is stated (`kit_pres_ctx(s, landmark).w >= 1`); landmark-bearing sites are ALL_PRESENT sites with
`npspan` (`kit_presence_check` refuses pspans elsewhere). Every other site (`site_rec` is zeroed on every define,
compose.c `memset(r, 0, sizeof *r)`, so "undecided" alone would be every OFS FIND, `pf_*`, `runcmp`, `generic` and
window site of every art) is NEVER asked and writes no `SEL/ROW/END table=pc` record: an ON_MISS site and a
window-family plan have no landmark (`kit_pres_landmark` -1), and a landmark with w = 0 has nothing to decide. So
before unit 4 (nothing stated) the corpus asks `pc` NOWHERE, its trace carries no `table=pc` record, and rows.tsv's
PC1/PC2 REACH comes from G2 alone. P1 below is the ask's precondition, checked by the caller before the walk; the
walk's rules are P2-P4.

THE FUNC DEFINE'S TWO HALVES [r253 PFX-1, shape (i), CHOSEN by the kit manager; unit LC-0, byte-identical]:
- `ofs_fn_define`'s body today (`fn_define`, ofsskip.c) splits at the line between the walks and the first sink write
  (`fn_head`). Shape (ii) (print the comment after the function) moves PC2 bytes; shape (iii) (buffer the comment)
  adds a sink mechanism; both were rejected in the ruling.
- DECIDE, `int ofs_fn_decide(mf_art *art, uint32_t handle, const mf_site *site, const mf_hooks *h, const mf_pred *p,
  const char *fn, const mf_sink *o, int ask, fn_plan *pl)` (LC-0 lands it WITHOUT `ask`, which arrives with the
  table at LC-1b: no parameter ahead of its reader, D77): builds `pl->x` (`fn_in`; it READS `o->simd_open &&
  o->simd_close`, nothing else of the sink), names `<fn>__body`, walks the BODY slot (`fn_select(..., FN_BODY)`),
  writes `site_rec.fn_pick` and `art->fn_body` as today, walks the PREFIX slot and `fn_rungs` (whose fit test renders
  into its own counting sink), and names the rungs' helpers (`fn_level_name`). From LC-1b, where `ask` is set, it then
  asks `pc` (P2-P4 over the render row, `pl->body`, `pl->nr`), writes `site_rec.pc`, and sets `pl->x.ctx` iff PC1. It
  writes NO byte to the sink.
- RENDER, `int ofs_fn_render(mf_art *art, const mf_hooks *h, const mf_pred *p, const char *fn, const fn_plan *pl,
  mf_sink *o)`: `fn_head`, `body->render`, the level blocks in ascending order, `fn_selector`, `fn_note_form`, exactly
  today's tail of `fn_define`.
- `fn_plan` (kit.h, beside `fn_in`): `{ fn_in x; const fn_row *body; const fn_row *rung[MF_NLEVEL]; const char
  *names[MF_NLEVEL]; unsigned nr; }`, today's locals of `fn_define` gathered. It lives on the caller's stack between
  the two calls (one FUNC part at a time), never on the art: a few hundred bytes, under the R-28 4 KB frame bar.
- `ofs_fn_define` and `ofs_fn_define_at` KEEP their signatures and become `ofs_fn_decide(..., ask = 0, &pl)` then
  `ofs_fn_render(..., &pl, o)`, back to back.
THE BYTE-IDENTITY STATEMENT over EVERY caller of `fn_define` (found by `grep -n 'fn_define\(_at\)\?(art'
memfn/src/*.c` at T, PREMISE TEST 4):
- ofsskip.c `ofsskip_define` (the OFS FIND arm, through `ofs_fn_define`) and window_find.c `b_fn_define` (the window
  family, through `ofs_fn_define_at`): they run the SAME statements in the SAME order as today (decide then render,
  nothing between), with `ask` 0, so they never reach the `pc` ask. Identical sink bytes and trace records by
  construction.
- precheck.c `precheck_define` (the one reordered caller): it calls `ofs_fn_decide` (from LC-1b with `ask` set only
  on the part `ret_pred` names, on a site of THE ASK POPULATION) BEFORE `run_comment` and `ofs_fn_render` after it. The move crosses exactly
  ONE call, `run_comment`, which reads no state the decide half writes and writes no trace record, while the decide
  half writes no sink byte (PREMISE TEST 4). `run_cmp_prepare` and `note` keep their place before both, so the sink's
  bytes and the trace stream's record order are both unchanged. The one observable difference is on a FAILING define
  (the BODY slot's floor `kit_fail`): the refusal now comes before the comment text is written rather than after; a
  refused define refuses the art either way (pcrec exits non-zero, "the memfn kit refused a site"), so no artifact
  byte depends on it.
- LC-0's gate (Units): emit_sweep both bases, its `-fcomments` arm included (the comment bytes on every corpus FUNC
  part); the `-fcomments` artifact of `(?<=item )done` byte-equal to T's (PREMISE TEST 4's command); the trace
  build's MFTRACE stream for the PREMISE TEST 3 witnesses record-equal to T's; G2's window passes green. Plant
  `pctx-split-order` (render before `run_comment`, rev 3's halves in shape (ii)'s order) must red the `-fcomments` arm
  and the `(?<=item )done` compare: the identity check can fail.
- [r254 FIXIND-4] LC-0's gate also names the mech rows S691, S692 and S695: their SAB_BEFORE anchor is `    if (fn_head(art, h, p, x.body_fn, o) || body->render(art, h, &x, o)) return -1;`, today's first sink write of `fn_define` (ofsskip.c), exactly the split line (S695's SAB_AFTER also spells the decide-half locals). Check: `grep -l 'fn_head(art, h, p, x.body_fn, o) || body->render' tests/mech/sabotages/*` at T lists exactly S691_fn_unrouted.sh, S692_fn_body_holds_if.sh and S695_fn_helper_below_selector.sh. Re-anchoring them at the render half's first write (same intent) is PART OF LC-0'S BUILD, and each is shown DETECTED in LC-0's commit; `python3 scripts/m6read_check_sab_anchors.py` is run there. S728's anchor (`if (nr) fn_note_form(art, rung, nr);`) survives. Q-10's LC-0 list gains the three rows if the S24 addendum lists checks.

THE RULES of `pc` (a first-match table in the kit's standard shape, its input `pc_in` = {site, landmark entry, its
`kit_ctx`, the art's denies, the render row id, the FUNC's BODY row id and rung count, or none}):
- P1 (stated): PC1 needs a landmark entry (`kit_pres_landmark` >= 0) with w >= 1. [r253 PFX-2] It is THE ASK
  POPULATION's test, checked by the asker before the walk, so a walk never sees it fail; the table's rows test P2-P4.
- P2 (deny): PC1 needs `--memfn=no-pres-ctx` absent.
- P3 (render) [r251 A, the widened admission restricted to part 0]: PC1 needs the render row to be
  `precheck_assign_byte`, whose kept part is part 0 (`byte_landmark`: `ret_pred == 0`, a byte part), or
  `precheck_assign`, whose kept part is the FUNC part. Under `--memfn=no-precheck-assign-byte` the member site goes to
  `generic`, which renders `preds` only: P3 fails, PC2, and PCTX says `render=generic why=render`. That is now TRUE by
  construction: rev 0's `generic`-renders-negative-terms contradiction cannot arise, because no negative term is ever
  in `preds`. [r252 F8] The render row is the ARMS walk's, decided by its STATED inputs: the handoff, `on_miss_leaves`
  (every precheck row serves `[FLD_on_miss_leaves] = CM(YES)`, precheck.c:442, so a site with `on_miss_leaves` 0 is
  `generic`'s), the deny set (`no-precheck-assign-byte`, the one precheck deny row), the rows' `[FLD_denies]` cell (`CM(NONE)
  | CM(RUN_OVERLAP)`, precheck.c:444) and their floor cell (THE FLOOR). Any of them sending the site to `generic` makes
  P3 fail, `why=render`.
- P4 (body and rungs) [r251 B]: at a run landmark, PC1 needs the BODY row to be one of `fn-memchr`, `fn-pair`,
  `fn-every-pos` (scalar) AND the PREFIX walk to have chosen no rung. Where the FUNC carries a SIMD rung (vrun-w16/w32,
  or the lever-only mfind-w16/w32), or its BODY is `fn-mfind`, the site is PC2 at EVERY level. The scalar body checks
  nothing either, so every level's helper and the body return the same candidate (one function, one answer per
  level). PCTX says `why=rung` or `why=body`.
- PC1 holds iff P1-P4 hold; PC2 always holds. Each row carries its gate contract. PC1's `uses` is the hooks its
  render reads (`s`, `n`, `lo`, `result` for the member; none beyond the FUNC's for the run).
- THE FLOOR [r252 F4]: PC1's reads go below `pos` down to 0, which is right only where the host states no floor (§14.7
  default; pcrec states none at OFS/PRE, rev 0's premise, held by r251). The decline of a stated floor has ONE home,
  and it is not `pc`: the KEPT `[FLD_floor] = 0` cells of the render rows P3 admits (precheck.c:457, PRECHECK_SERVES, in
  both `precheck_assign_ct` and `precheck_assign_byte_ct`) and of the FUNC's BODY rows (ofsskip.c:1106,
  FN_BODY_SERVES). [r253 PFX-8(a)] compose.c `select_arm` checks the PRECHECK rows' cell at define BEFORE
  `row->define`, and `mf_use` re-checks it at the use (`gate_check(r->arm->ct, ...)`, the precheck row only); the
  FN_BODY_SERVES cell is read by `fn_select`'s BODY walk INSIDE `row->define` (the decide half). The precheck cell
  declines first, so a site stating a floor reaches `pc` only as `render=generic` (P3, `why=render`). A `[FLD_floor] = 0` cell
  on PC1 could never decline (rev 1 claimed it did); rev 2 DROPS it (PC1's `serves` leaves `floor` MF_ANY), so the
  rule lives once. The kept cells' comments become its statement ((3) of the answers: "reads nothing below 0; serves
  no stated floor"). PCTX's `why` has no floor token, consistently.
- PCTX's `checked` mask is all w bits under PC1 and 0 under PC2, read off the recorded decision that the renders
  themselves read. So PCTX cannot say "checked" for a text that does not check, except through a defect the
  `pctx-trace-lies` plant targets.

THE RECORD [r252 F3]: kit.h `site_rec` today holds `fn_pick` (the define's record of its BODY walk) and no decision,
reason, body row or rung count (`nr` is a local of `fn_define`; `art->fn_body` is art-level). `site_rec.pc` is its
SIBLING, a small BY-VALUE record on EVERY site (zero = undecided): `{ uint8_t decided, row, why, render, body, rungs,
checked, entry; const kit_ctx *ctx; }`, written by whichever of `precheck_define`, the FUNC's decide half (`ofs_fn_decide`,
[r253 PFX-1]) or `kit_pc_close` asks `pc`.
`row` is PC1/PC2 [r254 FIXIND-5]: its values are 1 = PC1 and 2 = PC2, and 0 is RESERVED for "undecided" (never PC1's encoding), so a reader that runs before the decide half sees 0 and not a form, and plant `pctx-comment-before-decide` can fail; `why` the PCTX token, `render`/`body` row ids, `rungs` the rung count, `checked` the mask, [r257 CONTRACT-1]
`entry` the landmark's `pspans` index (PCTX's `role=landmark` keys on it). PCTX prints the landmark's `render=` from
the record's `render` (another entry's `render=` is the site's arm, which asks nothing), so a wrong recorded row is
visible to PCTX and to rows.tsv's PC2 signature. Only under
PC1 does the define also copy the `kit_ctx` (w <= 8 sets of 32 bytes) into one arena allocation (`ctx`, never per
ask); `precheck_use`, `run_comment` and the FUNC's render half read only the record and that copy, never host
storage at use. `site_rec` regrowth (compose.c's
memcpy) keeps the by-value record and the arena pointer valid (held by r252's fixind lens).

`mf_ask` does not ask `pc` [r251 A(iv)]: its last input (the FUNC's rungs) is fixed only inside the define, and nothing
of the decision crosses up (`MF_CLASS_V` stays 11). The trace build's §4.5 re-ask compares classes, which `pc` does not
touch.

### The ASSIGN semantics and the read bound

Let E be the landmark entry (`kit_pres_landmark`), c its candidate (its position 0), w its context length, S_-d its
set at offset -d, and `cfloor` today's candidate floor (`lo` for a member; `kit_run_floor`'s `max(0, lo + omin)` for
the run). Under PC1 the ASSIGNed result is the least c with `cfloor <= c < n` at which E's own positions hold as today
AND c >= w AND s[c - d] is in S_-d for every d in 1..w. No such c is a MISS (NOMATCH), as today. [r253 CHECKS-1] As
today, the use then tests every VERIFIED member other than the landmark for presence in `[lo, n)` (`gate()` for a part
0 not kept, `set_rest()` for the rest), and an absent one is a MISS whatever c is; the context never enters those
tests (PC2 by role). [r257 SOUND-1] A TESTED run that is not the landmark (a member landmark beside a run the site
tests) gates from its own run floor, the window `[max(0, lo + omin), n)` (`kit_run_floor`), not `[lo, n)`; it has no
context (PC2 by role) and its test is today's. Under PC2 it is today's result. This is §14.5's RETURN/ASSIGN rule with the context terms OPTIONAL. A form that tests a SUBSET of the positions
is also sound (a superset of candidates), but the first form tests all w, and gate S(a) holds it to all w.

Reads, at a hit c (c < n, the find's own invariant):
1. Above: every context read is s[c - d] with d >= 1, so below c < n.
2. Below 0: the chain tests `c >= w` FIRST (size_t, no wrap). If it fails, the hit is rejected and the find resumes at
   c + 1. If it holds, c - d >= c - w >= 0 for every d.
3. Between 0 and `lo`: legal (R-55: "Reads at or above 0 but below the attempt's `lo` are legal"). The PRE site states
   no `floor`, so the kit's lower read limit is §14.7's default "0", and PC1's contract declines a stated floor. r251's
   sound lens confirmed these reads are REQUIRED ("floor = `lo`" splice: 3 diffs, min witness "abcz" START 3).
4. `omin` bounds the candidate (offsets >= 0), never a context read: `kit_run_floor` is applied to c, and c - d may lie
   below it.
5. Re-entry: pcrec calls the same site with `lo` = `scan_position`; the same rules hold with that `lo`.
Who owns what: the kit owns returning exactly that c. Why skipping a context-failing hit is sound for pcrec's DFA
handoff and re-entry is pcrec's obligation (flipcand H2; T-WIN, T-RESTART).

THE BOUND'S HOMES [r251 F]: "a CORE read d below the candidate fails when c < d (or c < floor + d)" is ONE rule
(memfn.h THE CORE RULE; §14.7), spelled today by generic.c `pred_test` (per term) and window_text.c `wf_lower` (the
hoisted lower half for a core stretch). The context chain's `c >= w` is `wf_lower`'s form: one compare, valid because
the stretch is contiguous core. It is NOT a third spelling: it calls `kit_back_bound`, the helper LC-0 extracts from
`pred_test`. Moving `wf_lower` onto the same helper would make it one writer. window_text.c is outside both
architecture notes' site maps, so that move is Q-7, not this note's. [r252 F15] A third spelling of the same FLOOR
HALF sits inside a DIFFERENT rule: window_text.c `wf_pos_test`'s three-way guard for a NON-core position (`C < d ||
(C >= FL + d && ...)` under an EXPR floor, window_text.c:158/:160 [r253 PFX-8(b)]), where off the subject PASSES. It is a NON-member of
the core-bound family (its rule differs: a non-core read below the floor is not a failed candidate), and only its
`C >= FL + d` text coincides. [r253 PFX-8(b)] Its guard is window_text.c:158 (`(C < d || `) and its floor half :160
(`(C >= FL + d && `) (`grep -n '(%s < %d || \|>= %s + %d && ' memfn/src/window_text.c`). Q-7's cleanup names it as
such and leaves it. [r252 F14] The INDEX spelling ("the candidate at signed offset d") is a separate family,
`wf_at`/generic.c `at`, which `set_at` joins ("The readers raised"). [r253 PFX-5] So is the MEMBERSHIP test (three
choosers over the one leaf `kit_set_test`), which `set_at` joins as verify_chain's own chooser, extracted ("The
readers raised").

Why the presence check reads below `lo` while a context-stop FIND may not: there are not two readings of §14.7. The
rule is "reads are bounded by the STATED floor, else by 0", and the two sites differ in what the host states.
pffind.c's FIND row is held to `floor` = `lo`'s text, because pcrec states that floor at the FIND sites it routes
there (`pf_use_ok`: "a term below the candidate needs `floor` to be lo's text"). The PRE site states none, so 0
applies. If pcrec ever stated a floor at PRE, PC1's contract would decline it (PC2), never read below it.

### The CHOICE table `pc`, its deny, its firewall, its homes

- A first-match table walked by `kit_walk` (as finder.c's and ofsskip.c's are), rows PC1 `ctx-check` and PC2
  `ctx-skip`, rules P2-P4 above, asked once per site of THE ASK POPULATION (P1: a landmark entry with w >= 1) at
  define, and on no other site [r253 PFX-2] (never by `mf_ask`). Home: presence.c
  (a site in flipcand_arch's branch-B map, beside the accessors).
- THE DENY: `--memfn=no-pres-ctx` (PROPOSED name), an `MF_OPT_DENY`, `MF_B_ANY`, `MF_L_SCALAR` row in memfn/src/
  options.def, in the SAME commit as the render (D147 add. 9, D144 item 4); denied, P2 fails. Caller-facing under
  D195's rule: the check can be slower on real input, since hits whose contexts mostly hold pay it. The census control
  `(?<=foo)(?i)bar` read x1.014-1.017 on its chunk cells, under the floor. No pcrec flag bit (`flip-flag-budget`).
  [r252 F18] The deny's CHANNEL is Q-4's to rule, and this bullet is written for reading (A) of Q-4 (a caller-facing
  `--memfn=` row born at LC-1b). Under reading (B) (a test-only lever, D195's "Every other lever is test-only") the deny
  is not an options.def row and not a `--list-axes` row: it waits for ARV-10's lever channel, and the enumerating
  checks (a)-(c) and (e) do not apply (Q-4 states what each reading commits).
- THE FIREWALL (one axis, G4): no context position enters P2, P3, P4 (finder), the run decision, the landmark
  admission, the FD links, `mf_class.run`, `proof[]`/`proven0`/`proven_prev`, `pres_proof`, or any rendered part's
  terms. The context changes WHICH HIT the landmark keeps, nothing else. A G2 control holds it: `mf_ask`'s class and
  `mf_pres_ports`' picks are identical with and without a stated context, exact or hull marks either way.
- WHY NOT AN FD SLOT [r251 G / SLOTS-6]: finder.c's `fd_pres` (slot FD_PRES, rows P0/P2/P3/P4/P9) is the incumbent
  per-presence-span table. Its decisions are PROVEN presence links on the OFF layer ("a presence link is a PROVEN fact",
  finder.c's PRES header). They enter `mf_class` and cross up to pcrec's layout, and `mf_ask` walks them quietly. A
  context check is a FILTER: it is proven nothing, must cross up nothing (the firewall), and has an input (the FUNC's
  rungs) fixed only inside the define. A slot of `fd_table` would put the filter on the proof path the firewall keeps
  it off, and make `mf_ask` answer a question it cannot answer.
- WHY A PCTX RECORD [r251 G / SLOTS-7]: FD slot=PRES is printed inside `fd_pres` (define step 3), before `pc`'s inputs
  exist (step 4). Appending `pc`'s columns would need the FD record written later, or twice. PCTX is written once, at
  the define's close. It carries only facts FD does not (w, exact, bits, row, checked, render, body, rungs, why), and
  joins FD slot=PRES on (art, site, pred=entry).
- PCTX's format (trace_format.md gains it at LC-1a, PC2 only; LC-1b adds PC1):
  `MFTRACE PCTX art=A site=H entry=I kind=member|run role=landmark|lead|rest|presence|test w=W exact=E bits=B
  pbits=b1,..,bw row=PC1|PC2 checked=MASK render=ROW body=ROW|- rungs=N why=-|deny|render|body|rung|role`.
- INFORMATION BITS [r251 V], one definition, the census's: a position's bits are `8 - ceil(log2 |S|)` (one member 8, a
  2^k cube 8 - k, all-256 0). `pbits` lists them per position, `bits` is their SUM. The sum overcounts correlated
  positions (`(?<=aa)`), and it is a uniform-prior measure, not a pass mass. It is printed, and read by no decision
  (no narrowing form is proposed, W).

### The render at the scalar layer (unit LC-1b)

ONE writer of the context check: `kit_ctx_chain(art, o, subj, cand, ctx)` (ofsskip.c, beside `verify_chain`;
signatures once, under "The readers raised" [r252 F16(a), r253 PFX-6]). It writes `kit_back_bound(&bnd, cand, w,
NULL)` into its `kb` temporary and puts it to `o` (`fl` = none: PC1 serves no stated floor), then, for d = w..1
(ascending offset, the pattern's own order), `&& ` and `set_at(art, o, subj, cand, -d, S_-d)`. It is called from
exactly two places:
- MEMBER LANDMARK (precheck.c `landmark()`, part 0 only, reached only where `byte_landmark` holds). Under PC1 (the site
  record says so) the kept `memchr` becomes a loop; under PC2 the text is today's, byte for byte. The admission
  predicates (`single_byte`, `byte_landmark`, `precheck_parts`) do not change: `preds[0]` is still one byte. Shape for
  `(?<=abc)z` at entry (illustrative; the exact spelling is the build's, with the `<prefix>_mf<H>_*` names
  `landmark()` already uses):

        size_t handoff_position = ({ size_t rx_mf1_c = search_from; for (;;) {
            const void *rx_mf1_q = subject_length > rx_mf1_c ? memchr(subject + rx_mf1_c, 122, subject_length - rx_mf1_c) : NULL;
            if (!rx_mf1_q) { rx_mf1_c = subject_length; break; }
            rx_mf1_c = (size_t)((const unsigned char *)rx_mf1_q - (const unsigned char *)subject);
            if (rx_mf1_c >= 3 && subject[rx_mf1_c - 3] == 97 && subject[rx_mf1_c - 2] == 98 && subject[rx_mf1_c - 1] == 99) break;
            rx_mf1_c++; } rx_mf1_c; });

  The re-entry use (`landmark_position`, from `scan_position`) is the same text with its hooks. `gate()` (part 0 not
  kept) and `set_rest()` (the rest's loop) never call the writer: a context on a non-landmark entry is PC2 (`role=`).
- RUN LANDMARK (the derived run part's FUNC, ofsskip.c). `run_part_terms` is UNCHANGED: it writes the run's own terms
  from the own-positions view, so the part `vrun_applies`, `ofs_fn_applies`, `run_part` and `run_comment` read is
  today's part [r251 B, C, E(b)]. Under PC1 (`fn_in.ctx` set, P4 held: a scalar BODY row and no rung),
  `verify_chain` appends `&& (` + `kit_ctx_chain(art, o, "subject", "cand", ctx)` + `)` after its own chain, inside
  the render half (`ofs_fn_render`), which runs after the decide half wrote the decision [r253 PFX-1]. The BODY row's scan, upper
  guard (`maxk`, `max_reach`: context offsets are not terms) and table parameters (context positions carry no table)
  are unchanged.
- THE SIMD LAYER [r251 B]: "keep the context out of the part vrun admits" is the decision. The derived part never
  carries it, so `vrun_applies` admits exactly the sites it admits today, and `RX_MEMFN_FORMS` does not move at
  `-fmemfn-simd`. The cost is stated: a run landmark whose FUNC carries a SIMD rung checks no context at any level (P4,
  PC2 `why=rung`). `(?<=foo)(?i)bar` at `-fmemfn-simd=x86-64` is such a site; at the default it is PC1. A SIMD-layer
  check is U-c. The layer report (evidence table) reports these sites. The lever-only mfind rows render through
  `ofs_verify_chain`, which never sees a context, because `fn_in.ctx` is NULL wherever a rung exists. A define-time
  assertion (`fn_in.ctx` implies a scalar BODY row and zero rungs, a `kit_fail`) makes the rule a checked fact, and
  plant `pctx-rung-checked` targets it.
- Not rendered in this request (PC2 by construction, each with its PCTX `why`): a non-landmark entry's context, ON_MISS
  sites, the generic row, a window-family plan, any FUNC with a SIMD rung or a non-scalar BODY.
- TEXT FACTS [r251 C, r252 F5]. Rev 1 argued that no comment byte moves because `run_comment`'s sentence stays true.
  That held only for the "may begin" branches. `run_comment` (precheck.c) prints "may begin" in its scan-less,
  `nterm > 1` and stretch branches, but its whole-run EXACT and MASKED branches, the ones the K3 and control run sites
  take, print "begins" and state the per-hit work. At T (`build/pcrec --features all -fcomments -p rx -o
  $SC/item.c --pattern '(?<=item )done'`; `grep -n 'begins' $SC/item.c`): "the first position >= `pos` at which the
  4-byte run every match contains begins inside [pos, n), or `n` when there is none -- one memchr for its byte 100 at
  offset 0, one compare of the whole run per hit". Under PC1, on "xdone item done" the function returns 11 while that
  run begins at 1, and returns `n` where occurrences exist. So the sentence becomes FALSE under PC1, not incomplete,
  and the per-hit clause omits the context test. Rev 2 OWNS the reword:
  - `run_comment` gains ONE PC1 form, read off `site_rec.pc` (never re-derived), applied to EVERY branch alike: the
    position clause becomes "... at which [the run] begins (may begin) AND its W-position stated left context holds"
    and the per-hit clause gains "and of the W context positions". Under PC2 the text is today's, byte for byte (the
    PC2 identity gate holds it, through THE COMMENTS-OPEN RENDER [r253 CHECKS-3]). [r253 PFX-1] `run_comment` can
    read the record because `precheck_define` calls it AFTER the FUNC's decide half (THE FUNC DEFINE'S TWO HALVES);
    at T it runs before `fn_define` (PREMISE TEST 4), and rev 2's form could only have printed the PC2 sentence.
    [r253 PFX-8(d)] The SCAN-LESS branch (`plan_hint` MF_NO_PRED, P0's `fn-every-pos`, which P4 admits) has no
    per-hit clause: it says "every position from `pos` is tested, a set test at each of positions X". Its PC1 form
    keeps the position clause's "AND its W-position stated left context holds" and extends that sentence: "every
    position from `pos` is tested, a set test at each of positions X, and a test of the W context positions below
    it". So every branch says, once, that the W positions are tested per candidate. The member landmark's `landmark()` writes no comment; pcrec's `[OPT-REQBYTE]` note
    ("every match of this pattern contains the byte 122, so a window without it holds no match at all") and the
    re-entry note stay TRUE under PC1 (held by r252's premise lens), so they do not move.
  - The kit writes the PC1 form at LC-1b. It moves no corpus byte there (nothing is PC1 before unit 4). It first
    moves `-fcomments` scaffolding at unit 4, on run landmarks with PC1: so UNIT 4 carries a pcrec `abi` step (the next
    number at landing; D76/D94: its readers found by grep in that change) beside its (B) re-pin. That is the "abi event
    it rode" R-55's `done:` names.
  No new file-scope declaration (the loop's names live in the statement expression, as `_q` does today). No new libc
  call (`memchr` is already listed). So `RX_MEMFN_LIBC` and `RX_MEMFN_FORMS` (match_api.md §6.3.10¶4) do not move.

### The per-regime evidence plan (D186; scalar the bar, D210; `flip-recovery-bar`, D212)

| evidence | arms | cells | metric | judged by |
|---|---|---|---|---|
| census C-b1 (DONE, flipcen) | today vs hand-edit of the SAME PREDICATE (one `rx_lc_ok` helper, `c >= W`, a table per offset, search from c + 1; not the kit's instruction mix) [r251 X] | 14 patterns x rare, dense, LIT, random, 512-byte chunks, one run per cell | instructions:u | go/no-go: PASS every regime, 0 LOSE (B1 and B2) |
| kit card `pc` (LC-1b, before unit 4) [r251 T] | the kit's render with PC1 vs `no-pres-ctx` on G2-stated synthetic sites | entry kind (member loop, run FUNC body) x w {1, 2, 4, 8} x per-position bits {0 (all-256), low (a 2^7 cube), high (one member)} x HOLD RATE {0, 25, 50, 75, 90, 100 %} at the dense regime's landmark spacing | instructions:u ONLY (a fourth cell kind, "kit card": deterministic, never judged) | INFORMATION ONLY: no verdict, no LOSE rule, never narrows anything; reported to main WITH (b)1's verdict (and so to the owner at any V2) |
| (b)1 verdict (pcrec unit 4) | main at unit 4 vs B1 (LC stated, PC1 renders) | flipcand's population (instructions:u) and representatives (cycles:u), five regimes | flipcand's frozen rule | V2 (any LOSE/UNDECIDED) goes to the OWNER before any narrowing; V3 lands; V4 runs (b)1+(b)2 jointly |
| layer report | scalar vs `-fmemfn-simd` | the same, plus the count of run landmarks PC2 by rule P4 (`why=rung`), from PCTX | as above | never a verdict (D210) |

THE CARD'S COLUMNS [r251 T, I], per cell:
- `dins_hit`: (PC1 - PC2 instructions) / landmark hits;
- `dins_check`: the same / hits whose bound held and whose chain ran;
- `reject_rate`: rejected / hits, counted by G2's reference loop over the cell's subject;
- `breakeven`: `dins_hit / reject_rate`, the consumer cost a rejected hit must save for PC1 to pay.
- [r252 F16(e)] THE CARD'S DRIVER LOOP, named: find-all over the cell's subject, one call from `lo` = 0, and after
  each returned candidate c one call from c + 1, until NOMATCH. Under PC2 the driver makes one call per landmark hit;
  under PC1 one per ACCEPTED hit, the rejected ones being consumed inside the call. So the raw difference also
  subtracts a call/return and a loop turn per rejected hit, which can make `dins_hit` small or negative at low hold
  rates. The card therefore reports `calls` per arm and a PER-CALL cost cell (the same driver making N calls that
  return at once, `pos >= n`, divided by N), and states `dins_hit` and `dins_check` both raw and net of (PC2 calls -
  PC1 calls) x that per-call cost. [SUSPECTED in r252; the per-call cell is the measurement that settles its size.]
A synthetic site has no consumer, so the card states that break-even rather than a sign. (b)1 supplies the real
consumer, the DFA restart. The 100 % column (no rejection, break-even infinite) is the pure-cost bound rev 0 called
ALL-HOLD. It is now one hold-rate cell among six and is reported like the rest. The 0-bit cells cover the census's 6
all-256 entries (hold 100 % by construction where c >= w).

The five regimes are flipcand's: rare (200 KB), dense (it flatters: its generator strips the lookbehind letters), LIT
(the fair K3 reading), random-like, and 512-byte chunks. What would flip the row: hits whose contexts mostly hold, at
a landmark dense in the subject. If (b)1 shows that as a LOSE, the owner sees it, with the card's break-even table,
before anything narrows (D212).

### What moves bytes, abi and spec (Q36, D207, D80)

- LC-0: nothing (byte identity; emit_sweep both bases).
- LC-1a: no emitted byte (nothing states a context until pcrec's unit 4; with nothing stated, PC2 everywhere). It is a
  kit SEAM event (`MF_SITE_ABI` 31; the number's readers found by grep in that change, D94; pcrec's site builders
  zero-initialize the new field, so pcrec needs only the rebuild in the same commit). NOT a pcrec `abi` event (D207).
- LC-1b: program bytes move only where a context is stated and PC1 holds: not on the corpus before unit 4. At unit 4
  the landmark sites' program bytes move: a D207 (B) re-pin, with pcrec's (b)1 commit. [r252 F5] AND the PC1 run
  landmarks' `-fcomments` text moves (`run_comment`'s PC1 form, TEXT FACTS): scaffolding, so unit 4 also carries a
  pcrec `abi` step (the next number at landing; 116 at T; readers found by grep, D76/D94). No declaration moves.
- THE SPEC HUNKS [r251 K, r252 F11] (D80). ONE rule for owner and commit: a hunk lands in the change that makes its
  fact caller-observable. So:
  - ROW hunks land in LC-1b's commit, written by the kit: the change that adds the row makes `--memfn=no-pres-ctx` an
    accepted spelling (today an unknown option is refused, cli.md §1.16¶2) and adds a `--list-axes` row, which D80
    requires in the same change; registry.md §6¶8 says the floor is "raised in every change that adds a kit row", and
    `run-verify-wide` is the precedent for a row that moves nothing yet (registry.md §6¶8a, "the deny moves nothing
    yet"). These are: registry.md §6¶8a's NEW `pres-ctx` row (table and prose class list; layer `scalar`, budget
    `any`); registry.md §6¶8b's `memfn` section floor 16 -> 17; and tuning.md §2.43¶3c's "the new scalar row named
    beside `no-precheck-assign-byte`" half (written without repeating ¶3c's "The one today is ..." wording, already
    loose at T since §6¶8a lists other `scalar` rows).
  - EFFECT hunks land in unit 4's commit (pcrec's), where pcrec first states a context and the effect first exists;
    the kit writes their kit-side wording, main lands them: match_api.md §6.3.7¶11, registry.md §6¶8a's
    `precheck-assign-byte` wording, tuning.md §2.43¶3c's one-memchr sentence.
  - RULED [r253 F11 reading] (kit manager, 2026-12-19: deny-ROW spec hunks at LC-1b, D80; EFFECT hunks at unit 4).
    The reading refines r251 ruling K; it replaces rev 2's FLAGGED bullet. Rev 1's contrary clause ("main lands it with
    unit 4's commit" for every hunk) stays DELETED. Under Q-4's reading (B) there is no row and no row hunk (the
    reading is silent there). integration.md §14's presence paragraphs (below) are the kit's contract, not docs/spec,
    and the reading does not reach them.
  - match_api.md §6.3.7¶11 (unit 4): THREE clauses become false under PC1, because a context-failing occurrence of the
    landmark lies in `[lo, c)`: (i) "no occurrence of the landmark has its position 0 in `[max(0, startpos + min(0,
    K)), c)`"; (ii) "(where that is the whole run, `c` is the least occurrence)"; (iii) "or `n` when there is no
    candidate, and then no occurrence" (under PC1, `n` is returned while context-failing occurrences exist). Example:
    `(?<=abc)z` on "xz..abcz" returns c = 7 under PC1, today c = 1. Each is re-worded to the occurrence WHOSE STATED
    CONTEXT HOLDS, where the kit checks one (`--memfn=no-pres-ctx` restores today's sentence).
  - registry.md §6¶8a (unit 4): the `precheck-assign-byte` row ("one `memchr` behind the empty test finds it") gains
    "or a memchr loop testing the landmark's stated context". tuning.md §2.43¶3c's one-memchr sentence the same way.
  - docs/spec/cli.md §1.16 has NO row list ("the rows are the `memfn` section of `--list-axes`"), so no cli.md hunk.
    Rev 0's cli.md hunk is DROPPED.
  - integration.md §14 (the kit's contract): the presence paragraphs gain the widened entry at LC-1a and the `pc`
    decision at LC-1b. The seam is internal.

### The enumerating checks the deny row meets [r251 L, r252 F10]

Each is a gate line at the unit named, under Q-4's reading (A) (a caller-facing row; under reading (B) (a), (b), (c),
(e) and (f) do not apply, (d) does). [r253 CHECKS-4] The list is six, not five: (f) below was missed. Three of them go red on a miss; [r252 F10] (c), (d) and (e) are SILENT, so the LC-1b
brief carries each as a rule.
- (a) tests/axes/memfn_arm.py: `--list-axes`' memfn rows must equal MEMFN_CLASS's keys (red on a miss). LC-1b adds
  (`pres-ctx`, `default`) and (`pres-ctx`, `simd`) as ASSERT_ZERO (nothing is stated before unit 4). pcrec's unit-4
  commit re-classes both as DIFFER, with a measured floor and a named witness (main's unit-4 row).
- (b) tests/ci/cloud_axes_shards.tsv: the row's two axes jobs sit in exactly one shard (red on a miss,
  cloud_population.sh). LC-1b runs `make cloud-reweight KIND=axes` and `bash tests/ci/cloud_population.sh` in its
  commit.
- (c) registry.md §6¶8b floor 16 -> 17, plus §6¶8a's table and prose class list, in LC-1b's commit. SILENT:
  axes_registry_check.sh only checks rows >= floor, so it cannot see a missed raise.
- (d) THE REACH WALK: its home is memfn/src/gate.c `reach_print`, a HAND chain of four `*_row_contract`s over four
  passes (`pass == 0 ? kit_arm_contract(i) : pass == 1 ? rc_row_contract(i) : pass == 2 ? fn_row_contract(i) :
  fd_row_contract(i)`; `grep -n '_row_contract(i)\|kit_arm_contract(i)' memfn/src/gate.c`), not rows_check.py, which
  only reads its REACH output against tests/memfn/rows.tsv + row_floors.tsv. SILENT: tables walked by `kit_walk` outside
  that chain already exist (`grep -n 'kit_walk(' memfn/src/*.c`: window_stop.c `wf_atable`, window_frame.c, window_margin.c,
  window_span.c), so a `pc` table added to neither `reach_print` nor rows.tsv passes rows_check. LC-1b adds a fifth
  pass (`pc_row_contract`) and PC1/PC2 to rows.tsv with reason `pending-site:` at LC-1b and `pcrec` from unit 4
  (REACH_ROWS 64 has room). [r252 F10(c)] This FIRES architecture.md register row 46 ([ARV-8-REACH-TABLES], "the next
  new declared table"): `pc` is that table. Recommended answer (Q-9): not taken; the fifth enumerator is added; trigger
  kept.
- (e) [r252 F10(b)] scripts/emit_sweep.py `IDENT_MEMFN`: a HAND list feeding the record-first identity gate's
  `memfn-<row>` arms (`--extra=--memfn=no-<row>`, D182; `grep -n IDENT_MEMFN scripts/emit_sweep.py` -> its definition
  and the `ident_arms` loop only). `run-verify-wide` (inert, as `pres-ctx` is at LC-1b) is in it: the precedent.
  LC-1b adds `pres-ctx`. SILENT: nothing ties the list to `--list-axes` (13 of today's 16 rows are in it). From unit 4
  on, the `memfn-pres-ctx` arm is the CORPUS check of "denied = today's bytes" (the reference, main before unit 4, has
  the row from LC-1b), so the PC2 identity gate's "emit_sweep cannot see it" holds only BEFORE unit 4; unit 4's gate
  names the arm.
- (f) [r253 CHECKS-4] tests/memfn/d27_frame (`make test-memfn-d27frame`, a `make test` section, Makefile:485): its
  generator collects EVERY `MF_OPT_DENY` row from `mf_options` and draws `no-<row>` with `rn(g_ndeny)` (`grep -n
  'MF_OPT_DENY\|g_ndeny' tests/memfn/d27_frame/d27_frame.c` -> :303, :459-463, :1486-1487), so a 16th row changes WHICH
  deny each case draws and moves every population; its populations are FLOORED (tests/memfn/d27_frame/cases/
  floors.tsv: "A population below its floor ... turns the run red"). Precedent (floors.tsv's header): neonk5's 14 -> 15
  rows moved `E-find/D1w` 187 -> 158. RED on a crossed floor, SILENT on a moved population. The LC-1b brief carries it:
  run it; re-measure any crossed floor by the file's own method (seeds 1-3 x 20000 cases, traced seed 1, the least
  less about 10 %); record the cause in the file's header, as neonk5 did. Under Q-4 (B) it does not apply (no row).
  Narrower, same shape: tests/memfn/run_presence.sh runs the presence corpus under a HAND list of three presence
  denies (`no-fd-pres-pick`, `no-fd-pres-g1`, `no-pres-set-lead`; `grep -n 'for deny in' tests/memfn/run_presence.sh`).
  DECIDED: `no-pres-ctx` does NOT join at LC-1b (the corpus states no context, so the run would be byte-identical to
  the default and certify nothing); it joins in unit 4's commit, where the corpus first states a context ("Notes to
  main").

### G2 tests and sabotage rows (ids at the go)

THE ORACLE (independent control): a scalar byte loop in G2's DRIVER, written from the ASSIGN rule above over the
site's STATED facts as the generator drew them (its sets, w, `lo`, `omin`). It reads none of the kit's derived terms,
ranks, text or trace records (learnings §3). The kit's `mf_ref_*` reference functions are not used (they share the
kit's source). [r252 F6 / CHECKS-2, r253 CHECKS-1] Its answer reads exactly THREE kit replies, all PICKS the generator
already lays the site out from (FAM-2's practice: read off the reply, never derived by G2): which member the class
makes the HEAD (the byte the generator wrote into `preds[0]`); at a run landmark, the run's VERIFIED EXTENT `[ver_lo,
ver_lo + ver_len)` from `mf_class.run` (g2_pres.h `g2p_part`); and [r253 CHECKS-1] the VERIFIED MEMBER SET, the
members the class marks `verify` (g2_pres_gen.c lays them out as `c.pres[i].verify` members, "the head ... then the
rest members", and copies their bytes into `g2p_site.mem[]`). The extent can be PARTIAL (P3's pick), so "E's own
positions hold as today" means "the verified positions hold", a kit decision; an oracle over the stated sets alone
would predict the least WHOLE occurrence and could only be one-sided. The member set matters because every precheck
use tests the verified members other than the landmark after the landmark's line: `gate()` (part 0 not kept) and
`set_rest()` (the rest) run `on_miss` when one is absent from `[lo, n)` (precheck.c `precheck_use`, `set_rest`), so
the kit's answer is NOMATCH there whatever the landmark finds; today's one-sided `pres_check` already returns early
unless every `mem[k]` occurs in `[origin, n)` (g2_pres_run.c `pres_check`). An oracle without the third reply gives a
false red. All three replies are INDEPENDENT of the context decision: they are decided by finder.c (`fd_pres`: P3,
the run decision and the members' `verify`) before `pc` exists (define step 3), no context position enters them (THE
FIREWALL), and the firewall control pins them identical with and without a stated context; the extent itself is
already controlled by G2's C2 EXTENT classifier (memfn/tests/run_g2_pres.sh `FLOOR_EXTENT`). THE ORACLE's ASSIGN
statement, for both landmark kinds [r253 CHECKS-1]: the answer is the least c with `cfloor <= c < n` at which E's
verified positions hold, c >= w, and s[c - d] is in S_-d for d in 1..w, PROVIDED every verified member other than the
landmark occurs in `[lo, n)`; otherwise, and where no such c exists, NOMATCH. A fourth input, the RUNG reply, is read
at SIMD passes only (THE EXPECTED CHOICE [r253 CHECKS-5]); it decides which reading the oracle answers with, not the
answer's rule.

THE EXACT CHECK [r252 F6] (NEW; proposed name `pctx_exact`; it is NOT today's `pres_check`): on every widened site,
at entry and at re-entry, in every layout and every pass, traced or not, the kit's ASSIGN answer EQUALS the oracle's:
`out == c` when the oracle finds c, and NOMATCH iff the oracle finds none. Today's family check, g2_pres_run.c
`pres_check`, is ONE-SIDED by design (`(long)out >= floor && (long)out <= want`, the SOUND direction), and every
under-checking plant returns an EARLIER candidate, a superset, which a one-sided check and pcrec's end-to-end answers
(the DFA re-verifies) both pass. The plants that prove the exact check can fail where the one-sided cannot (r252's
checks lens, kit-level direct FUNC calls on `(?<=ab)xyzq` with context `a|b`, 2,496,457 calls per build, subjects
0..23 bytes): `pctx-chain-short` 62,962 exact diffs / 0 one-sided; `pctx-skip-inner` 62,954 / 0; the unspliced text
(= `pctx-never-pc1`, and the untraced half of `pctx-trace-lies`) 462,496 / 0; `pctx-origin-scan` 12,306 / 12,306
(red both ways). `pres_check` keeps its role (every row, the generic pass included) unchanged.

THE EXPECTED CHOICE [r251 Q, r252 F8]: the driver derives PC1/PC2 per site from STATED facts alone, never from PCTX:
- the landmark entry from its OWN layout of `preds` (the entry whose byte it wrote into `preds[0]` when `ret_pred` is
  that byte part, the run entry when `ret_pred` is the run part);
- w >= 1 on that entry;
- the deny set it passed;
- the RENDER ROW's stated inputs, mirroring the arms walk's declining cells: the handoff (ASSIGN), `on_miss_leaves`
  (every precheck row serves `[FLD_on_miss_leaves] = CM(YES)`: G2's existing GENERIC pass states 0 on every site, so
  every landmark there is PC2, `render=generic`), `no-precheck-assign-byte` for a member landmark, the precheck rows'
  `[FLD_denies]` cell (`CM(NONE) | CM(RUN_OVERLAP)`) and floor cell (no stated floor);
- at a run landmark, the BODY row and the rungs [r253 CHECKS-5], at EVERY target pass: the BODY row from the BODY
  axis the generator drew, read back like the HEAD (a pick: the trace's BODY-slot `END table=fn phase=define chosen=`
  record, THE REACH COUNTERS' SOURCE below), and the RUNG reply: whether the FUNC's PREFIX walk chose a rung, read from
  the same trace join (the PREFIX-slot record: `chosen=vrun-*`/`mfind-*` a rung, `chosen=none` none; PREMISE "THE SIMD
  FACT" shows both records). At the scalar default level the SIMD layer is off (D147), so the reply is "none" there by
  rule and the join confirms it. The rung reply is a kit PICK made before `pc` (define step 4's decide half, ahead of
  the ask) and context-free: `vrun_applies` and the PREFIX rows read the derived part, which never carries a context
  (THE FIREWALL; the firewall control pins `RX_MEMFN_FORMS` identical with and without a stated context). It decides
  WHICH reading the oracle answers with (PC2 where a rung exists, P4), never the answer's rule.
The oracle answers with that expected reading, and THE EXACT CHECK holds the kit's ANSWER to it in EVERY JOINED pass (the passes `d3_pass` covers, extended at LC-1b to the lever and deny passes: [r254 FIXIND-2], THE REACH COUNTERS' SOURCE), the
SIMD target passes included [r253 CHECKS-5]: G2's presence passes run per target (`grep -n '^TARGETS=\|TARGETS="\$TARGETS'
memfn/tests/run_g2_pres.sh` -> `x86-64-v3 x86-64 generic`, plus `armv8-a` on an arm host; another family's targets
SKIP, so the x86 rows run on the Linux box). The per-site rung reply reaches the untraced pass the way D3's join does
today: the trace generator runs over the same arguments with its site file held byte-equal to the pass's (`d3_pass`; [r254 FIXIND-2] today on the lever-0 and generic passes only),
and the join writes a per-site rung column the driver reads beside the site file (an S build item at LC-1b). Rev 2's
"at a SIMD level the expected choice is not derived; every level's answer equals the scalar body's" is WITHDRAWN: it
was false for a run landmark whose FUNC carries NO rung at a SIMD target (`vrun_applies` admits only a one-RUN-term
part, vrun.c:233), which is PC1 there by P4. Subjects are drawn so that each site's first landmark occurrence has a
FAILING context and a later one holds, so the PC1 and PC2 answers differ and an untraced pass sees a wrong choice. The
trace pass additionally holds PCTX's `row`, `why`, `rungs` and `checked` to the expected choice. G2's existing
per-level answer identity stays as a second, weaker check. Plant `pctx-rung-by-target` (below) proves a P4 that
OVER-declines at a SIMD pass is detected. PLANTS proving the derivation's inputs matter: `pctx-generic-pc1` (kit: P3 dropped, so `pc` answers
PC1 under `render=generic`; the text still checks nothing) is red on the generic pass's trace compare (PCTX `row=PC1`
vs expected PC2); and a CONTROL-ON-THE-CONTROL run at LC-1b, the driver's derivation with `on_miss_leaves` removed,
must go red on the generic pass (FLOOR_GENERIC's population, 318 sites at T: `grep -n 'FLOOR_GENERIC'
memfn/tests/run_g2_pres.sh`), recorded once in the LC-1b report.

THE PC2 IDENTITY GATE [r251 R, r252 F8]: for every G2-generated site, the emitted site text under each PC2 cause
equals, byte for byte, the same site emitted with the context REMOVED (w = 0), member and run landmarks both. The PC2
causes: `no-pres-ctx`; the generic row by `no-precheck-assign-byte`; the generic row by `on_miss_leaves` 0 (the
family's existing generic pass); a SIMD rung; [r253 CHECKS-8] a non-admitted BODY row (P4 `why=body`); a
non-landmark entry's context. Each cause has a reach count (sites compared under it, from THE REACH COUNTERS' SOURCE)
and a floor measured at LC-1b. The `why=body` cause's witnesses: (i) `fn-mfind`, the lever-only BODY row (it holds only
under the test-only lever `mfind`, ofsskip.c `mfind_holds`); G2's presence family sets one lever today (`grep -n
'mf_lever(art' memfn/tests/g2/g2_pres_gen.c` -> `run-tie-left` only), so the NEW widened stream gains an `mfind` lever
state for its run-landmark sites (outside the hash-pinned stream); (ii) `fn-every-pos` while P4's fallback is in force
(THE GENERATED SPACE), reached only if the fallback fires. If (i) cannot draw a site above its floor at LC-1b, the
cause is reported UNREACHED in the LC-1b report and `pctx-rung-checked`'s `kit_fail` assertion ("a scalar BODY row
and zero rungs") is its only guard, said so there. The text compared is the define's file-scope text and every use's
text. [r253 CHECKS-3] The `-fcomments` text is compared only through THE COMMENTS-OPEN RENDER (below): the family's
own sink answers every comment gate CLOSED (`static int sk_cmt_open(...) { ...; return 0; }`, `grep -n 'sk_cmt_open'
memfn/tests/g2/g2_pres_gen.c` -> :121, wired at :137), and `run_comment` returns before writing a byte when the gate is
closed (precheck.c `run_comment`'s first line), so the hash-pinned stream carries no `run_comment` text in either form.

THE COMMENTS-OPEN RENDER [r253 CHECKS-3]: for every widened RUN-landmark site of the new stream, the generator defines
the site a SECOND time through a comments-open sink (its `cmt_open` writes the opener and returns 1, its `cmt_close`
the closer), and the same for its unwidened (w = 0) twin. [r254 FIXIND-3] Each extra define (the widened site's and the twin's) runs in its OWN FRESH ART, same prefix, the SAME `fn_name` hook as the answer's define (the twin's function name must equal the widened site's, or every PC2 compare differs on the name), and that art is never ended, or ended only after a matching use. In the answer's art a second define does not work: `mf_art_end` refuses it (`handle 2 defined, never used`, 356 of 356 ASSIGN sites measured at T), the site file changes, and the once-per-art word-load helpers are missing from the second text (256 of 356). A fresh art per define measured 0 failures, the site file byte-equal to the plain run (SITE_HASHES' file cannot move), 356 of 356. [r254 FIXIND-1] The extra defines' trace records stay out of the G2SITE join (THE REACH COUNTERS' SOURCE). It is never the hash-pinned stream's sink (run_g2_pres.sh
`SITE_HASHES` does not move) and never the answer's render (the answers come from the first define). Two checks read
it:
- PC2 sites (every cause above that reaches a run landmark): the comments-open text equals the twin's byte for byte
  (the identity gate, comment bytes included).
- PC1 sites: the comment carries the PC1 form ("... AND its W-position stated left context holds"), with W the w the
  generator STATED, and the twin's (PC2) text with exactly that clause and the per-hit clause added (TEXT FACTS),
  checked per `run_comment` branch (scan-less, `nterm > 1`, stretch, whole exact, whole masked).
REACH: compared comment texts counted per (form, branch), floored at LC-1b (no margin, as the family's floors are);
a branch the family cannot draw is named UNREACHED in the LC-1b report, never floored at zero. PLANTS that prove the
checks can fail: `pctx-comment-pc2` (PC1 form under PC2) reds the PC2 compare; `pctx-comment-before-decide` (rev 2's
order: `run_comment` called before the decide half, so it reads an undecided record and prints the PC2 form under PC1)
reds the PC1 check; `pctx-cmt-closed` (the comments-open sink answers closed, today's `sk_cmt_open`) reds the reach
floor. This is
what arm A of the card and of (b)1 rests on ("denied = today's bytes") on synthetic sites. BEFORE unit 4 emit_sweep
cannot see it (the corpus states no context); from unit 4 on, check (e)'s `memfn-pres-ctx` identity arm is its
corpus counterpart.

THE GENERATED SPACE (G2's presence family, g2_pres_gen.c, extended) [r251 S, r252 F7]:
- entry kind (member, run) x w (1..8) x per-position set shape (one member, a two-member cube, a wide set, all-256) x
  mark (exact, hull; must move no byte) x `omin` (0, negative run);
- [r252 F7 / CHECKS-3] A NEW LAYOUT, THE MEMBER-LANDMARK SITE: ASSIGN, `ret_pred` 0 on the head's byte part, the run
  ABSENT or UNTESTED (pcrec's `if (handoff && !nrun)`). Today the generator lays out an ASSIGN site ONLY on the run
  part (g2_pres_gen.c: `if (tested) { preds[np].fn_ref = 1; if (g->assign) keepi = (int)np; ...}` and `s.ret_pred =
  keepi >= 0 ? (uint8_t)keepi : MF_NO_PRED`), and every site states a run as its last entry, so `byte_landmark` never
  holds and `precheck_assign_byte` is never chosen in the family. Every member-landmark row below (`bound-member-only`,
  `floor-lo`, `wrong-entry` at a member, `pick-leak`, `loop-under-deny`) and the member arms of THE EXPECTED CHOICE and
  of THE PC2 IDENTITY GATE name this layout as their witness's site class. It is a SEPARATE stream with its own seed,
  appended after today's, so today's hash-pinned site stream (memfn/tests/run_g2_pres.sh `SITE_HASHES`) does not move.
  Its own reach counter (member-landmark sites defined with `precheck_assign_byte`, from THE REACH COUNTERS' SOURCE
  below [r253 CHECKS-2], a REACH count, not an answer input) and floor, measured at LC-1b with no margin, as the
  family's floors are;
- [r252 F7 / SOUND-1] THE BODY ROW is an AXIS of run-landmark sites: `fn-memchr` at scan offset k = 0 and k >= 1,
  `fn-pair`, `fn-every-pos`, each with a per-row reach floor (rendered bodies per row, from THE REACH COUNTERS'
  SOURCE [r253 CHECKS-2], never from PCTX). No corpus pattern reaches `fn-every-pos` (r252's sound lens: 30 patterns, none);
  G2-generated sites do (partd2_report.md's S3125 site). If LC-1b cannot draw it above its floor, P4 drops
  `fn-every-pos` (PC2, `why=body`) until a site reaches it, rather than admitting an unexercised render;
- EVERY entry widened, with DISTINCT contexts, and sites whose landmark is NOT entry 0 (a set pick on a later member);
- run sites whose decision scans at run offset k >= 1;
- per-position SINGLE-FAILURE subjects: for each w and each d in 1..w, a first hit whose context fails at -d alone
  (w x w cells);
- hits at c < w; hits whose context lies below `lo`; re-entry sites with `lo` = c - 1; runs with `omin` < 0 whose
  context lies below `lo + omin` but at or above 0; all-hold and none-hold runs.
REACH PLANTS [r252 F7]: `pctx-no-member-sites` (the generator's member-landmark layout disabled) must red the
member-landmark reach floor, and `pctx-no-every-pos` (the BODY axis drawing no `fn-every-pos`) must red that row's
floor: each floor can fail.
THE REACH COUNTERS' SOURCE [r253 CHECKS-2, as ruled: no reply field]: the untraced driver CANNOT count these. It never
links the kit, and per site it holds only `mf_defined`'s form id, which is `"precheck"` for all three precheck rows
(`grep -n '^    "precheck",$' memfn/src/precheck.c` -> :536, :553, :570, the three arms' ids), and `mf_result` carries no
BODY row. So every new reach counter reads the TRACE generator joined by `G2SITE`, as D3's census does today
(memfn/tests/run_g2_pres.sh `d3_pass`: the `-DMF_TRACE` generator over the pass's arguments with `G2P_G2SITE`, its
site file byte-equal to the pass's, each site's define closed by a `G2SITE id=N` line on the stream the MFTRACE records
share, g2_pres_gen.c; joined by run_part_census.py; floors `FLOOR_D3`):
- member-landmark sites: the define-phase `END table=arms chosen=precheck_assign_byte` record per G2SITE;
- BODY rows: the define-phase BODY-slot `END table=fn chosen=fn-memchr|fn-pair|fn-every-pos|fn-mfind` record per
  G2SITE (`fn-memchr` split by the generator's stated scan offset k = 0 / k >= 1); the RUNG reply is the PREFIX-slot
  record of the same join (THE EXPECTED CHOICE);
- PC2 causes and comment texts: the `SEL/END table=pc` and PCTX records per G2SITE, and the comments-open render's own
  count (THE COMMENTS-OPEN RENDER).
`pctx-no-every-pos`'s floor and P4's `fn-every-pos` FALLBACK ("If LC-1b cannot draw it above its floor") read the same
counter. [r254 FIXIND-1] THE JOIN IS KEYED PER ART, not per block: run_part_census.py's `blocks()` today takes every trace line since the previous `G2SITE` line as one site's block, and `G2SITE` prints right AFTER the answer define and BEFORE its uses (g2_pres_gen.c), so site N's use records sit in block N+1 and blocks carry other arts' define records. The generator therefore prints `G2SITE id=N art=<id>` and the join counts a record for site N only if it carries that ANSWER define's art (the records name their art); THE COMMENTS-OPEN RENDER's extra defines (two per widened run-landmark site, each in its own fresh art) never match an answer art, so each define is credited to its own site and never to the next, and D3's RECORDS check (`len(recs) != 1`) stays over the answer define only. The RUNG column stays exact because it is read from the answer define's art's PREFIX-slot record alone (one record per site, never three). [r254 FIXIND-2] THE JOIN DOES NOT RUN "per target and level": `d3_pass` runs on the lever-0 pass of each target and on the generic pass only (run_g2_pres.sh passes LEVER 0 and DENY 0 to the trace generator and calls it only `if [ "$lev" = 0 ]`; the deny pass never calls it; "level" in that loop is the `run-tie-left` LEVER, not a SIMD level). LC-1b's build item extends `d3_pass` to the lever pass and to the `no-pres-ctx` deny pass, so the join (and its rung column) runs there too; until it does, a rung-dependent reading is made only on the joined passes, because the lever moves the run decision's tie and so may move the BODY row and the rung, and lev 0's column is no evidence there. The new
stream (THE MEMBER-LANDMARK SITE, the widened run-landmark sites) is part of the trace generator's arguments.
THE LAYOUTS (existing, g2_pres_run.c, reused, never re-invented [r251 X / EVIDENCE-8]): U (guard page at s + n), L
(subject at a page start, guard page below) and A (ASan build: the bytes below the subject poisoned). Each row names
its layout below. THE POPULATION is counted by the driver's own reach counters per cell of that product (K35), with
floors.

SABOTAGE ROWS (each with its witness, its detector and its layout; reach checked, [MECH-REACH]). [r252 F6, F7] "EXACT"
below is THE EXACT CHECK (never `pres_check`); "member layout" is THE MEMBER-LANDMARK SITE layout.
[r257 CHECKS-2] THE IDS: every LC-1b row below is a `plant_spec` case of memfn/tests/run_g2_pctx.sh (`--plant ID`,
`--plants`) under its id, and, but for the two runner-only rows, the declared twin of the tests/mech/sabotages row of
that id (arm g2pres): `pctx-no-bound` S4670, `pctx-chain-short` S4671, `pctx-origin-scan` S4672, `pctx-floor-lo` S4673,
`pctx-wrong-entry` S4674, `pctx-deny-ignored` S4675, `pctx-generic-pc1` S4676, `pctx-comment-before-decide` S4677,
`pctx-pc-reask` S4678, `pctx-rung-checked` S4679, `pctx-bound-member-only` S4680, `pctx-bound-run-only` S4681,
`pctx-off-by-one` S4682, `pctx-skip-inner` S4683, `pctx-floor-run` S4684, `pctx-rest-leak` S4685, `pctx-pick-leak`
S4686, `pctx-run-view` S4687, `pctx-trace-lies` S4688, `pctx-never-pc1` S4689, `pctx-ask-everywhere` S4690,
`pctx-rung-by-target` S4691, `pctx-loop-under-deny` S4692, `pctx-comment-pc2` S4693, `pctx-cmt-closed` S4695,
`pctx-no-member-sites` S4696, `pctx-no-every-pos` S4697, and the join's control-on-the-control (`--drop oml`) S4698.
RUNNER-ONLY (no mech row): `pctx-pick-leak` S4686, whose detector is the kit's own define refusal (LOUD by design: a
mech row would certify the kit's self-check on every member-landmark site, which the runner already shows), and the
control S4698, which plants the join's flags (`--drop oml`), a thing no tree edit and so no mech row can carry. S801's
class at its second site (the PC1 member loop's empty test) is mech row S4694 (arm memfnarms: run_arm_pins.sh check
14b, the `pctx-member` fixture under UBSan, and its C5 pin); G2 cannot see it (plant mode runs no UBSan).
- `pctx-head-is-landmark` [r252 F1] (LC-0): `pres_layout_check` takes its `head` from `kit_pres_landmark` (rev 1's
  wiring; the plant `rev1sub`). Witnesses: `a.*z`, `[a-c]z.{0,3}done`, `z\w*done`, `(?<=item )done`. Detector:
  `mf_define` refuses (4 of 5 at T, PREMISE TEST 3), so LC-0's witness compiles and emit_sweep go red.
- `pctx-split-order` [r253 PFX-1] (LC-0): `precheck_define` calls the FUNC's render half BEFORE `run_comment` (the
  comment after the function, the rejected shape (ii)). Witness: `(?<=item )done` with `-fcomments`, and every corpus
  FUNC part in emit_sweep's `-fcomments` arm. Detector: LC-0's byte identity (the `-fcomments` artifact moves: at T
  the comment precedes the FUNC, PREMISE TEST 4). Expressible in emitted bytes, so it is a real plant at LC-0.
- `pctx-no-bound`: the `c >= w` compare dropped (in `kit_ctx_chain`, so both renders). Witness: a hit at c < w (member
  layout and run sites). Detector: a fault in L, an ASan report in A, EXACT.
- `pctx-bound-member-only` / `pctx-bound-run-only` [S(e)]: the compare dropped at one call site of the writer only.
  Witness: a hit at c < w on a member landmark (member layout) / a run landmark. Detector: L, A and EXACT.
- `pctx-off-by-one`: the chain reads s[c - d + 1]. Witness: an exact context of distinct bytes. Detector: EXACT, U.
- `pctx-chain-short` [S(a)]: the chain tests d in 1..w-1 (omits -w). Witness: the single-failure subject at d = w.
  Detector: EXACT, U (one-sided: green; r252's 62,962 / 0).
- `pctx-skip-inner` [S(a)]: the chain omits -1. Witness: the single-failure subject at d = 1. Detector: EXACT, U
  (one-sided: green; 62,954 / 0).
- `pctx-origin-scan` [S(b)]: the chain is taken relative to the scan hit rather than `cand`. Witness: a run whose scan
  sits at run offset k >= 1, with distinct context bytes. Detector: EXACT, U (red both ways).
- `pctx-floor-lo`: context reads bounded by `lo`. Witness: a member re-entry with `lo` = c - 1 (member layout).
  Detector: EXACT (a hit the oracle keeps is missed), U.
- `pctx-floor-run` [S(c)]: context reads bounded by the run's floor `lo + omin`. Witness: a run with `omin` < 0 whose
  context lies below `lo + omin`. Detector: EXACT, U.
- `pctx-wrong-entry` [S(d)]: `kit_pres_landmark` answers entry 0 rather than the head. Witness: distinct contexts, the
  landmark not at index 0 (at a member landmark: member layout with a set pick on a later member; at a run landmark:
  members precede the run, reachable today). Detector: EXACT, U.
- `pctx-rest-leak` [S(d)]: the rest loop (`set_rest`) is handed a context. Witness: a rest member whose context fails
  everywhere while the landmark's holds. Detector: EXACT (a NOMATCH the oracle does not give; the oracle models the
  rest through its third reply, the verified member set [r253 CHECKS-1]) and the PC2 identity gate.
- `pctx-pick-leak`: `kit_pres_member_term` returns `term[0]`. Witness: a widened member whose outermost context byte
  differs from its own (member layout). Detector: `pres_layout_check` refuses at define (its `span_byte` reads go
  through the same accessor; stronger than rev 1 stated, r252's checks lens), then the firewall control and G2.
- `pctx-run-view`: `kit_pres_run_span` returns the widened span. Witness: a widened run. Detector: the firewall control
  (`mf_class.run`'s scan and extent move by w).
- `pctx-trace-lies`: PCTX says `checked` while the text skips. Detector: EXACT (the untraced pass: 462,496 / 0
  one-sided) and the trace pass's PCTX compare.
- `pctx-deny-ignored` [Q]: PC1 under `no-pres-ctx`. Witness: any widened landmark site with the deny. Detector: EXACT
  and the PC2 identity gate.
- `pctx-never-pc1` [Q]: the table always answers PC2. Witness: any widened landmark site. Detector: EXACT (one-sided:
  green).
- `pctx-generic-pc1` [r252 F8]: P3 dropped, so `pc` answers PC1 under `render=generic`. Witness: the generic pass
  (`on_miss_leaves` 0) and the generic row under `no-precheck-assign-byte`. Detector: the trace pass's PCTX compare
  (`row=PC1` vs expected PC2); the answer holds (generic renders `preds` only).
- `pctx-pc-reask` [r252 F3]: `kit_pc_close` ignores `site_rec.pc.decided` and re-asks. Witness: `(?<=foo)(?i)bar`-shaped
  run sites at `-fmemfn-simd=x86-64` (P4 `why=rung`). Detector: the trace pass requires exactly ONE `SEL table=pc` per
  site of THE ASK POPULATION and NONE elsewhere [r253 PFX-2] (an ON_MISS site, a window plan, a landmark with w = 0),
  and the PCTX `why`/`rungs` of a rung site to be `rung`/>= 1.
- `pctx-ask-everywhere` [r253 PFX-2]: the close asks `pc` wherever `site_rec.pc.decided` is 0 (rev 2's wording).
  Witness: an ON_MISS widened site and a w = 0 landmark site (both in the family). Detector: the same "none elsewhere"
  count in the trace pass, and rows.tsv's PC2 REACH rising on the corpus (which asks nowhere before unit 4).
- `pctx-rung-by-target` [r253 CHECKS-5]: P4 reads "the art's target admits a rung" instead of "the PREFIX walk chose
  one", so every run landmark at a SIMD target is PC2 `why=rung`. Witness: a run landmark at a SIMD target pass whose
  PREFIX walk chose NO rung (a `(?<=item )done`-shaped run: BODY `fn-memchr`, PREFIX `chosen=none`, "THE SIMD FACT"),
  its first landmark occurrence failing its context. Detector: EXACT at that pass (the expected choice is PC1 by the
  RUNG reply; the kit answers the earlier, context-failing occurrence) and the trace pass's PCTX compare (`why=rung`,
  `rungs=0` vs expected PC1). A kit-source plant, built at LC-1b like the other `pc` plants (r253 could not build it
  before the code; it is not expressible as an edit of emitted C).
- `pctx-loop-under-deny` [R]: the member landmark renders the loop form (with an empty or a true chain) under PC2.
  Witness: a widened member under `no-pres-ctx` (member layout). Detector: the PC2 identity gate (the answer may
  hold).
- `pctx-comment-pc2` [r252 F5, r253 CHECKS-3]: `run_comment` prints its PC1 form under PC2. Witness: a widened run
  landmark under `no-pres-ctx`, in THE COMMENTS-OPEN RENDER (the hash-pinned stream's sink answers every comment gate
  closed, so the plant is green there by construction). Detector: the PC2 identity gate's comments-open compare.
- `pctx-comment-before-decide` [r253 PFX-1, CHECKS-3]: `run_comment` called before the FUNC's decide half (rev 2's
  order, the read cycle). Witness: a widened run landmark with PC1, in THE COMMENTS-OPEN RENDER. Detector: the PC1
  comment check (the comment prints the PC2 form where the record says PC1).
- `pctx-cmt-closed` [r253 CHECKS-3]: the comments-open render's sink answers closed (today's `sk_cmt_open`). Detector:
  the compared-comment REACH floor (THE COMMENTS-OPEN RENDER), so the comment checks cannot go green on no witness.
- `pctx-rung-checked` [B]: `fn_in.ctx` set while a rung exists. Witness: a vrun-shaped widened run at a SIMD level.
  Detector [r257 CHECKS-3]: the define-time P4 assertion (`ofs_fn_decide`), whose refusals also drop the pass's
  `g.run` floor. THE EXACT CHECK never sees a rung site under the plant: the refused define never reaches the site
  file, on any host, so the assertion is this class's one guard, said so here as for `why=body`.
- `pctx-no-member-sites`, `pctx-no-every-pos` [r252 F7]: the REACH PLANTS above. Detector: their reach floors (THE REACH
  COUNTERS' SOURCE [r253 CHECKS-2]).
- A refusal witness per new refusal and per kept run refusal whose domain widened ("The statement"), as
  `kit_presence_check`'s are pinned today.

### Units, in order, with their triggers

| unit | owner | what | gate | trigger |
|---|---|---|---|---|
| LC-0 | kit | the accessors (`kit_pres_member_term`, by-value `kit_pres_run_span`, `kit_pres_ctx`, `kit_pres_head` read by `pres_layout_check`, `kit_pres_landmark` defined on it [r252 F1]), `kit_back_bound`, `set_at` (through `wf_at`, whose declaration moves from window.h to kit.h [r253 PFX-4]; verify_chain's table branch on the same index); every reader in (3) through them; [r253 PFX-1] THE FUNC DEFINE'S TWO HALVES (`ofs_fn_decide` / `ofs_fn_render`, `fn_plan`; `precheck_define` calls decide before `run_comment`; `ofs_fn_define`/`ofs_fn_define_at` = decide + render) | byte identity (emit_sweep both bases, its `-fcomments` arm included) AND the PREMISE TEST 3 witnesses `a.*z`, `[a-c]z.{0,3}done`, `z\w*done`, `(?<=item )done`, `(?<=abc)z` compiling to T's bytes (plant `pctx-head-is-landmark` red); [r253 PFX-1] the split's byte-identity statement over every caller of `fn_define` (precheck.c `precheck_define`, ofsskip.c `ofsskip_define`, window_find.c `b_fn_define`): the `-fcomments` artifact of `(?<=item )done` byte-equal to T's and the witnesses' MFTRACE streams record-equal (plant `pctx-split-order` red); G2 green, its window passes included; [r254 FIXIND-4] mech rows S691, S692, S695 re-anchored on the render half and shown DETECTED | met (R-55) |
| LC-1a | kit (+ pcrec rebuild) | the seam: the widened entry's rules (the run's own length L [r252 F2]), `ctx_exact` and its three clear sites, the refusals (new and kept-with-new-domain), PCTX record (PC2 only) | byte identity; G2 refusal table (L = 0, 1 at w = 1, 2); `MF_SITE_ABI` readers by grep; register row 47's trigger answered (Q-2) | after LC-0 |
| LC-1b | kit | the `pc` table and its order, `site_rec.pc` [r252 F3], `kit_ctx_chain` and both renders, `run_comment`'s PC1 form [r252 F5], the deny (channel per Q-4), the firewall control, THE EXACT CHECK, the PC2 identity gate, G2 space (member layout, BODY axis) and sabotage rows, the kit card, the four floor comments (F4), checks (a)-(f) [r253 CHECKS-4], the row hunks (F11, RULED), the `ask` half of `ofs_fn_decide` [r253 PFX-1], THE COMMENTS-OPEN RENDER [r253 CHECKS-3], the RUNG reply join [r253 CHECKS-5], the `mfind` lever state of the new stream [r253 CHECKS-8] | byte identity on the corpus (nothing stated yet; no `table=pc` record in its trace, THE ASK POPULATION [r253 PFX-2]); G2 incl. its new reach floors (from the `G2SITE` trace join [r253 CHECKS-2]); the identity gate, its comments-open compare included; `test-memfn-d27frame` green or its crossed floors re-measured (f); kit card reported; the abi rewording (M) landed before or with it; register row 46 answered (Q-9) | after LC-1a |
| unit 4 | pcrec (main) | LC stated (with the lookbehind-descriptions fact; no context cut: it cannot bind, w + L <= 40 [r253 PFX-7]), `no-pres-ctx` joins run_presence.sh's deny list (f) [r253 CHECKS-4], MFPRES append (with an entry column, asked), the effect spec hunks (K), the memfn_arm re-class (L(a)), the trace readers (J) | flipcand's (b)1 verdict; (B) re-pin AND a pcrec `abi` step for the PC1 run comment [r252 F5]; emit_sweep's `memfn-pres-ctx` identity arm (e) | after LC-1b |
| LC-2 | kit | a WORD form of the chain (one masked load of the w bytes where every position is one member or a cube; runcmp.c's spelling) or a rarest-first order: a UNIT change | D186 kind 1 per regime | [r251 I, r252 F9] a (b)1 LOSE/UNDECIDED cell (after the owner's discussion, D212) whose kit-card `dins_check` at that cell's (kind, w, bits) exceeds the cell's per-rejected-hit saving, where the saving is (arm A - arm B instructions:u) / rejected hits and the rejected hits come from G2's reference loop run in count mode over the cell's subject with the context SETS read from pcrec's unit-4 LC fact row (`--emit-facts`; MFPRES's `ctx_*` columns are counts and carry no sets). Producer: the kit, at that V2 |
| U-a | kit | a context on presence-only entries, the set rest, and ON_MISS sites | D186 per regime | [r251 I] the census of ON_MISS PRE sites with LC stated, counting false "present" answers a context would have refused. Run by the unit-4 lane with flipcen's census instrument plus a handoff column, and reported with (b)1 |
| U-b | kit | context mass in the landmark admission (the FIFTH) | its own one-axis arm | [r251 I, r252 F9] the count, over (b)1's population, of sites whose PRE admission DECLINED (`<PREFIX>_REQ_WHY` not an admission, match_api.md §6.3.7¶8) while pcrec's unit-4 LC fact row (`--emit-facts`) states a context of w >= 1 on an entry, joined per pattern with the cell's verdict. MFPRES cannot produce it: a declined site is never defined (emit_dfa.c returns before `mf_define`, CANDTRACE "PRESENCE declined req-site") and `pres_record` runs only after `mf_define` succeeds. Whether the fact row is written where the admission declines is unit 4's to state. Produced by the unit-4 lane's population run. Fires on one such site in a LOSE/UNDECIDED cell |
| U-c | kit | a SIMD-layer check (D147), including run landmarks with a rung (P4) | reported vs scalar only | the owner's end-stage SIMD lever (D210); the layer report's `why=rung` count (from `site_rec.pc`, F3) is its population |

LC-0 to LC-1b may land before or after R-54's M2.1 delegation: they are independent (R-55's own priority line).

### Notes to main (pcrec's side, unit 4) [r251 J]

- MFPRES's `runlen` reads `alts[0].spans[0].len` (memfn_sites.c), so a widened run would print w + L in the existing
  column, which C10's presence fixtures (tests/memfn/c10_presence.tsv) pin. Proposed: `runlen` stays L (own
  positions), with `ctx_w` beside it in unit 4's append.
- MFWSTMT (memfn_sites.c `stmt_record`, `part<I>` lines) prints every pspans part's `start`/`len`/sets, read by the
  cover-cap sweep's mover prediction. Proposed: print own positions, with the context flagged (`ctx=W`), so the
  prediction's reader is unchanged.
- [r252 F1] pcrec's `req_pres_head(s, cls, false)` mirrors the kit's `kit_pres_HEAD` question (the verified order-0
  non-run entry, any handoff: the landmark byte or the LEAD), NOT `kit_pres_landmark`. It is pcrec's layout writer and
  stays pcrec's. A disagreement is caught by `pres_layout_check` at define, as today. pcrec's own landmark choice is
  its `ret_pred` write (`if (handoff && !nrun)` on the byte part, `if (handoff)` on the run part), which
  `kit_pres_landmark` reads back.
- [r252 F9] MFPRES is one line per DEFINED site with no entry index. Asked: unit 4's append gains a per-entry form
  (an entry column, or one `MFPRES` line per widened entry), so PCTX can join it per entry; without it PCTX joins
  MFPRES per site only. U-b and LC-2 read pcrec's LC fact row instead (Units).
- [r252 F2, r253 PFX-7] NO context-cut rule is asked of unit 4: w + L <= 8 + 32 = 40, far below MF_WSPAN_POS 4095, so
  a cut would be an unreachable branch (D77, [MECH-REACH]). The kit's kept `len > MF_WSPAN_POS` refusal is the guard;
  the kit never shortens a run. The reply's indexes and `n` are the run's OWN positions and L (LC-1a's memfn.h hunk),
  which pcrec's readers already assume.
- [r253 CHECKS-4] tests/memfn/run_presence.sh's hand list of presence denies gains `no-pres-ctx` in unit 4's commit,
  where the corpus first states a context (under Q-4 (A)).
- `req_pres_byte` (pcrec's LANDED accessor) is the one pcrec site that becomes `term[w]` at unit 4.

### Owed: the abi-wording rewording [r251 M, r252 F13]

Q-5 is withdrawn as a question. D207's Consequences already hand the memfn files to the kit to reword ("The memfn
files are the kit session's to reword"). It is an OWED text change, landed before or with LC-1b (the unit that adds
the deny row), because the kit manager's skill is the brief an LC-1b build lane runs under, and today it directs an
abi bump for EVERY kit byte move, where D207 makes a program-byte move a (B) re-pin (this design's unit-4 program
bytes) and only an interface or scaffolding move an `abi` event (this design's unit-4 run comment, F5). [r252 F13]
Sites, found by the WIDENED grep `grep -rn -i 'abi event\|abi bump\|pcrec.s abi' memfn/
.claude/skills/pcrec-memfn-manager/SKILL.md` at T, excluding HISTORY: memfn/docs/journal.md and wake.md, memfn.h's ABI
log comments, G2X_REPORT.md, requests.md's request items, responses.md's dated entries (every hit below its protocol
paragraph), ideas.md:138 (an interface change, an `abi` event under D207 too), finder_history.md and
arch_review_2026-11.md (a dated survey). The LIVE directives:
- memfn/CLAUDE.md:9 ("A kit byte move is a pcrec abi event in the SAME commit (Q36) ...");
- memfn/NOTES.md:55 (same rule), :73 (data regeneration "is a pcrec abi event"), :154 ("where it moves a pcrec byte —
  is a pcrec abi event");
- memfn/docs/responses.md:12-13, the ledger's standing PROTOCOL: "`done: <date> — <kit commit>, MF_VOCAB <n> if the
  vocabulary moved, the abi event it rode (pcrec abi N → N+1), both-layer readings (D147)`". It is the template R-55's
  own `done:` follows. Reworded: "the abi event it rode, if any (D207: interface or scaffolding bytes only), and the
  (B) re-pin otherwise". The kit owns this file (one writer), so no proposal to main is needed;
- memfn/src/plan_cost.def:21-22 ("RE-MEASURING ANY ROW IS A BYTE-MOVING KIT EVENT (integration.md §21.3): its own
  deny, a pcrec abi event, G1 at both layers"): a live comment in kit code. A re-measured threshold moves program
  bytes, a (B) re-pin under D207. Reworded in the kit's next change to that file, or with LC-1b (a comment: no byte);
- .claude/skills/pcrec-memfn-manager/SKILL.md:19 and :83-90 ("THE ONE EXCEPTION — the same-commit abi event ... with
  pcrec's abi bump"). This file is shared, so its hunk is PROPOSED to main at delivery.
The rewording reads D207's way: a kit byte move lands with its pins in the same commit, and it is a pcrec `abi` event
only when it changes interface or scaffolding bytes (the root CLAUDE.md's memfn row already reads so). integration.md's
R4e'.0b step record is history and stays. This lane edits none of these files (brief).

## General form and unlocks [r251 H, X]

THE GENERAL FORM: a context is a SIGNED-START SPAN relative to its entry's position 0: `start` -w, a set per position,
a CORE (the positions whose off-subject reading fails the candidate), and a per-position mark (EXACT/HULL). D168's
context record is {set, includes-absent, exact}. The span carries "includes-absent" as a position OUTSIDE its core
(memfn.h THE CORE RULE, `core_lo`/`core_len`). An `mf_term` has no such cell: a negative term always fails off the
subject (generic.c). The window site's negative-start spans and `MF_SPAN_CONTEXT` stops are the same family, so
`mf_wspan` is the family's one primitive with every D168 cell.

What this note builds against it: the RUN entry IS the general form, with every position core. The MEMBER entry
spells the same fact in terms, which can carry every cell but "absent". Every kit reader of a context goes through
`kit_pres_ctx`, which returns the span-shaped view (w, sets, mark) for both spellings. So moving members to the span
spelling later changes the builder (pcrec's `req_pres_spans`), the validator and that one accessor, and no other
reader. Today no stated position needs "absent": flipcand's "NEGATIVE WIDTH-1 MEMBERS: NOT TAKEN" (r251's ruling lens
held this).

UNLOCK [CTX-FACTS-NEG]'s absent cell: the first stated context with a position where absence SATISFIES (the parked
width-1 negative lookbehind, `(?<!x)` at c = 0, D168 addendum 4). Trigger: [CTX-FACTS-NEG] is unparked, or pcrec's
census shows a negative-member population worth stating. Then members move to the span spelling (Q-1's alternative),
and `kit_pres_ctx` gains the core per position.

D198 [r251 X / SLOTS-10, r252 F17]: its revisit trigger ("a reader of exact-plus-hull positions is proposed (N's
trigger)") FIRES on this design, the first host statement of exact plus hull positions to the kit. It is NOT answered
here. Rev 1 read the owner's N as a COVER/proof question; his words make it the FILTER-extent judgement this design
exercises: (a) "the purpose of the hull positions is to get better candidates but the work is thrown out. how far to
go to get these is a judgement call. i would say that if the span exceeds N positions, the hull is not needed. the
hull positions can be used to extend a short span and get something to filter candidates"; (d) "the hull idea is used
to suppliment spans where there is insufficient exact matches". D198's "The hull and its N stay off the cover path
until a reader offers the kit exact plus hull positions" is CONDITIONAL on exactly this event. What this design does
meanwhile, consistent with D212 `flip-recovery-bar`: the first form states and checks EVERY stated position up to
`MF_MAX_BACK` (8; pcrec cuts past it, 10 census entries), hull positions included, as a FILTER only (sound for any
hull: a superset of candidates; the firewall keeps them off every proof); dropping hull positions past N exact ones
would be a narrowing, so the owner first. Whether and how N applies to (b) is Q-8, for main to put to the owner, with
the kit card's per-position-bits and hold-rate columns (and (b)1's verdict) as its data.

## Standing questions (docs/design/CLAUDE.md)

1. THE MEASUREMENT REGIME: RELEVANT. The verdict numbers are pcrec's (b)1 cells: instructions:u for the population,
   cycles:u for representatives (taskset, serial, a cleared Linux window, 7700X, gcc 15.2, glibc memchr counted as the
   scalar layer), five regimes, hit-rate driven. A different regime CAN flip the decision: a landmark dense in the
   subject whose contexts mostly hold makes the check pure cost. The card's hold-rate axis maps that region, as
   information. That case goes to the owner (D212). The SIMD layer is a different regime by rule (P4: PC2 at a rung),
   reported, never judged (D210). Mac numbers here are directional only; none is used.
2. THE INDEPENDENT CONTROL: RELEVANT. G2's oracle is a scalar loop over the generator's stated facts, and its EXPECTED
   CHOICE comes from those facts, never from PCTX. Neither shares anything with the kit's derivation, text or trace,
   except three kit PICKS the generator lays the site out from (the head member, the run's verified extent, the
   verified member set [r253 CHECKS-1]) and, at SIMD passes, the RUNG reply [r253 CHECKS-5], which are
   decided before `pc` and pinned context-free by the firewall control [r252 F6]. THE EXACT CHECK holds the answer by
   EQUALITY, so an under-checking filter (a superset) goes red; a one-sided check would not [r252 F6].
   The PC2 identity gate compares the kit's text with its own unwidened text (a control on "no other axis moved",
   whose reference side states no context). The firewall control compares the kit's replies with and without a
   statement. pcrec's answers are checked against libpcre2 (flipcand). G2's reach counters count the population (K35),
   read from the `G2SITE` trace join [r253 CHECKS-2] (the untraced driver sees only form id `precheck`); the comment
   checks count their own compared texts, so a closed comment gate cannot pass them on no witness [r253 CHECKS-3];
   each sabotage witness's reach is checked ([MECH-REACH]), with its layout named.
3. WHAT MOVES WHEN DATA IS REGENERATED: RELEVANT, narrowly. No table or calibration is introduced (the first form has
   no constant; no narrowing form is proposed). The kit card is reported data and moves nothing. A re-measured
   `byte-rate` kind moves no byte of this check. The emitted program moves with pcrec's LC statement (unit 4): a D207
   (B) re-pin, and [r252 F5] a pcrec `abi` step for the PC1 run landmarks' `-fcomments` text (`run_comment`'s PC1
   form; readers found by grep, D76/D94). No stamp value is set. [r253 CHECKS-4] One generated population moves when
   the deny row is added (Q-4 (A)): d27_frame's deny draw over every `MF_OPT_DENY` row re-draws its case mix, so
   its floored populations move at LC-1b (no emitted byte, no `abi` event); crossed floors are re-measured by the
   file's own method in LC-1b's commit (check (f)).

## Open questions

Each with a recommended answer. Q-1, Q-2, Q-3, Q-4, Q-7, Q-9 and Q-10 are main's to rule after the re-check round
(main 2026-12-19); Q-8 is main's to put to the owner [r252 F16(b)]. Q-5 is withdrawn (M). Q-6 is RULED (below).
- Q-1 (main) [r251 H]: the member's context spelled in TERMS (context terms before its byte) and the run's in its SPAN
  (`start` -w): one span per entry, each in its own vocabulary, against the general form (a signed-start span for
  both). Recommended: accept the terms spelling now. Behind `kit_pres_ctx` the spelling has one kit reader. The span
  form's only extra cell ("absent") has no stated position today. Its trigger is the [CTX-FACTS-NEG] unlock above,
  which moves the builder, the validator and one accessor.
- Q-4 (main/owner) [r252 F18]: is the deny a caller-facing `--memfn=` row, or a test-only lever? MAIN'S LEAN, SOURCED:
  "not a public flag" (the budget concerns bits in the flags word), main's message to the kit on 2026-12-19, recorded
  in the kit journal that day; main records it in its own record when it rules. It is a lean, not a ruling. The RULED
  lean it must be read against is `flip-flag-budget` (flipcand_arch.md, the owner's "agree with lean", D212): "LEANING:
  spend NO bit at design time. A flag is owed only if, after your discussion of a losing regime, a mechanism ships
  slower in a real regime ... Every other lever is test-only (D195)." The question put to the owner also said "a
  kit-side turn-off is also a pcrec.h bit (bit 55 is the precedent), so the question is the same either side". Two
  readings, and what each commits:
  - (A) CALLER-FACING ROW at LC-1b (rev 1's recommendation): an `MF_OPT_DENY` row in options.def, an accepted
    `--memfn=no-pres-ctx` spelling and a `--list-axes` row (cli.md §1.16: the CLI flag, a config line and
    `pcrec_options.memfn` are public). For it: it takes no bit of the flags word; D147 add. 9 (kit per-form switches
    live in `--memfn=`, "D144 item 4 ... is met inside the kit's namespace"); D195's caller-effect rule (a mechanism
    that can be slower gets a public deny). Against it: it is a public turn-off born at DESIGN time, before any (b)1
    regime has lost or been discussed, the case the ruled lean says waits. Commits main to telling the owner that his
    `flip-flag-budget` agreement does not reach `--memfn=` rows (a re-reading of an owner ruling, so the owner's to
    confirm). Commits the kit to the row hunks at LC-1b (F11), checks (a)-(e), Q-3's classification, Q-2's answer
    as written.
  - (B) TEST-ONLY LEVER (the ruled lean's "Every other lever is test-only (D195)"): no options row, no `--list-axes`
    row, no row hunks, checks (a)-(c) and (e) do not apply. But the kit has NO test-only channel today: plan.md
    [KIT-DENY-CLASS]'s status says ARV-10 "when it opens ... takes the lever channel, not an options row". So (B)
    needs [ARV-10-ONE-DENY]'s lever channel FIRST, which makes ARV-10 a prerequisite of LC-1b and changes Q-2's
    answer (bundle, or sequence ARV-10 before LC-1b).
  Recommended: (A), put to the OWNER with the lean's text above, because the deny is the only way a caller recovers
  today's bytes if a real regime loses after shipping, and (B) puts an unrelated `MF_SITE_ABI` design (ARV-10) on
  unit 4's path. The kit takes either; THE DENY, checks (a)-(e) and the spec hunks are written for (A) and say what
  (B) drops.
- Q-2 (main) [r252 F19], CONDITIONAL ON Q-4: row 47's [ARV-10-ONE-DENY] trigger "the next MF_SITE_ABI layout event"
  FIRES at LC-1a. Recommended under Q-4 (A): record it ANSWERED: considered at LC-1a, NOT bundled (reason (5):
  bundling holds main's unit 4 on an unrelated design; R-55 adds no `MF_D_*` bit and no deny channel), trigger KEPT, so
  kit RM-1's seam step meets it again. Under Q-4 (B): ARV-10 is the deny's only channel, so it is no longer unrelated:
  recommended ARV-10 sequenced before LC-1b as its own `MF_SITE_ABI` event. Rev 1's re-wording is withdrawn.
- Q-3 (main), CONDITIONAL ON Q-4: `no-pres-ctx` meets [KIT-DENY-CLASS]'s trigger ("the next `MF_OPT_DENY` row").
  Recommended under Q-4 (A): LC-1b classifies its own row (caller-facing, D195); the other 15 rows stay with
  [KIT-DENY-CLASS] at its BOONIES weight. Under Q-4 (B) there is no `MF_OPT_DENY` row and the trigger does not fire.
- Q-6 RULED [r252 F16(b)] (no longer a question, by the Q-5 precedent): the mark is carried now. D212: "A union (hull)
  position (b) states crosses marked NOT exact (D168), so a later proof reader cannot misread it"; R-55 Asked (1):
  "The per-position EXACT/HULL mark is part of the fact". The design's obligations stay: the firewall rule and the G2
  control that flipping every mark moves no byte.
- Q-7 (main) [r251 F, r252 F15]: the kit's below-candidate bound has a third writer outside both architecture notes'
  site maps: window_text.c `wf_lower` (the window family's hoisted core bound). Moving it onto `kit_back_bound` is a
  byte-identical edit of about three lines: generic.c `pred_test` and `wf_lower` print the same text for the same
  (cand, d, floor); only the caller's `used |= PARAM_FL` differs, which `kit_back_bound` leaves to the caller in both.
  So the deferral's cost saving is nil; it rests on the SITE-MAP PROCEDURE alone (a change edits only sites an
  accepted architecture note maps). `wf_pos_test`'s floor half (window_text.c:160, its guard :158 [r253 PFX-8(b)]) is a NON-member (a different
  rule, THE BOUND'S HOMES), and generic.c `at` folding onto `wf_at` (F14) is the same cleanup. Recommended: NOT in
  R-55's units, recorded as an architecture.md register row (main's file; text proposed here for main to file, this
  lane does not edit it):

  | # | remodel | shape (rule) | where | event that carries it | size, gate | deletes | status |
  |---|---|---|---|---|---|---|---|
  | (next) | the kit's below-candidate CORE bound and signed-offset index, one writer each (R-55 landctx rev 3, Q-7) | One question, one primitive | window_text.c `wf_lower` onto `kit_back_bound`; generic.c `at` onto window_text.c `wf_at`; `wf_pos_test`'s floor half named a non-member; [r253 PFX-5] the MEMBERSHIP family's three choosers over the leaf `kit_set_test` (window_text.c `wf_member_of`, generic.c `member_test`, ofsskip.c `set_at` = verify_chain's own) NAMED, unified only if their table sources (plan, pcrec's member hook, `table_ref`) take one shape | the next change that edits window_text.c or generic.c under a mapped architecture note | XS, byte identity (emit_sweep both bases) | 1 bound spelling, 1 index spelling | open |

- Q-8 ANSWERED 2026-12-22 (D224: no, all 8 positions stay, hull included) (main, to the OWNER) [r252 F17]: D198's revisit trigger FIRES on this design ("General form and unlocks").
  Does the owner's N (a) ("if the span exceeds N positions, the hull is not needed") apply to (b)'s filter? The first
  form checks every stated position to MF_MAX_BACK, hull included (D212: no narrowing before the owner). Data for the
  question: the kit card's per-position-bits columns (0 / low / high) and hold-rate columns, and (b)1's verdict. No
  recommendation on N itself (the owner's judgement call by his own words); recommended PROCESS: put it with (b)1's
  verdict, not before.
- Q-9 (main) [r252 F10(c), r253 CHECKS-7]: the `pc` table FIRES architecture.md register row 46
  ([ARV-8-REACH-TABLES], "the next new declared table"). Recommended: ANSWERED, NOT TAKEN at LC-1b: the fifth pass is
  added to gate.c `reach_print` (check (d)), because ARV-8 is M-sized harness work whose registration choice (H7)
  decides which readers go red, and bundling it would hold LC-1b and so unit 4; trigger KEPT. [r253 CHECKS-7] The
  answer RE-COUNTS row 46's own cells, which LC-1b makes stale: its "where" cell ("gate.c:907-913; the 4
  `*_row_contract`s"; the hand chain is at gate.c:911-913 at T, `grep -n '_row_contract(i)\|kit_arm_contract(i)'
  memfn/src/gate.c`) becomes "the 5 `*_row_contract`s (`pc_row_contract` added at LC-1b)", and its "deletes" cell
  ("the hand list, 4 enumerators", and [ARV-8-REACH-TABLES]'s "delete the 4 enumerators") becomes 5, PLUS the four
  declared tables the hand list never walked (`grep -n 'kit_walk(' memfn/src/*.c`: window_stop.c `wf_atable`,
  window_frame.c `wf_etable`, window_margin.c `wf_mtable`, window_span.c `wf_spantable`), named as ARV-8's
  population. The CONDITION under which ARV-8 is TAKEN rather than answered again (the trigger would otherwise fire on
  the same terms at every new table while the list grows one pass at a time): the first of (i) a declared table whose
  REACH is WANTED by a check and whose pass is missed (a table in rows.tsv with no pass, or a pass with no rows.tsv
  row, found at review or by a red), (ii) REACH wanted for the four window tables, or (iii) the hand chain reaching
  six passes. At (iii) the next table's change carries ARV-8 instead of a sixth pass. Main rules Q-9 and edits row 46
  and [ARV-8-REACH-TABLES] (main's files; this lane edits neither).
- Q-10 (main) [r252 F10(c), F16(c), r253 PFX-3, the brief's site-map rule]: which R-55 sites do the accepted
  architecture notes (flipcand_arch.md rev 3, spans_arch.md rev 3) NOT map? [r253 PFX-3] Rev 2 answered "three" (gate.c
  `reach_print`, window_check.c `wf_old_fields`, trace_format.md) by a grep for two names, which is neither
  granularity's answer. GRANULARITY, stated: FUNCTION. A site-map row authorizes an edit to the sites it names, and the
  file-level row that names the kit's files for R-55, flipcand_arch.md's S24, says of them "named, not edited: the
  kit's sites, D146" (`awk '/^## Site map/,/^## Register rows/' docs/design/dfa_engine/flipcand_arch.md | grep -n
  '^| S24 '`), so a file-level hit authorizes no kit edit. RE-DERIVED by that granularity: every function or
  declaration site this note edits, by unit, counted in both notes' `## Site map` sections (`awk '/^## Site
  map/,/^## Register rows/' FILE | grep -c NAME`, FILE = flipcand_arch.md at T and spans_arch.md from `git show
  lane/memfn-spans:docs/design/spans_arch.md`):
  - LC-0: presence.c `kit_pres_run_span` (raised), `kit_pres_picks`, and the new `kit_pres_member_term`,
    `kit_pres_ctx`, `kit_pres_head`, `kit_pres_landmark`; finder.c `fd_pres`; compose.c `pres_layout_check`;
    precheck.c `precheck_define`; window_parts.c `run_part_terms`; generic.c `pred_test`; ofsskip.c `verify_chain`,
    `fn_define` (split into `ofs_fn_decide`/`ofs_fn_render`), `ofs_fn_define`, `ofs_fn_define_at`; kit.h (`fn_plan`,
    the halves' and `wf_at`'s declarations); window.h (`wf_at`'s declaration removed). 17 sites.
  - LC-1a: memfn.h `mf_pred` (`ctx_exact`, PRESENCE CLASS and THE RUN paragraphs), `mf_run_reply`'s invariants,
    `MF_SITE_ABI`; compose.c `kit_presence_check`, `pres_run_check`, `pres_pred_clear`, `pres_span0_clear`;
    window_check.c `wf_old_fields`; trace_format.md (PCTX, PC2); integration.md §14. 10 sites.
  - LC-1b: presence.c the `pc` table, its rows and `pc_row_contract`; kit.h `site_rec.pc`; compose.c `define_sel`
    (`kit_pc_close`); precheck.c `precheck_define` (the ask), `landmark()`, `run_comment`, the `[FLD_floor]` comment;
    ofsskip.c `kit_ctx_chain`, `verify_chain`'s tail, `ofs_fn_decide`'s ask, three comments; options.def's row; gate.c
    `reach_print`. 15 sites (and the checks: rows.tsv, emit_sweep.py `IDENT_MEMFN`, memfn_arm.py, the cloud shards,
    d27_frame's floors, the G2 files, which no site map lists for any kit change).
  Result: of these 45 site edits (41 distinct sites, [lc1a R1] as main 1852c5f75's S24 addendum amendment counts them, r255 F5, LC-0's row 20 sites: `precheck_define`, `verify_chain`, kit.h and `fn_define`'s
  decide half recur), ONE is mapped by name: `MF_SITE_ABI` (S24's column (b): "a kit SEAM event, `MF_SITE_ABI`'s
  readers found by grep in that change"). The other hits are of OTHER sites (`fn_define` in spans_arch, 5 hits, is
  pcrec's `pcrec_memfn_define`; `options.def` in spans_arch, 1 hit, is R-53's own row; `landmark` in flipcand_arch is
  pcrec's emit_dfa.c landmark sites S9-S11, S26). At FILE granularity the answer differs the other way: S24 names compose.c,
  presence.c, window_parts.c, precheck.c, generic.c, kit.h and `MF_SITE_ABI`, and window_check.c in its reason
  column; spans_arch's rows name ofsskip.c, finder.c, gate.c, options.def, kit.h and memfn.h for R-53's own edits;
  window.h, trace_format.md and integration.md are in neither. So rev 2's list was neither answer, and its
  recommendation ("three NAMED ride-alongs") rested on the count.
  Recommended (re-sized on the full list): NOT ride-alongs. At function granularity the unmapped set is all of LC-0,
  LC-1a and LC-1b, so the procedure asks for an ADDENDUM to flipcand_arch.md's S24 row (the row that already owns
  "the kit-side refusal and floor" for R-55's branch B), in the shape of that note's own "Addendum 2026-12-18" (RM-7):
  it changes S24 from "named, not edited" to "edited by R-55's units LC-0..LC-1b (landctx_design.md rev 3)" and lists
  the 45 sites ([lc1a R1], main 1852c5f75) by unit as above, with this note's byte-identity statements as their gates. flipcand_arch.md is main's
  file: the text is proposed here; main files it (or rules otherwise) before LC-0's build go. Q-7's `wf_lower`
  move stays OUT of the addendum (it is not an R-55 site; its register row carries it).
