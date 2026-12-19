# CRITIC ruling: memfn-landctx2-design (r252)

## Status of r251 findings

H (SLOTS-5): FIXED — the general form (signed-start span, core, per-position mark), Q-1 argued against it, and the [CTX-FACTS-NEG] absent cell listed as an UNLOCK with a trigger (lines 701-720, 752-756); D168's {set, includes-absent, exact} quoted correctly.
J (SLOTS-8): FIXED — "Notes to main" (672-683) names MFPRES `runlen` (memfn_sites.c:831 reads `alts[0].spans[0].len`, held), MFWSTMT `stmt_record` (:877), C10 fixtures (tests/memfn/c10_presence.tsv exists) and `req_pres_head`/`req_pres_byte`.
K (RULING-1): PARTLY — every hunk named (match_api §6.3.7¶11, registry §6¶8a/¶8b, tuning §2.43¶3c; cli.md hunk dropped, cli.md §1.16¶1 quote verified), but lines 544-545 contradict 554-558 on who lands the row hunks and when, the departure from the ruling's letter is not flagged, ¶3c is mis-sorted and ¶11 has two more false clauses (RULING-4).
L (RULING-2): PARTLY — (a)-(d) named and each site exists at the build tree (memfn_arm.py ASSERT_ZERO/DIFFER, cloud_axes_shards.tsv + `make cloud-reweight`, axes_registry_check.sh floor-only, rows.tsv/row_floors.tsv), but the identity gate's hand list `IDENT_MEMFN` is missed (RULING-5) and (d)'s REACH walk is gate.c's hand chain, firing register row 46 (RULING-6).
M (RULING-3): PARTLY — Q-5 withdrawn as ruled, sites found by a stated grep (re-run: exactly the 6 lines cited), SKILL.md proposed to main, landing "before or with LC-1b" as ruled; one live site outside the grep's three files missed: memfn/docs/responses.md:12-13 (RULING-7).
N (RULING-4): FIXED — units LC-0/LC-1a/LC-1b/LC-2 with the line "KR-1 (D211) = R-55 = these units" (15-17); no KR-n unit reference remains (grep).
O (RULING-5): FIXED — lines 179-182 quote flag_demote_map.md:788-789 word for word ("Rows 15 and 47 are carried as before (... 47: the memfn deny map stays one map)").
P (RULING-6): FIXED — GATE MET line (11-13): C-b1 PROCEED is dev_journal.md:29222 under "## 2026-12-18 — session 160", "flipcen DONE"; ordering per the 2026-12-19 priority note (requests.md:1181-1187, quoted correctly).
W (EVIDENCE-5): FIXED — `b0` form dropped (107; no other `b0` in the text), the stated-facts list kept (103), flipcand V2 quoted word for word (flipcand_design.md:859).
X (SLOTS-10 only): PARTLY — D198's revisit trigger is now cited (quote verified), but its answer reads the owner's N as a cover/proof question when his words make it the filter-extent judgement, and self-answers an owner decision's trigger (RULING-1).

## Findings

### RULING-1 — D198's revisit trigger is self-answered on a misreading of the owner's N (N is a FILTER question in his words, not a cover/proof one) — CONFIRMED (record quote) — design/doc
- Subject: "General form and unlocks", D198 paragraph, lines 722-727 ("D198's N ... is a COVER/proof question, and D198
  keeps the hull off the cover path").
- Record (decisions.md D198, at 6c2473822, ~10301-10307), the owner's words, verbatim: (a) "the purpose of the hull
  positions is to get better candidates but the work is thrown out. how far to go to get these is a judgement call. i
  would say that if the span exceeds N positions, the hull is not needed. the hull positions can be used to extend a
  short span and get something to filter candidates." (d) "the hull idea is used to suppliment spans where there is
  insufficient exact matches." Consequences: "The hull and its N stay off the cover path UNTIL a reader offers the kit
  exact plus hull positions." Revisit: "a reader of exact-plus-hull positions is proposed (N's trigger)".
- So N is stated by the owner about exactly the use R-55 makes of hull positions (filtering candidates), and D198's
  "off the cover path" is CONDITIONAL on the very event this design is. Rev 1 reads it as unconditional and N as a
  proof question, and on that reading marks the owner's revisit trigger "ANSWERED" inside a kit design.
- What holds: the OUTCOME rev 1 proposes (first form tests every stated position; dropping hull positions past N exact
  ones would be a narrowing, so owner first, D212) is consistent with D212 `flip-recovery-bar`. The defect is the reason
  and the venue: an owner decision's revisit trigger fired, and its answer belongs to main/the owner, not to the kit's
  note.
- Fix (XS): restate the paragraph: the trigger FIRES; N is the owner's filter-extent judgement ((a), (d)); the first
  form states and checks every position up to MF_MAX_BACK; whether N applies to (b) is a question for main to put to the
  owner with (b)1's evidence (the card's per-position bits and hold-rate columns are the data for it). Add it as an
  open question (main/owner), not "ANSWERED".
- Effort XS (text). Blast: one paragraph + the open-questions list. Code: none (design text).

### RULING-2 — Q-4: "main's stated LEAN ('not a public flag')" has no record at the freeze, and the recommendation does not face the clause of the RULED lean that bears on it ("Every other lever is test-only (D195)") — CONFIRMED (record search) — design (owner-facing question)
- Subject: Q-4, lines 761-763; THE DENY, lines 438-441 ("Caller-facing under D195's rule").
- Quote check: `git grep -n -i "not a public flag" 6c2473822` (journal/wake/landctx excluded) finds NOTHING; nor do
  requests.md, responses.md, plan.md, decisions.md, dev_journal.md, flipcand_design.md or flipcand_arch.md at the
  freeze. The nearest record is a critic text (docs/dev/reviews/2026-11-12-r1-memfn-partd/rd2.md:45: "a
  `--memfn=no-NAME` row is an options.def axis, not a public flags-word bit, so D195's bit budget is not touched"), which
  is not main's lean. As written, a quoted lean of main is unverifiable.
- The RULED lean (flipcand_arch.md ~766-784, the `flip-flag-budget` text the owner answered "agree with lean", D212,
  journal 2026-12-15): "LEANING: spend NO bit at design time. A flag is owed only if, after your discussion of a losing
  regime, a mechanism ships slower in a real regime ... Every other lever is test-only (D195)." The question put to the
  owner also says: "a kit-side turn-off is also a pcrec.h bit (bit 55 is the precedent), so the question is the same
  either side." So the owner ruled on a framing in which a kit turn-off was a bit, and whose operative rule for every
  OTHER lever is "test-only".
- Q-4's recommendation answers only the bit half ("It takes no bit"). But `--memfn=` IS a public interface (cli.md
  §1.16¶1-¶3: the shipped CLI flag, a config line and `pcrec_options.memfn`), and rev 1 makes `no-pres-ctx`
  caller-facing at LC-1b, at DESIGN time, before any (b)1 regime has lost or been discussed. Under the lean's text that
  is the case the owner said waits: a public turn-off is "owed only if, after your discussion ... a mechanism ships
  slower". For it: D147 add. 9 (owner: kit per-form switches live in `--memfn=`, "D144 item 4 ... is met inside the
  kit's namespace") and D195's caller-effect rule (a mechanism that can be slower gets a public deny). Both are real; the
  recommendation should weigh them AGAINST the lean's "test-only" clause, not cite only the bit.
- What it commits main to: telling the owner that his `flip-flag-budget` agreement does not reach `--memfn=` rows. That
  is a re-reading of an owner ruling, so it must go to the owner with the lean's own text (rev 1 does address Q-4 to
  "main/owner"; good). Interlock it misses: if the owner reads it as "test-only", the kit has NO test-only channel today
  (plan.md [KIT-DENY-CLASS] status: ARV-10 "when it opens ... takes the lever channel, not an options row"), so the
  answer routes through [ARV-10-ONE-DENY], the row whose trigger Q-2 recommends re-wording away (RULING-3), and Q-3's
  "LC-1b classifies its own row (caller-facing)" pre-empts the same answer.
- Fix (S, text): drop or source the quoted lean; quote the ruled lean's "Every other lever is test-only (D195)" and the
  arch question's "a kit-side turn-off is also a pcrec.h bit" sentence; state both readings and what each commits (the
  caller-facing row at LC-1b vs a test-only lever, which needs ARV-10's channel first); make Q-2 and Q-3 conditional on
  Q-4's answer.
- Blast: Q-2, Q-3, Q-4, THE DENY bullet, checks (a)-(c) (a test-only lever would not be a `--list-axes` memfn row).

### RULING-3 — Q-2 recommends re-wording row 47 / [ARV-10-ONE-DENY]'s trigger so that the event firing it no longer fires it; the record's way is to ANSWER a fired trigger, keeping it — CONFIRMED (record) — design/maintenance
- Subject: Q-2, lines 757-758; (5), lines 183-186.
- Record: plan.md [ARV-10-ONE-DENY] (~164-169) "trigger: [FLAG-DEMOTE]'s opening, the next MF_SITE_ABI layout event,
  or a second MF_D_* bit"; size "M, kit (MF_SITE_ABI) + pcrec edit in the same commit + G2 re-cut"; architecture.md
  register row 47 the same. ARV-10 is ITSELF an `MF_SITE_ABI` event, so "the next MF_SITE_ABI layout event" is a
  BATCHING trigger: it fires so that the next seam step is the moment to weigh doing ARV-10 in it, whether or not that
  step touches a deny. Re-wording it to "a layout event that touches a deny channel" removes exactly that batching
  check, for this and every later seam step (kit RM-1's walker-kind step, D211 DIS-5, is next).
- Precedent in the record: the row's FIRST trigger ([FLAG-DEMOTE]'s opening) already fired and was ANSWERED, not
  re-worded (plan.md [KIT-DENY-CLASS] status 2026-12-16: "The kit (2026-12-15): ARV-10 is not in flight; when it opens
  it takes the lever channel, not an options row"). Rev 1 itself answers D198's fired trigger and R-55 (5)'s ordering
  in place.
- The merits for NOT bundling are already in rev 1 ((5): bundling would hold main's unit 4 on an unrelated design). That
  is the answer to give: "fired at LC-1a; considered; not taken because ...", trigger kept.
- Interlock: if Q-4 is answered "test-only" (RULING-2), ARV-10's lever channel is the deny's only home, and the trigger
  fires for a reason the re-wording would hide.
- Fix (XS): Q-2 becomes "row 47's trigger fires at LC-1a; recommended: record it answered (not bundled, reason (5));
  keep the trigger", conditional on Q-4.
- Blast: Q-2 and (5)'s last bullet. Code: none.

### RULING-4 — The spec-hunk owner/commit text contradicts itself and departs from the K ruling's letter without saying so; ¶11 has more than one clause that goes false — CONFIRMED (text + spec quotes) — doc (contract, D80)
- Subject: "What moves bytes, abi and spec", lines 544-560.
- (i) Contradiction. Lines 544-545: the hunks are "owned by pcrec's unit 4 ...; the kit writes the kit-side wording,
  main lands it with unit 4's commit". Lines 554-558: "the `pres-ctx` row's entry in §6¶8a and the ¶8b floor are the
  KIT-SIDE hunks ... and they land in LC-1b's commit". Both cannot hold. The kit manager's ruling, read literally (r251
  review, "Manager's ruling", K): "the spec hunks are owned by pcrec's unit 4, where the fact is first stated (D80). The
  design names them; the kit writes the kit-side ones." It assigns OWNERSHIP of all hunks to unit 4 and only the
  WRITING of the kit-side ones to the kit.
- (ii) On the merits, LC-1b is the RIGHT commit for the row hunks: LC-1b makes `--memfn=no-pres-ctx` an accepted
  spelling (today an unknown option is refused, cli.md §1.16¶2) and adds a `--list-axes` row, a caller-observable change
  that D80 requires in the same change; registry.md §6¶8 ("raised in every change that adds a kit row") and memfn
  NOTES.md:154 say the same; `run-verify-wide` is the precedent for a row that moves nothing yet (registry §6¶8a: "the
  deny moves nothing yet"). So the design should SAY it reads the ruling's "kit-side ones" as also landing at LC-1b by
  D80, flag that as a reading for the kit manager to confirm, and delete the contrary clause at 545.
- (iii) Mis-sorted half: line 557 puts "§2.43¶3c" wholly in unit 4, but lines 559-560 give it two parts, of which "the
  new scalar row named beside `no-precheck-assign-byte`" is a ROW-existence hunk (LC-1b by the note's own rule at
  554-556). (¶3c's "The one today is `--memfn=no-precheck-assign-byte`" is already loose at T, since registry §6¶8a lists
  the fd-*, window-*, span-* rows as `scalar` too; the hunk should not repeat it.)
- (iv) match_api.md §6.3.7¶11 (build tree :2573-2577) has THREE clauses PC1 falsifies, the design names one: "no
  occurrence of the landmark has its position 0 in `[...,c)`" (named), "(where that is the whole run, `c` is the least
  occurrence)" and "or `n` when there is no candidate, and then no occurrence (the position itself is meaningful ...)".
  Under PC1, `n` is returned while context-failing occurrences exist. The hunk should name all three (one re-wording
  "occurrence WHOSE STATED CONTEXT HOLDS" covers them if applied to each).
- Effort XS. Blast: the spec-hunk list; unit 4's and LC-1b's briefs.

### RULING-5 — A fifth enumeration of the kit's deny rows is unnamed: the record-first identity gate's hand list `IDENT_MEMFN` (scripts/emit_sweep.py:4038-4041), which is also the one CORPUS check of "denied = today's bytes" at unit 4 — CONFIRMED (code read) — maintenance / check adequacy
- Subject: "The enumerating checks the deny row meets", lines 566-578 ((a)-(d) only); THE PC2 IDENTITY GATE, line 604
  ("emit_sweep cannot see it, because the corpus states no context").
- Code at the build tree: `IDENT_MEMFN = ("vrun-w32", "vrun-w16", "vrun-kb", "vrun-trim", "vrun-pad",
  "precheck-assign-byte", "fd-d1", "fd-pres-g1", "fd-pres-pick", "pres-set-lead", "window-search", "window-skip",
  "run-verify-wide")` feeds `ident_arms` (:4170-4171: one `memfn-<row>` arm, `--extra=--memfn=no-<row>`, per entry) of
  the record-first identity gate (D182, `--list-ident-arms`). It is a HAND list: `grep -rn IDENT_MEMFN scripts tests
  Makefile` finds only its definition and that loop; nothing ties it to `--list-axes` (13 of the 16 rows today; the
  span-* rows are absent), so a missed addition is SILENT. `run-verify-wide` (inert today, like `pres-ctx` at LC-1b) IS
  in it: the precedent.
- Why it matters beyond bookkeeping: from unit 4 on, the `memfn-pres-ctx` identity arm compares the tree under
  `--memfn=no-pres-ctx` with the reference under the same flag over the whole corpus. At unit 4's gate (reference =
  main before unit 4, which already has the row from LC-1b) that is exactly "denied = today's bytes" on REAL sites,
  the premise arm A of (b)1 rests on. Line 604's "emit_sweep cannot see it" is true before unit 4 only; the G2 PC2
  identity gate covers synthetic sites, this arm the corpus.
- Fix (XS): add (e) "scripts/emit_sweep.py `IDENT_MEMFN` gains `pres-ctx` at LC-1b (silent if missed; the LC-1b brief
  carries it as a rule, as (c))"; re-word line 604 to "before unit 4"; name the arm in unit 4's gate.
- Blast: checks list, unit 4 gate column. Code: scripts/emit_sweep.py:4038.

### RULING-6 — The `pc` table fires ride-along register row 46 ([ARV-8-REACH-TABLES]: "the next new declared table"); rev 1 neither takes nor answers it, and check (d) names the wrong home of the REACH walk — CONFIRMED (record + code) — maintenance
- Subject: check (d), lines 577-578 ("the `pc` table joins the trace's exit REACH walk (the walked tables named in
  rows_check.py)"); "The CHOICE table `pc`" (a first-match table walked by `kit_walk`, each row with its gate
  contract, lines 382, 435-437); Q-7's "This note's shape needs only mapped sites" (lines 767-769).
- Record: docs/dev/guide/architecture.md register row 46 "REACH from the declared tables, not a hand list (ARV-8) |
  ... | gate.c:907-913; the 4 `*_row_contract`s | the next new declared table (= row 19's event) | ... | the hand list, 4
  enumerators | open"; plan.md [ARV-8-REACH-TABLES] the same trigger. `pc` is that next declared table.
- Code: the REACH walk is gate.c `reach_print` (:907-913), a hand chain `pass == 0 ? kit_arm_contract(i) : pass == 1 ?
  rc_row_contract(i) : pass == 2 ? fn_row_contract(i) : fd_row_contract(i)` over 4 passes. For PC1/PC2 to print REACH
  (which rows_check.py section A requires of rows.tsv), the build adds a fifth `pc_row_contract` and a fifth pass:
  exactly the hand-list growth ARV-8 exists to stop. The walked tables are named in gate.c, not in rows_check.py
  (rows_check.py only reads the REACH lines).
- So: (1) register row 46 FIRES at LC-1b; the design must take it (registration from the declared table) or answer it
  (not taken; the fifth enumerator added; reason), as it does for rows 47 and D198; (2) gate.c is a site outside both
  maps Q-7 relies on (flipcand_arch H7's kit list: compose.c, presence.c, window_parts.c, precheck.c, generic.c, kit.h;
  spans_arch rev 3's maps do not name `reach_print`), so Q-7's premise "needs only mapped sites" is not true as
  stated; (3) REACH_ROWS is 64 (gate.c:872, "39 at R17-b' B1, with room"): two rows fit, held.
- Fix (XS-S): name row 46 in (d) with its answer; correct (d)'s home to gate.c `reach_print`; add gate.c (and kit.h,
  memfn.h, trace_format.md) to Q-7's touched-site list or re-word its premise.
- Blast: (d), Q-7, LC-1b's unit row. Code: memfn/src/gate.c:907-913.

### RULING-7 — The owed abi-wording list (M) misses a live pre-D207 directive: memfn/docs/responses.md's PROTOCOL tells every `done:` to state "the abi event it rode (pcrec abi N -> N+1)" — CONFIRMED (grep) — maintenance/doc
- Subject: "Owed: the abi-wording rewording", lines 685-699 (its grep covers three files only).
- Build tree: memfn/docs/responses.md:12-13, the ledger's standing format: "`done: <date> — <kit commit>, MF_VOCAB <n>
  if the vocabulary moved, the abi event it rode (pcrec abi N → N+1), both-layer readings (D147)`". It is the template
  R-55's own `done:` will be written to, and under D207 R-55 rides NO pcrec abi event (rev 1: LC-1a "NOT a pcrec `abi`
  event", unit 4 "no `abi` step"). Found by `grep -rn -i "abi event" memfn/` (journal/wake excluded); the other hits are
  history (memfn.h ABI log comments, G2X_REPORT.md, requests.md items), rightly left.
- Fix (XS): add responses.md:12-13 to the owed sites ("the abi event it rode, if any (D207: interface/scaffolding
  only)"), and widen the stated grep to `memfn/` with the history exclusions named. The kit owns this file (one
  writer), so no main proposal is needed for it.
- Blast: the Owed list.

### RULING-8 — Q-6 asks main to rule what D212 and R-55 already rule; by the M precedent (Q-5) it is withdrawn, not asked. The questions header also omits Q-7 — CONFIRMED (record) — doc
- Subject: Q-6, lines 764-765 ("Recommended: carry it now, as D212 requires"); header lines 750-751.
- Record: D212 (decisions.md ~10480): "A union (hull) position (b) states crosses marked NOT exact (D168), so a later
  proof reader cannot misread it." R-55 Asked (1): "The per-position EXACT/HULL mark is part of the fact." The D77
  tension Q-6 names is answered by the owner's ruling itself; rev 1's own recommendation says so. The kit manager
  withdrew Q-5 on exactly this ground ("D207's Consequences already hand the wording to the kit").
- Fix (XS): move Q-6 to a "ruled" line (D212; the firewall rule and the flip-every-mark G2 control stay as the design's
  obligations). Line 750 lists "Q-1, Q-2, Q-3, Q-4 and Q-6" as main's while Q-7 is also headed "(main; NEW)": add Q-7
  (and RULING-1's D198 question).
- Blast: the open-questions list only.

## PROBED-AND-HELD

Compiles used: 0 of 40 (a records lens: every check is a quote, a grep or a code read at 6c2473822). No witness was
run, so no witness length applies (min/max w and subject length: n/a).

Owner and record quotes verified WORD FOR WORD at the freeze (17 held, 1 unsourced = RULING-2):
- R-55 "design first" (requests.md:1132 heading), "Reads at or above 0 but below the attempt's `lo` are legal"
  (:1141), the Gate (:1176); "kit-start: go" and the R-55-first order (priority note, :1181-1187).
- `context-producer-home` ("foobar" with starting index -3): REQ-LOOKAROUND.md "2026-11-18 OWNER RULING".
- integration.md §14.5 "The kit may test an OPTIONAL term or not" (:7262-7263; rev 1 lower-cases "the"); §14.7's
  `floor` default "0" (:7404-7406).
- memfn.h:39 "layout and meaning of every struct below"; `MF_SITE_ABI 30`.
- flipcand_design.md V2 (:859); "NEGATIVE WIDTH-1 MEMBERS: NOT TAKEN" (:568).
- flag_demote_map.md:788-789 (row 47); D207 Consequences "The memfn files are the kit session's to reword".
- D198 revisit trigger and "the hull is not needed" (quotes right; the reading is RULING-1).
- registry.md §6¶8 "raised in every change that adds a kit row", §6¶8a `precheck-assign-byte` "one `memchr` behind the
  empty test finds it", §6¶8b floor 16; cli.md §1.16¶1 "the rows are the `memfn` section of `--list-axes`";
  match_api.md §6.3.7¶11 "LEAST CANDIDATE" clause (:2573-2574).
- pffind.c:225 "a term below the candidate needs `floor` to be lo's text"; finder.c:767 "a presence link is a PROVEN
  fact"; memfn/CLAUDE.md:9, NOTES.md:55/:73/:154, SKILL.md:19/:83-90 as cited.
- The kit manager's r251 ruling, five points read literally: every disposition accepted (rev 1's REVISION table maps
  A-X), W (held), M (PARTLY, RULING-7), N (held), K (PARTLY, RULING-4).
- Q-4's "Main's stated LEAN ... 'not a public flag'": NOT FOUND in any record at the freeze (RULING-2).

Ruling pairs checked against the subject (held unless a finding says otherwise):
- D212 FILTER (reject only, no proof, no verify request) vs PC1/PC2 and the firewall: held (no context enters proof[],
  pres_proof, mf_class; mf_ask never asks pc).
- D212 hull-crosses-NOT-exact vs `ctx_exact` and Q-6: held (Q-6 is already ruled: RULING-8).
- D212 `flip-recovery-bar` / flipcand V2 vs "no narrowing form": held (b0 dropped; LC-2's trigger fires only after the
  owner's discussion).
- D212 `flip-build-go` + its scope addendum ("The kit work is not held by optimization hold"): kit design/build work on
  R-55 is outside the hold; held.
- D211 DIS-5 (ii) (walker kind on the ADVANCE site at RM-1) vs (5)'s two separate MF_SITE_ABI events: held; matches
  flipcand_design register row 47's default "TWO separate `MF_SITE_ABI` events".
- D207 vs LC-1a "NOT a pcrec abi event" and unit 4 "(B) re-pin at the SAME abi": held (no stamp, comment or declaration
  moves per TEXT FACTS; pcrec's MF_SITE_ABI readers are symbolic, src/gen/memfn_sites.c:499, tests/memfn/*_check.c;
  known.c:358's comment cites "MF_SITE_ABI 30" and is found by the D94 grep at LC-1a).
- D80 vs the row hunk at LC-1b: held on the merits (RULING-4 is about the text, not the placement).
- D147 add. 9 / D144 item 4 vs the `MF_OPT_DENY` row: held (kit switches live in `--memfn=`, "D144 item 4 ... is met
  inside the kit's namespace").
- D195 vs "caller-facing": held as ONE reading; the ruled lean's "test-only" clause is the other (RULING-2).
- D168 {set, includes-absent, exact} vs the general form: held. D168 add. 4 (width-1 negative lookbehind parked): held.
- D186 / D210 vs P4 (PC2 at a SIMD rung, layer report never judged): held.
- registry §6¶7 "born with the change that moves an emitted byte" vs a row born at LC-1b that moves nothing until unit
  4: held by the `run-verify-wide` precedent ("the deny moves nothing yet").
- [KIT-DENY-CLASS] trigger "the next `MF_OPT_DENY` row" fires at LC-1b: correctly raised (Q-3); its recommendation
  depends on Q-4 (RULING-2).
- [ARV-10-ONE-DENY]/row 47 "the next MF_SITE_ABI layout event" fires at LC-1a: correctly raised; the re-wording is
  RULING-3.
- `MF_OPT_DENY` rows 15 and registry floor 16 (15 deny + the `span-loop` pair row): the "other 15 rows" of Q-3 match
  plan.md [KIT-DENY-CLASS]'s count.

Owner questions on the merits (RULING-n where not held):
- Q-1 (terms for members, span for the run): HELD. One entry per fact, one context reader (`kit_pres_ctx`); D191.3's
  "never a second wider fact" and `context-producer-home`'s ONE span are kept (one widened entry each, no second
  record). Commits main's unit-4 builder `req_pres_spans` to two spellings; reopens nothing ruled; its reason (no stated
  "absent" position today) holds at the freeze (flipcand "NOT TAKEN").
- Q-2: RULING-3. Q-3: held as a reading, conditional on Q-4 (RULING-2). Q-4: RULING-2. Q-6: RULING-8.
- Q-7 (leave `wf_lower` out of R-55): HELD on the merits (byte-identical cleanup, a mapped-change trigger); its premise
  "needs only mapped sites" is not true as stated (gate.c, RULING-6). Recording it as an architecture.md register row
  with that trigger would give it a home that is grep-found later.
- Main register row 10 ([MEMFN-UNBOUNDED-SPANS], flipcand_design "fires only if C-b1 counts a mover needing more"):
  C-b1 counts 10 entries cut at 8 (flipcen_report.md:59); whether that fires row 10 is main's call at unit 4, and rev 1
  states the cut (line 726). Not a kit finding.

## End
CRITIC COMPLETE
