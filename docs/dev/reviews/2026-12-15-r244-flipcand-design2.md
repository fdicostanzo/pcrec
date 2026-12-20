# Review r244: flipcand design rev 2 (DESIGN mode, RE-CHECK before the BUILD GO), 2026-12-15

DRAFT by the r244 coordinator. Every disposition is PROPOSED; the manager rules them.

## Subject

- Design: docs/design/dfa_engine/flipcand_design.md rev 2 (PROPOSED), commit db8055fe8 (branch lane/flipdes2; head
  b2cf8fc37 adds only the lane report). Rev 1 (9a46a5f24) was r242 (NOT READY; F1-F19 ruled).
- Accepted arch note: flipcand_arch.md rev 3. Client: the kit's spans_arch.md rev 3, d4bf8bb0a (unchanged since r242).
- Build tree: main 8d086dcd2 (the lane's base). Code-identical to the design's T 921f1eac6 and to r242's build tree
  (empty `git diff --stat` over src lib cli memfn tests scripts). Rulings frozen at 8d086dcd2 (D211, D212).
- FREEZE DRIFT at hand-back: main moved to 39349f6ef (r243 flagmap2 review filing only). No change under src, cli,
  lib, memfn/src, tests, decisions.md or plan.md. None.
- FREEZE NOTE: the design's own evidence (its 17-arm drill, C-T5/C-T6 scripts) lives in the author's scratch, denied
  to the round; it was NOT re-run (the coordinator's attempt to read it was refused by the permission layer). The
  soundness lens re-derived the rule from the text and spliced it independently, which covers the drill's claims and
  more. C-T5/C-T6 rest on r242's re-run (ESTATE-1/-2) plus the corrected text.

## Overall verdict (PROPOSED)

READY WITH LISTED TEXT FIXES. No answer-level defect in the rule as written: the soundness lens spliced rev 2's LC
rule into 71 real artifacts across every ruled family (3+ position alternation, nested repeats, unequal lookbehind
alternatives, case-insensitive, `-e utf8` multi-byte and continuation-byte landmarks, landmarks inside repeats), 0
diffs against libpcre2, every control 0, every sabotage reading red. Two places where the text is SILENT and a
natural reading loses answers (F1, F2 below) need one sentence each. The rest is unit bookkeeping (readers, checks,
fixtures per unit), two verdict-rule gaps (two verdicts for one outcome; no interaction/unit outcome), and one
ruling-fidelity paragraph (RM-7 / S15). Per unit (ready lens): census, arch RM-1, RM-7, (b)1, (b)2, E wiring READY
WITH LISTED TEXT FIXES; RM-5 and the kit's unit 3 READY.
Recommendation: a fix lane on rev 2.1, then the manager checks the diff against this list; a further critic round
is not needed unless the fix changes the rule's text beyond F1/F2's sentences (then a sized soundness re-run).

## Lenses as run

| lens | model | one question | why chosen | wall time |
|---|---|---|---|---|
| sound | opus | Is rev 2's LC rule, as written (H1), sound on the real emitted rx.c vs libpcre2, beyond the 17 arms (the ruled families)? + H2 hand-executed on a multi-position witness | ruled focus; claim of answer identity by proof | ~10 min |
| ready | opus | Per build unit: cites at 8d086dcd2, witnesses/sabotage can fail, separable, complete; + is the verdict rule total before data | last re-check before a build go; owns the plants | ~10 min |
| ruling | sonnet | Does rev 2 apply D211, D212 and r242's manager rulings (F5, F6 above all) faithfully? Owner quotes; standing questions | ruled optional lens; F5/F6 were rulings against the arch note | ~5 min |

3 critics, launched in one message; all three files reached CRITIC COMPLETE and lanecheck DONE; all final replies
lost (expected). Compiles: ~200 of the 1,050 budget, all before 18:45. No timing. Nothing waits for 01:00. No denied
file reached a critic (ready wrote one temp file under /tmp and removed it: a scope-mandate slip, noted).

## r242 status (by id; from the three lenses)

FIXED: F1, F2, F3, F4, F6, F9, F11, F12, F17, F18, F19, SOUND-3 (4 sub-items), SOUND-4, ESTATE-2, ESTATE-4,
READY-12, MEAS-6, MEAS-7, RULING-2, RULING-10, RULING-11 (b), RULING-13. F14 fixed in form (reopened by F9 below).
F7 fixed with one example inconsistency (F11 below).
PARTLY: F5 (F10 below), F8 / F13 (F8, F9 below), F10 (F7 below), F15 (F5, F6 below), F16 (F4 below), RULING-9
(F12 below), RULING-11 (a) (the [CLASS-RUN-SKIP] `next:` line: the manager's own record action at landing).
OPEN: none.

## Findings, consolidated, with PROPOSED dispositions

### F1: the alignment rule is silent on an UNBOUNDED piece and a WALL (backreference) between the entry and its context; such entries have PRE-site readers at T, and the min-width reading loses answers (answer, under a natural reading). SOUND-1. PROPOSED: FIX-NOW (one sentence + a witness)
- `(?<=ab)x*dq` (DFA RUN `6471@1`, K unbounded; VM `rx_reqrun`): LC at x*'s minimum width (-1 {b}, -2 {a}) gives 561
  diffs on both engines, minimal "abxdq" (libpcre2 2-5, spliced none). Coordinator re-ran it: spliced none, libpcre2
  `2 5`; the union over widths ['bx','abx'] gives `2 5`. `(ab)(?i:\1)dq` read as the group's bytes: 18 diffs
  ("abaBdq").
- desc.c 283-290 already makes a backreference/call a WALL (the description reading is sound); the text never says so,
  and "THE BOUNDS" never fires on an unbounded piece (it is never enumerated).
- Fix: in "THE ALIGNMENTS", an unbounded piece or a wall between the position and a context byte ENDS every
  alignment's map at that offset (or "LC is not stated when K is unbounded"), counted in C-b1; witness and sabotage
  row on `(?<=ab)x*dq` / "abxdq".

### F2: "LC IS NOT STATED ... on a negative lookbehind" is ambiguous on a MIXED entry; the "skip the negative alignment" reading loses answers (answer, under that reading). SOUND-3 (i). PROPOSED: FIX-NOW (one sentence)
- `(?<=ab)d|(?<!x)d` (byte `d`, K 0, handoff): LC (-1 {b}, -2 {a}) gives 115,280 diffs, minimal "d". Coordinator
  re-ran: spliced none, libpcre2 `0 1`; empty LC `0 1`.
- Fix: "a negative lookbehind constrains nothing in its alignment; the alignment still counts".
- Sub-item (DOC): say whether an all-256 position counts as "constraining" (`(?<=a[\s\S]c)d`: both readings sound).

### F3: "THE BOUNDS" reuses `PCREC_MAX_REQ_PIECES` (a MEASURED description-group cap) for a different population, and the design's own both-sides example fits it only under a hull-merge count (doc/size). SOUND-2. PROPOSED: FIX-NOW (text)
- 2 x 2 x 3 = 12 > 10 if alternatives count; 8 if `bd|ad` hull-merge. Say which count; name the cap as its own (or
  derive it) with a C-b1 count. Cutting at the bound is sound (`(?<=ab)x{0,12}d` union 0 diffs).

### F4: the F16 PF_FACT treatment is given to (b)1's row only; arch RM-7's NEW stored-item row has no columns, deny mask or tuning.md lines; (b)1's "`used` reads `no`" needs the `_stated` accessor pattern (maintenance; make test red). READY-2. PROPOSED: FIX-NOW (text)
- Coordinator verified facts.h 643-651 (`pcrec_fact_req_set_stated` etc., "NOT a pass's ask, so `used` stays").
- Fix: RM-7's row gets its PF_FACT columns and the tuning.md "Facts emptied" lines it moves (or "deny 0, because");
  (b)1's row gets its epoch and "read through a `_stated` accessor".

### F5: (b)1 re-shapes EVERY presence entry, but pcrec's own readers of that shape are not listed (maintenance; latent answer risk). READY-3. PROPOSED: FIX-NOW (text)
- Readers by role at 8d086dcd2: the member's byte via `term[0]` (emit_dfa.c 1373, 1690/1696, 10051, 10205, 10244,
  12730-12732, 12799-12801); the run/member classifier (memfn_sites.c 818-821 `pres_record`, emit_dfa.c 1600
  `req_pres_run`); the printer (memfn_sites.c 873-877 `stmt_record`: MFWSTMT content moves though it is not
  extended); kit side S1106 (`pres-omin-below-start`) if the widening is a member `omin < 0`.
- Fix: list them in (b)1 by role, say which shape each reads after KR-1's answer, define `runlen`/`members` for a
  widened entry in check 7's fixture header.

### F6: (b)1 lands a gap fixture and gap-witnessed sabotage rows that only (b)2 can state; no row is tagged with its unit (separability). READY-4. PROPOSED: FIX-NOW (text)
- Check 7's `(?<=ab)c?d` fixture (ctx_w 2) is H1's own gap example: at (b)1 its true value is "not stated". Six rows
  (`lc-relative-to-restart`, `lc-gap-wmax-only`, `lc-gap-wmin-only`, `lc-keep-free-position`, `lc-hull-marked-exact`,
  `lc-right-gap-wmin`) are (b)2's.
- Fix: tag every fixture and row with its unit; (b)1's hull fixture is gap-free (`(?<=ab)d|xd`, ctx_exact 0); add "(b)1:
  an entry with a gap alignment" to LC IS NOT STATED, counted; say which unit owns `b?(?<=ab)c`.

### F7: `seedit-unanch-rows` is declared "answer-red", but `unanch_start`'s row loop feeds only a widening the code records as NOT load-bearing; its witness is unnamed (check adequacy; r242 F10 fix-induced). READY-5. PROPOSED: FIX-NOW (text)
- Coordinator read emit_dfa.c 5076-5093 ("THE WIDENING IS BELT-AND-BRACES, NOT LOAD-BEARING ... 21 corpus artifacts and
  0 answers ... ships NO sabotage row").
- Fix: REACH-ONLY (as `seedit-pre8-s1g`), or a structural codegen detector with a named witness whose prefilter stamp
  the plant flips.

### F8: one constructed outcome gets TWO verdicts: the census STOP rule and the frozen verdict rule disagree, and C-b1 judges representative cells on instructions where the metric table says cycles only (design; D206 add. 4). READY-6. PROPOSED: FIX-NOW (text, before any data)
- (A) one regime with a recovered AND a losing cell: C-b1 proceeds; the verdict rule says LOSE -> owner first (D212
  `flip-recovery-bar`). (B) a K3 representative winning on cycles, losing on instructions: RECOVERED under the metric
  table, LOSE under C-b1. Coordinator verified the C-b1 text (STOP clauses, "instructions:u ... judged by the verdict
  rule's cell outcome") against THE METRIC PER CELL KIND ("judged on cycles:u only").
- Fix: C-b1's STOPs become the verdict rule's regime verdicts; the census's hand-edits are either a third cell kind
  judged on instructions, or judged on cycles with a timing slot budgeted.

### F9: no outcome for the 2x2 interaction or at UNIT level, and E's reference arm (DELEG, without (b)) is not the tree E lands on (design; r242 F14 fix-induced). READY-7. PROPOSED: FIX-NOW (text)
- (b) PASS, E vs DELEG PASS, B+E vs B LOSE in DENSE: E lands while main gets slower; G3 forbids it, no frozen rule
  reaches "owner". All-NEUTRAL unit: no land/drop/owner line. An arm found moving a second axis: no disposition.
- Fix: E's arm A = main at unit 6 (with (b)); B+E vs B is E's verdict; a unit-level line (any LOSE/UNDECIDED -> owner;
  >= 1 PASS -> lands; all NEUTRAL -> frozen choice now); an arm whose emit diff moves bytes outside its axis is INVALID.

### F10: arch RM-7's shape choice is presented as a READING of the accepted note's S15 WIDEN ("the item exposes its width groups; the reader unites them"; "the arch's general form is unchanged"), where the note puts a superset (union) form in the item's term (design / record; r242 F5 PARTLY). RULING-1. PROPOSED: FIX-NOW (text; no arch re-check)
- The choice itself is inside arch H1's space (the design may decide the superset-form question), and it keeps every
  item term exact, which is the safer form. The defect is the framing F5's ruling forbids ("a design does not re-read
  an accepted note by relabelling"), plus an unlisted shape change in RM-7 ("exposes its width groups") under a
  byte-identity gate, and an unargued "no second producer" claim.
- Fix: state it as H1's DECISION (superset form: NO; LC's union is reader-local per D168 add. 4), report S15 / general
  form 2 / RM-7's shape bullet to the arch owner beside the two deviations already reported, and argue in one
  sentence why LC (a derived fact whose input is the one stored item) is not a second producer. Coordinator's
  reading: an arch re-check is not needed, since H1 hands this choice to the design; the manager rules.

### F11: the EXACT rule ("exactly one alignment remains") contradicts the worked example `b?(?<=ab)c` (two alignments, marked EXACT) (doc). RULING-2. PROPOSED: FIX-NOW (one sentence)
- Either "every remaining alignment gives the same exact set" or mark the example HULL (HULL is the sound default).

### F12: smaller ruling-record items (doc). RULING-3, RULING-4, RULING-5. PROPOSED: DOC (rev 2.1)
- One unqualified "RM-1" (STATUS block); the membership accessor's move out of arch RM-1 is a third arch-note
  deviation to report.
- Register rows 40 and 47 labelled differently from the arch note (47 should read FIRES on branch B, serialised against
  [FLAG-DEMOTE]); state the default (two `MF_SITE_ABI` events) the design builds to.
- Say "D211 DIS-5's bound = the existing `more` hook: no field, no unit".

### F13: three computations the frozen verdict rule leaves to the reader (doc). READY-8. PROPOSED: DOC
- The IQR quantile method; A/A "above x1.044" as max/min of the two medians; which runs are the reference after an A/A
  re-run.

### F14 (maintenance): arch RM-7's "Checks" names the wrong anchored rows. READY-1. PROPOSED: FIX-NOW (text)
- The five rows anchored in the code RM-7 moves (S3372, S3373, S3378 in `rb_look_item`; S3376 in `rb_ctx_item`;
  S3377 in `rb_zero_look_pos`) are not named; the four named (S1101, S1102, S3048, S3412) sit in `req_pres_spans`,
  which RM-7 does not touch (they are (b)1's). Fix: RM-7 re-anchors the five in the same commit (or says
  `rb_look_item` stays in req.c, and then "Deletes req.c's private item statics" is wrong); move C26 to (b)1.

### Manager record action (not the design's text). PROPOSED: PLAN (the manager, at the landing of rev 2.x)
- RULING-11 (a): the [CLASS-RUN-SKIP] `next:` line still says `pick_skip_states` and the 192 rule retire; align it
  with D211 DIS-3 together with flipcand_arch's "What is deleted" bullet (already ruled for the landing).

## PROBED-AND-HELD (summary; full lists in review/*.md)
- sound: 71 spliced/control pairs on the real rx.c, every start offset, pools exhaustive to length 7 (5 letters;
  to 5-8 by alphabet size) + 3,000 random to 40; UTF-8 exhaustive to 6-7 over 2-4-byte code points. 0 diffs for
  the rule as written in families (a)-(e); every sabotage reading red; every control 0. Empty-meet DROP is never
  wrong (hull meets are supersets); K < 0 keyed on ANY position covers mixed-sign entries (none arises at T); cut
  before/after the union is equal. Several ruled shapes have NO landmark site at T (`(?i)(?<=ab)c?d`, `(?<=AB)(?i:d)`,
  `(?<=a)d|(?<=b)d|(?<=c)d`, `(?:(?<=a)d)+`): LC has no reader there. H2 hand-executed on `(?<=ab)d|(?<=cd)d|xd` over
  "qdcddxd" (hits closer than K + w): every step holds; the spliced artifact equals libpcre2.
- ready: every cite in the units holds at 8d086dcd2 (list in review/ready.md); RM-5's pure-stay grep gives exactly the
  two named joiners; start_readers rows 43/59 as quoted; 15 plant cases on the splice tool, all as the design says
  (8 LC answer rows red on their named subjects, union forms held, `lc-core-off` REACH-only confirmed); `.*=.*` on
  "x\na=b" = 2 5 and no corpus row exists. Verdict-rule drill: predicted outcome, no-loss/no-recovery, bimodal, A/A
  above floor, SIMD loss each reach one verdict; x1.044 is D206 add. 4's floor as ruled for F8.
- ruling: D211 DIS-1..DIS-6 + row 52 applied (7/7); D212 3/3; 11 owner quotes, 0 wording errors (flip-recovery-shape's
  primary record is the denied journal: not independently verified, as in r242); every RM-1 read (13 sites, 1
  unqualified); F6's one-span form matches `context-producer-home` and D191 item 3 verbatim. Standing questions
  answered (siblings: COVER's `cover_window`, R-53, `kit_pres_picks`, D172; unlocks each with a trigger).

## Coordinator verification (inline; no verifier agent)
Every answer-level claim is a one-call oracle repro, the rest quote/code reads, so they were checked inline:
- F1: `(?<=ab)x*dq` on "abxdq": min-width splice none, union splice `2 5`, libpcre2 `2 5`. HOLDS.
- F2: `(?<=ab)d|(?<!x)d` on "d": skip-negative splice none, empty LC `0 1`, libpcre2 `0 1`. HOLDS.
- F4: facts.h 643-651 `_stated` accessors as quoted. HOLDS.
- F7: emit_dfa.c 5076-5093 as quoted. HOLDS.
- F8: the design's C-b1 STOP text and THE METRIC PER CELL KIND as quoted. HOLDS.
- READY-1 (below): the anchor map (kit/anchor_map_rev2.tsv, built at setup) lists the same five rows. HOLDS.
Nothing REFUTED.

## Recommendation: the D27 spec-first author for T-WIN
Already ruled YES at the (b) build (r242). Add to its brief the two shape classes this round found outside T-WIN's
alphabet: an unbounded piece or backreference between landmark and context (F1), and a mixed positive/negative
lookbehind entry (F2).

## Lessons for the guide (PROPOSED)
1. The soundness lens's two new findings were both SILENCES (a class the rule's text never enumerates: unbounded
   pieces, walls, mixed-sign alternatives), not errors in what it says. Proposed soundness-row addition: "for a rule
   stated over an ENUMERATED set of piece kinds, list every piece kind the description builder knows (desc.c's arms)
   and drill one witness per kind the text does not name, under its most natural reading."
2. The ready lens found the re-check's best structural finding by running the anchor map the coordinator built at
   setup over the NEW unit (RM-7): the design named the anchors of the function it attaches to, not of the code it
   moves. This is already in the skill (r50/r51); it worked because the coordinator ran it, so keep it a coordinator
   setup step, not a critic option.
3. A verdict rule and a census STOP rule frozen in two sections of one design gave two verdicts for one outcome.
   Proposed readiness-row addition: "when a design freezes more than one decision rule over the same outcomes (a
   census STOP and a build verdict), drill each constructed outcome through ALL of them and require the same verdict."

## Manager's rulings (2026-12-15, session 159)

Verdict ACCEPTED: READY WITH LISTED TEXT FIXES. F1-F11 and F14 FIX-NOW (text, rev 2.1, lane flipdes21; no further re-check): F1 states the unbounded-piece and wall (backreference) cases (the context is not stated across them, or is stated by a rule the drill proves); F2 states the mixed-sign entry (a negative alternative is never skipped as if absent); F8/F9 make ONE verdict per outcome (the census STOP and the frozen verdict rule reconciled into one table) with the 2x2 interaction and unit-level outcomes. F10: the arch note is NOT re-checked: rev 2.1 states RM-7's shape as the design's decision under H1 (inside the note's S15 WIDEN), not as a reading of it. F12, F13: DOC in rev 2.1. PLAN: the [CLASS-RUN-SKIP] next: line and flipcand_arch's two stale sentences ("What is deleted" retiring pick_skip_states; RM-1's "skip-selection call only") are aligned by the manager when rev 2.1 lands. D27 author for T-WIN: YES at the (b) build. Lessons 1 and 3 ACCEPTED into critics.md; lesson 2 is already in the skill (noted).
