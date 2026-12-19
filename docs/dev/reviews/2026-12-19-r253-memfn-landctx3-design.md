# r253 memfn-landctx3-design (DESIGN mode, SIZED RE-CHECK) — DRAFT with PROPOSED dispositions

Coordinator: crit-memfn-landctx3-design (opus). Launcher: the memfn KIT manager (rules this draft). Date 2026-12-19.

## Subject

- docs/design/memfn/landctx_design.md, PROPOSED rev 2, commit 1e27bbf70 (branch lane/memfn-landctx). It fixes review
  r252 (rev 1 at b63117048). The kit's design for R-55: a reject-only LEFT CONTEXT check on PRE presence entries
  ([FLIP-LOSSES] unit 3).
- The critics got the rev 1 -> rev 2 diff as a file (R/subject/rev1_to_rev2.diff), plus the r252 and r251 drafts with
  their rulings.
- BUILD tree: main 6c2473822. The subject branch has no code change against it. The review worktree was built once
  with gcc-16 at -j4 (rc 0). r252's run kit was reused and repointed: rk, the oracle, the find-all driver, the trace
  compiler kit/trb, premise_probe, kit/splice, and r252's checks-lens tools (now kit/checks_r252, kexact.c included).
  Sanity rows reproduced at setup: M1 `(?<=abc)z` 2216 runs, 0 diffs; M1 `nobound` faults; R1 `(?<=item )done` 2270
  runs, 0 diffs; the probe's six arms unchanged.
- COMMITTED EVIDENCE re-run at setup: docs/dev/lanes/landctx3_evidence (PREMISE TEST 3). The coordinator built the
  `rev1sub` plant from a `git archive` at the build tree with f1_rev1sub.py, then ran f1_premise.sh. The output is
  IDENTICAL to the committed f1_premise.out: T compiles all five witnesses, and rev1sub fails `mf_define` on 4 of 5.
- Rulings frozen at 6c2473822: decisions.md, plan.md, requests.md, responses.md, dev_journal.md. All are identical at
  the subject commit.
- FREEZE DRIFT: none in code or rulings. During the round origin/main gained ea27ee01c, one dev_journal line ("R-57
  answered"), with no code and no ruling. main, the subject branch and every ruling file were otherwise unchanged at
  hand-back (16:57).
- FREEZE NOTES:
  - Q-4's "not a public flag" lean is now sourced (F18, as ruled). Its record is the kit journal, which this round's
    denylist covers. The round did not verify the quote. Main's own record does not hold it yet; rev 2 says main
    records it "when it rules".
  - Kit-manager reading after the subject's commit (F11 confirmed). Record: this round's launch message. Hand-mapped
    below.

## Verdict (proposed)

**NOT READY for a build go as written. One more revision (rev 3) is needed, smaller again. No answer-level defect was
found.**

At the kit level, the checks lens ran THE EXACT CHECK against the member landmark's emitted statement expression. This
is new: r252 measured only the run FUNC.
- Scale: about 5.0M calls per build, every START, guard pages below and above.
- The EXACT form goes red on every sabotage row the design names, and stays 0/0 on the correct splice.
- The one-sided form stays green on exactly the rows rev 2 says (chain-short, skip-inner, never-pc1).
- The F1 accessor premise holds over 93 corpus PRE sites, covering every handoff and layout the corpus reaches.
  `kit_pres_head` (today's loop) and pcrec's `req_pres_head` agree on all of them. No multi-head site exists.

The open items are in two places:
- One read cycle, made by the F3 + F5 pair (PFX-1). It needs a design choice, not only text.
- The NEW G2 checks' plumbing:
  - the oracle's third reply (CHECKS-1);
  - the reach counters' source (CHECKS-2);
  - a comment gate the generator keeps closed (CHECKS-3);
  - the SIMD-level choice (CHECKS-5).

Everything else is XS text. A one-critic fix-induced check on PFX-1's chosen shape (plus CHECKS-2/-3) would suffice
for rev 3. A full round is not needed.

## Lenses as run

| lens | model | one question | why chosen |
|---|---|---|---|
| premise-fixind (pfx) | opus | is every "today" sentence rev 2 adds true at the build tree, and does each thing rev 2 ADDS hold when traced in today's code (read cycles, sibling fields, storage, refusals, pairs of fixes)? Plus both standing questions | launcher's lens (1): r252 F1-F5, F9, F14 and every rev 2 addition; RE-CHECK fix-induced row + premise row; r252 lesson 1 (accessor substitution: the reader's question in one line, its WHOLE population) |
| checks | opus | can each check rev 2 proposes fail on its target with a reaching witness over a counted population, and is its control independent? Plants this lens's alone | launcher's lens (2): r252 F6-F8, F10, F12; more than 5 sabotage rows (opus per §4); a row added to enumerated tables (run every enumerator, r209); r252 lesson 2 (a filter's checker must be EXACT, family check's direction first) |

Not staffed, with reasons:
- No third lens. Rev 2's other changes fall into three groups, and each is covered:
  - Additions (F15, F16(a)-(d), Q-10) are in pfx's "every addition".
  - Q-9 is in checks' F10 scope.
  - The quote/ruling items (F11, F13, F17, F18, F19) are status checks. The coordinator did them inline, with greps
    and quotes recorded below. The kit-manager reading got a coordinator hand mapping.
- Not staffed for the same reasons as r252:
  - complexity: O(w) per hit, w <= 8.
  - adversary: no trust boundary.
  - cost-and-overlap: no build proposal.

## Which lens caught what

- pfx only: PFX-1 (read cycle), PFX-2 (close population), PFX-3 (Q-10's site list), PFX-4 and PFX-5 (family /
  layering), PFX-6, PFX-7, PFX-8.
- checks only: CHECKS-1 to CHECKS-8.
- Two lenses reached F5's comment from two sides without overlap:
  - pfx: the PC1 form cannot be READ where it is printed (PFX-1).
  - checks: the PC2 form is never COMPARED on G2 sites (CHECKS-3).
  Together they say the run comment has neither a decision to print from nor a check on its bytes.

## Status of r252 findings (union)

| r252 | status | by | note |
|---|---|---|---|
| F1 | FIXED | pfx | `kit_pres_head` = compose.c:730-735's loop moved; one writer of `order` (finder.c); population 93 sites, 0 anomalies; `req_pres_head` mirrors it; evidence re-run identical |
| F2 | FIXED | pfx | 12 `pres_run_check` refusals re-derived and classified; witnesses discriminate; nit PFX-7 |
| F3 | PARTLY | pfx | the record holds, but `run_comment` reads it before `fn_define` writes it (PFX-1); close population (PFX-2) |
| F4 | FIXED | pfx | cells quoted exactly at T; nit PFX-8(a) |
| F5 | PARTLY | pfx, checks | branch analysis right; PC1 form unreadable at print (PFX-1); scan-less branch (PFX-8(d)); PC2 form uncompared in G2 (CHECKS-3) |
| F6 | PARTLY | checks | EXACT stated and measured exact on both landmark kinds; the oracle omits the verified rest members (CHECKS-1) |
| F7 | PARTLY | checks | layout + axis + plants named; counters' source does not exist as stated (CHECKS-2) |
| F8 | FIXED | checks | inputs listed and held at T; one drill per cause; SIMD half is CHECKS-5 |
| F9 | FIXED | pfx | every named producer exists and can carry what is named |
| F10 (a)(b)(c) | FIXED | checks | (d) and (e) verified silent at the named homes; row 46 fires; list still incomplete (CHECKS-4); Q-9 merits CHECKS-7 |
| F11 | FIXED | coordinator | one owner/commit rule; ¶11's three clauses; the kit manager's later reading CONFIRMS it (mapping below) |
| F12 | FIXED | checks | every C-b1 pattern covered or excluded, 14 ranges reproduce; count sentence wrong (CHECKS-6) |
| F13 | FIXED | coordinator | rev 2 "Owed" lists responses.md:12-13 and plan_cost.def:21-22 with the widened grep |
| F14 | PARTLY | pfx | index family named; `wf_at` not visible to ofsskip.c, verify_chain's table spelling (PFX-4); membership family (PFX-5) |
| F15 | FIXED | pfx | deferral, register row text, `wf_pos_test` non-member; cite nit PFX-8(b); procedure PFX-3 |
| F16(a) | PARTLY | pfx | `kit_back_bound` still called two ways (PFX-6) |
| F16(b)(c)(d) | FIXED | pfx | (d) nit PFX-8(c) |
| F16(e) | FIXED | checks | card driver loop, per-call cell |
| F17 | FIXED | coordinator | "General form and unlocks": D198's trigger FIRES, not answered; Q-8 to the owner with his (a)/(d) words |
| F18 | FIXED | coordinator | Q-4 sources main's lean and states both readings; Q-2/Q-3 conditional (record: freeze note) |
| F19 | FIXED | coordinator | row 47 fires at LC-1a, answered, trigger kept (rev 2 :231, :948, Q-2) |

## The kit manager's later reading (F11), hand-mapped

Reading: "Kit-side spec hunks for the deny ROW land at LC-1b, where the row first becomes caller-observable (D80).
EFFECT hunks (match_api §6.3.7¶11 and the like) land with pcrec's unit 4. This refines r251 ruling K."

Rev 2's "THE SPEC HUNKS" section agrees sentence for sentence:
- ROW hunks are in LC-1b's commit, written by the kit. They are registry.md §6¶8a's new row, §6¶8b's floor 16 -> 17,
  and tuning.md §2.43¶3c's row half.
- EFFECT hunks are in unit 4's commit: match_api §6.3.7¶11, the `precheck-assign-byte` wording, and ¶3c's one-memchr
  sentence. They are "the kit writes their kit-side wording, main lands them", which is r251 K's letter.

Consequences for rev 3:
- The bullet "FLAGGED for the kit manager ... departs from its letter" becomes a RULED line citing this reading.
- Under Q-4 (B) there is no row and so no row hunk. The reading is silent there, and rev 2 already says so.
- integration.md §14's presence paragraphs at LC-1a/LC-1b are the kit's contract, not docs/spec. The reading does not
  reach them, and the two do not conflict.
- No other sentence of the subject moves.

## Findings, consolidated, with PROPOSED dispositions

All CONFIRMED code citations were re-checked inline by the coordinator, so no verifier agent was used: every
CONFIRMED item is a quote or grep claim, or a one-call repro. The checks re-done:
- precheck.c:270-274: `run_comment` precedes `ofs_fn_define`;
- `wf_at` is declared only in window.h, and ofsskip.c/generic.c include only kit.h;
- the three precheck arms all carry id `"precheck"` (precheck.c:536/553/570);
- g2_pres_gen.c:121 `sk_cmt_open` returns 0, and precheck.c:167 returns early;
- d27_frame.c:458-463/1484-1487 draws over every MF_OPT_DENY row, and it is a make test section;
- precheck.c:387 `set_rest`;
- the PFX-3 grep counts over both notes (0 hits for run_comment, verify_chain, pres_layout_check, define_sel,
  reach_print, wf_old_fields in both; `ofsskip` only in spans_arch).

### PFX-1. READ CYCLE: `run_comment` prints before `fn_define` decides `pc` (F3 + F5 pair) — design — **FIX-NOW** (S, a design choice)
Rev 2 says each define writes `site_rec.pc` BEFORE its render reads it (l.502-506), and `run_comment` reads its PC1
form off `site_rec.pc` (l.685-686). At T, `precheck_define` writes `run_comment(...)` to the sink and only then calls
`ofs_fn_define` (precheck.c:270-274). The BODY/PREFIX walks and `fn_rungs` (P4's inputs) live inside `fn_define`.
- Repro: `-fcomments` on `(?<=item )done` puts the comment's bytes before the FUNC's.
- As written, the PC1 comment can print only the PC2 sentence that F5 removes, while unit 4 still takes an `abi` step
  for it. The alternative is to re-derive the decision in `run_comment`, which is forbidden.
- Proposed: choose shape (i): split `fn_define` into a decide half (walks + `pc` ask) called before `run_comment` and a
  render half after.
  - This needs its own byte-identity statement, because `fn_define` is shared by the OFS FIND arm (ofsskip.c:962) and
    window `b_fn_define` (window_find.c:289). It fits LC-0, the byte-identical unit.
  - Shape (ii), emitting the comment after the function, moves PC2 bytes. Shape (iii), buffering, adds a sink
    mechanism.
  - Add `run_comment` as a reader in THE EVALUATION ORDER step 4.

### PFX-2. The close asks `pc` on sites with no landmark; the population is unstated — trace/maintenance — **FIX-NOW** (XS)
The text says `pc` is asked "exactly once per site with a landmark" (l.507-512, 606-607). The same text also lists
ON_MISS precheck and window-family sites as close-asked, but those have no landmark (`kit_pres_landmark` = -1,
l.448-455). `site_rec` is zeroed on every define (compose.c:1251), so "undecided" means every non-landmark site of
every artifact.
- Proposed: state the population as sites with `kit_pres_landmark >= 0` (or `npspan` with some w >= 1), and give PCTX
  `why=role` for the rest without an ask. This fixes rows.tsv REACH and `pctx-pc-reask`'s "exactly one".

### PFX-3. Q-10's "three unmapped sites" is not what its own procedure yields — design/process — **FIX-NOW** (S)
At function granularity, at least 12 more R-55 sites are in neither note's site map:
`verify_chain`, `run_comment`, `precheck_define`, `pres_layout_check`, `pres_run_check`, `define_sel`, `fd_pres`,
`wf_at`, `IDENT_MEMFN`, ... At file granularity, two of Q-10's three ARE mapped: window_check.c (flipcand S24) and
gate.c (spans KS6).
- Proposed: state the granularity, re-derive by it, and size the recommendation on the full list. At function level it
  is most of LC-1b. That argues for an addendum to flipcand_arch's S24 row rather than three ride-alongs. Main rules
  Q-10.

### PFX-4. `set_at` "through `wf_at`": `wf_at` is private to the window family — maintenance — **FIX-NOW** (XS)
`wf_at` is declared only in window.h:489. Only `window_*.c` include it, and ofsskip.c/generic.c include kit.h only. The
same applies to Q-7's proposed generic.c `at` -> `wf_at` row.
- Proposed: say how it becomes visible: move the declaration to kit.h, which is a window.h edit and an unmapped site
  (PFX-3). State the `kb` temporary per position.
- Also say whether verify_chain's table-branch index spelling (ofsskip.c:218) moves onto `set_at`/`wf_at` or stays a
  named one-off.

### PFX-5. SIBLING OF A FAMILY: `set_at` is the 4th per-position MEMBERSHIP writer — maintenance — **FIX-NOW** (XS)
The other three are `wf_member` (window_text.c:105-113), generic.c `pred_test`'s per-byte loop, and ofsskip.c
`verify_chain`. Rev 2 names only the index family.
- Proposed: name the membership family in THE BOUND'S HOMES / Q-7. Say why `set_at` is not `wf_member`: a context has
  no plan/`wf_rc`. Alternatively, add it to Q-7's register row.

### PFX-6. `kit_back_bound` still spelled two ways (F16(a) PARTLY) — doc — **FIX-NOW** (XS)
The calls at l.476 and l.642 disagree with each other and with l.462's signature (`kb *b` first). State the `kb`
temporary.

### PFX-7. F2's context CUT for unit 4 can never fire; `mf_run_reply`'s `n` not re-worded — doc/design — **FIX-NOW** (XS)
The bound is w + L <= 8 + 32 = 40, far below MF_WSPAN_POS 4095. Asking unit 4 for a cut builds an unreachable branch
(D77, [MECH-REACH]).
- Proposed: "cannot fire today; the kept `len > MF_WSPAN_POS` refusal is the guard".
- Add one sentence to LC-1a's memfn.h hunk: the reply's indexes and `n` are the run's OWN positions and L. This matters
  for a widened-run G2 generator, which is off by w if `pt->at` is the span's index 0.

### PFX-8. Doc nits (a)-(d) — doc — **DOC** (in rev 3 if convenient)
(a) FN_BODY's floor cell is read inside `fn_define`, not by `select_arm`/`mf_use`. The conclusion holds.
(b) The `wf_pos_test` cite should be :158/:160, not :155-158.
(c) finder.c:815's `rs` is also `kit_wspan_at`'s source (finder.c:880).
(d) TEXT FACTS: the scan-less `run_comment` branch has no per-hit clause. Say what PC1 writes there.

### CHECKS-1. THE ORACLE names "exactly TWO kit replies"; an EXACT answer also needs the VERIFIED REST MEMBERS — design (check adequacy) — **FIX-NOW** (XS)
Every precheck use runs `set_rest` (precheck.c:318-337, :387), so the result is NOMATCH when a later verified member is
absent from `[lo, n)`. Today's `pres_check` also needs `mem[]` (g2_pres_run.c:660-661). An oracle built from the two
named replies gives a false red.
- `pctx-rest-leak`'s detector already depends on the third reply.
- Proposed: name the verified-member set as the third read reply, decided by `fd_pres` inside THE FIREWALL. Add "every
  verified rest member occurs in `[lo, n)`" to the ASSIGN oracle statement for both landmark kinds.

### CHECKS-2. The new reach counters have no source: the driver sees only form id `precheck`, and no reply carries the BODY row — design (reach, K35) — **FIX-NOW** (XS text; S if a reply field)
All three precheck arms carry id `"precheck"` (precheck.c:536/553/570). `mf_result` has no BODY row. The G2 driver
never links the kit.
- Proposed: the member counter is a derivation (member layout + form `precheck`); say so. The BODY-row counters and the
  `pctx-no-every-pos` floor read the trace generator joined by `G2SITE`, as D3 does (run_g2_pres.sh `d3_pass`,
  `END table=fn chosen=`). That needs no seam change.
- P4's `fn-every-pos` fallback reads the same counter.

### CHECKS-3. `pctx-comment-pc2` is GREEN-ON-WITNESS: G2's generator closes every comment gate — design (reach) — **FIX-NOW** (XS text, S build)
`sk_cmt_open` returns 0 (g2_pres_gen.c:121), and `run_comment` returns at once (precheck.c:167). So the PC2 identity
gate compares no comment text, and nothing checks the PC1 form before unit 4.
- Proposed: a second, comments-open render per widened run-landmark site, never the hash-pinned stream. The row's
  witness names it. Add a reach count with a floor. Read this together with PFX-1.

### CHECKS-4. The enumerating-check list misses `test-memfn-d27frame` (draws over every MF_OPT_DENY row; floored populations) — maintenance — **FIX-NOW** (XS)
A 16th deny row re-draws d27_frame's case mix. Precedent: neonk5's 14 -> 15 moved `E-find/D1w` 187 -> 158
(floors.tsv:6-10). LC-1b can turn `make test` red.
- Proposed: add (f), with the file's re-measure method (seeds 1-3, less about 10%).
- Decide whether `no-pres-ctx` joins run_presence.sh:195's hand list of three presence denies (meaningful from unit 4).

### CHECKS-5. SUSPECTED: at SIMD passes the run landmark's expected choice is not derived, so P4 OVER-declining has no detector; "in EVERY pass" contradicts it — speed (non-default) + U-c data — **FIX-NOW** (S, text)
At a SIMD target, a run landmark with no rung (`vrun_applies` admits only a one-RUN-term part, vrun.c:233) is PC1 by
P4. Rev 2 instead says every level's answer equals "the PC2 reading".
- The plant: P4 reads "target admits a rung" instead of "PREFIX walk chose one". Every named detector misses it, and it
  inflates U-c's `why=rung` population. The plant is NOT EXPRESSIBLE in emitted C, and no code exists, so it is not
  built.
- The textual contradiction (l.836 vs 835-840) is confirmed.
- Proposed: derive the choice at SIMD levels from whether the FUNC carries a rung (G2's per-level arm count or the
  trace's `chosen=vrun-*`). Hold PCTX `why=rung` per site to it. Restrict "in EVERY pass".

### CHECKS-6. Goals G2's count sentence is wrong — doc — **FIX-NOW** (XS)
The correct sentence is: "C-b1's census carries 16 patterns; LC is stated on 14, and B1 states it on 11". Every
pattern is accounted for, and all ranges reproduce.

### CHECKS-7. Q-9's answer must update row 46's own cells — doc/maintenance — **FIX-NOW** (XS)
Row 46 and [ARV-8-REACH-TABLES] count "4 enumerators". After LC-1b there are 5, plus the four unwalked window tables.
- The merits of "not taken, fifth pass, trigger kept" hold.
- Proposed: the answer re-counts the cells and names the condition under which ARV-8 is TAKEN rather than answered
  again. Main rules Q-9.

### CHECKS-8. THE PC2 IDENTITY GATE's causes omit P4's `why=body` — design (coverage) — **FIX-NOW** (XS)
`fn-mfind` (lever-only) and `fn-every-pos` under its fallback are PC2 body rows that no listed cause compares.
- Proposed: add the cause with a witness and a reach count, or argue it unreachable in the family.

## PROBED-AND-HELD (union, with counts)

- F1 population (pfx): 220 corpus patterns through the trace compiler, 204 compiling, 93 defined PRE sites:
  - assign/byte 58; assign/none/run 21; assign/lead-optional/run 2; assign/lead-required/run 1; on-miss/byte 7;
    on-miss/none/run 4.
  - HEAD count 0 or 1 everywhere, so `req_pres_head` = `kit_pres_head`. Every ASSIGN site has a landmark by rev 2's
    rule.
  - Not reached: ON_MISS with a LEAD (G2's).
- THE EVALUATION ORDER steps 1-4 vs `define_sel` (compose.c:1186-1330) match. `r->cls` is stored before
  `row->define`. No read cycle inside `kit_pc_close`. The trace re-ask never asks `pc`.
- THE EXACT CHECK at the MEMBER landmark (checks, new): 4,992,914 calls per build, layouts L and U.
  - ok 0/0.
  - chain-short 275,340 exact / 0 one-sided; skip-inner 279,622/0; never-pc1 2,778,878/0.
  - off-by-one, floor-lo, origin-scan red both ways.
  - no-bound 194,271 FAULTS.
- Run landmark (kexact.c, 2,496,457 calls) reproduces r252 exactly. `nobound` is 0/0 there (no guard): layouts L/A are
  its detector, as the row lists.
- Today's `pres_check` is ONE-SIDED (g2_pres_run.c:655-675). Rev 2 states this.
- `pctx-head-is-landmark` is RED as stated: pcrec exits non-zero, so "compiles" goes red, not only bytes.
- THE EXPECTED CHOICE's inputs vs T: one trace drill per cause (deny -> generic; x86-64 rung; default no rung).
- Enumerating checks (a)-(e) exist and are red or silent as stated: 15 MF_OPT_DENY rows; 16 memfn `--list-axes` rows;
  IDENT_MEMFN 13 names. Other row-namers are DERIVED or per-row: run_axes.sh, finder_check.py, run_cli_tests.sh,
  measured_axes.tsv.
- F12: all 14 per-pattern B1/B2 ranges reproduce from cells.out.tsv.
- Q-7's "byte-identical three-line edit" holds (`pred_test` vs `wf_lower` print the same text).
- Witness lengths: subjects 0..23 (checks), up to 15 (pfx); w = 2 (run), 3 (member); widened-entry w = 1, 2 by
  arithmetic only.
- Compile budget used: pfx 225 of 400, checks ~29 of 300.

## By-id completeness

| id | lens | status | disposition |
|---|---|---|---|
| PFX-1 | pfx | CONFIRMED (coordinator re-read precheck.c:270-274) | FIX-NOW |
| PFX-2 | pfx | CONFIRMED (text) | FIX-NOW |
| PFX-3 | pfx | CONFIRMED (coordinator grep) | FIX-NOW |
| PFX-4 | pfx | CONFIRMED (coordinator grep) | FIX-NOW |
| PFX-5 | pfx | CONFIRMED | FIX-NOW |
| PFX-6 | pfx | CONFIRMED (text) | FIX-NOW |
| PFX-7 | pfx | CONFIRMED (memfn.h:665-666) | FIX-NOW |
| PFX-8 | pfx | CONFIRMED (nits) | DOC |
| CHECKS-1 | checks | CONFIRMED (coordinator re-read precheck.c:387) | FIX-NOW |
| CHECKS-2 | checks | CONFIRMED (precheck.c:536/553/570) | FIX-NOW |
| CHECKS-3 | checks | CONFIRMED (g2_pres_gen.c:121, precheck.c:167) | FIX-NOW |
| CHECKS-4 | checks | CONFIRMED (d27_frame.c, Makefile:485) | FIX-NOW |
| CHECKS-5 | checks | SUSPECTED (plant not expressible pre-code); text contradiction confirmed | FIX-NOW (text) |
| CHECKS-6 | checks | CONFIRMED (records) | FIX-NOW |
| CHECKS-7 | checks | CONFIRMED (records) | FIX-NOW |
| CHECKS-8 | checks | CONFIRMED (text) | FIX-NOW |

## Lessons for the guide (proposed)

1. When a revision makes a RENDER read a recorded DECISION (a by-value record such as `site_rec.pc`), the fix-induced
   brief asks for the emission ORDER of every writer on the same sink. Which bytes precede the decision's producer? A
   reader printed before its producer runs is a read cycle that no "write before read" sentence reveals. Here
   (PFX-1) the comment preceded the FUNC on one sink.
2. A check whose witness is COMMENT text (`-fcomments` scaffolding) is checked against the generator's comment gate
   first. A generator that closes every gate makes the check green on every witness (CHECKS-3). The check-adequacy
   brief names the sink's `cmt_open` as a reach precondition.

## Manager's ruling (kit manager, 2026-12-19)

- **Verdict: NOT READY; one small revision (rev 3).** No answer-level or speed-level defect. The EXACT check was measured on both landmarks (about 5.0M calls), and the F1 accessor holds over 93 corpus PRE sites.
- **Every proposed disposition ACCEPTED as drafted.** FIX-NOW: PFX-1..7, CHECKS-1..8 (CHECKS-5 included; rev 3 states how P4 over-declining at SIMD passes is detected, or narrows "in EVERY pass"). DOC: PFX-8.
- **PFX-1: shape (i) is CHOSEN.** `fn_define` splits into a DECIDE half (walks + the `pc` ask), called before `run_comment`, and a RENDER half after it. The split is part of LC-0, under its own byte-identity statement covering every caller of `fn_define` (the OFS FIND arm ofsskip.c, window `b_fn_define`). `run_comment` joins THE EVALUATION ORDER step 4. Shapes (ii) and (iii) are rejected: (ii) moves PC2 bytes, (iii) adds a sink mechanism.
- **CHECKS-2:** the reach counters read the G2SITE trace join (the coordinator's proposed source). A reply field is not added.
- **F11:** the "FLAGGED" bullet becomes a ruled line ("kit manager, 2026-12-19: deny-ROW spec hunks at LC-1b, D80; EFFECT hunks at unit 4").
- **Next:** fix lane landctx4 writes rev 3. Then a ONE-critic fix-induced check on PFX-1's split, CHECKS-2 and CHECKS-3 (number from main).
- **Process change ACCEPTED:** when a render reads a recorded decision, the fix-induced lens lists the emission order of every writer on the sink.
