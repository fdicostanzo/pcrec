# fliprev report: [FLIP-LOSSES] design rev 2.2 (unit 2d to option (b), D168 add. 5)

Lane fliprev (opus), 2026-12-18, branch lane/fliprev cut from main 458649680. Design only (no build go; nothing
under src/, cli/, lib/ or memfn/ edited). Deliverable: docs/design/dfa_engine/flipcand_design.md rev 2.2, commit
e1984d35f.

## Summary

STATE: done. Rev 2.2 re-specifies unit 2d (arch RM-7) under the owner's ruling `item-home` (D168 add. 5, option
(b)) and makes every section that relied on the item move consistent with it. No STOP: LC gets every input unit 4
needs without reading the run walk (details under "Open points", item 1).

PREMISE TEST (both as the brief predicted):
- The five anchored rows sit in src/facts/req.c: `grep -l 'SAB_FILE="src/facts/req.c"'
  tests/mech/sabotages/S337[23678]_* | wc -l` prints 5. `python3 -I scripts/anchor_map.py
  src/facts/req.c:rb_look_item src/facts/req.c:rb_ctx_item src/facts/req.c:rb_zero_look_pos` places S3372, S3373 and
  S3378 in `rb_look_item`, S3376 in `rb_ctx_item` and S3377 in `rb_zero_look_pos`, each with count 1. (Grepping the
  ids inside req.c prints nothing. The anchors are SAB_BEFORE texts in the row files, not ids in the source.)
- desc.c has no run type: `grep -n 'RbWalk\|RbRuns\|rn_' src/facts/desc.c` prints nothing (rc 1).

THE 2d SHAPE (H1 "THE LOOKBEHIND DESCRIPTIONS AND RM-7"; "Small refactors" 2d). Two parts, landed together:
1. THE RULE, a byte-identical refactor. desc.c gains the piece description's per-kind rule, the mirror of the head's
   `pcrec_ph_node`. It also takes the byte alphabet, which is req.c-static today. The run walk's DEFAULT description
   writes read the rule. Its restored-arm rows keep their own `none`. The item's functions are not touched, and the
   guard reads nothing new.
2. THE FACT, the "lookbehind descriptions" (new, E2). For each positive lookbehind it states the body's width groups.
   Each group is an exact per-offset byte set, built from the lowered IR through the rule.
   - PF_FACT row: epoch 2, PF_CORE, deny 0, xdeny 0, owner a NEW src/facts/ derivation file, depends "".
   - Read by LC's derivation through a non-pass `pf_ask(..., false)`, so its listing reads `used no`.
   - `--emit-facts` gains one row per encoding. The facts_listing.md §4.1.2 hunk lands at the build.

Two corrections the ruling needed, each argued in the text:
- desc.c cannot OWN a PF_FACT row. The owner column is the list of files allowed to include `facts_derive.h`, and
  desc.c is the node-grain carve-out that must not include it (`grep -n '^CARVE=' tests/codegen/run_facts_checks.sh`
  prints `CARVE="src/facts/desc.c"`). So "a desc.c producer" is read as: the RULE belongs to desc.c, and the
  derivation that walks and stores belongs to a facts owner file.
- A second walker of the description would re-spell the per-kind rule that the walk spells inline today
  (`grep -c 'desc = ' src/facts/req.c` prints 15). So the rule moves into desc.c before the second walker exists, as
  the head's rule did at L1 (`grep -n 'pcrec_ph_node' src/facts/req.c src/opt/altnf.c | wc -l` prints 8).

## Changes by section

Every rev 2.1 passage that cites RM-7, "the stored item" or the item's move, with what rev 2.2 does to it:
- STATUS: rev 2.2 header (ruling, F1-F4, unit states: 2a/2b LANDED d8f9ea6b9, 2c BUILT on lane/flipref2 ae894f6e8
  under r247, 2d re-specified). "Nothing here adds a site" becomes "until rev 2.2". The departures list grows from
  FOUR to FIVE: (5) is RM-7's site map under add. 5. Item (4) points at the renamed H1 subsection.
- Goals, G4: (b) reads the lookbehind width groups from ONE description-layer producer; the item stays the walk's.
- Design summary, item 2: rewritten (the item stays private; RM-7 = the rule + the fact; the H1 superset decision is
  kept). Item 6: 2a/2b LANDED, 2c BUILT, 2d "as revised".
- H1, THE POSITIONS: NEW paragraph "HOW LC FINDS P(e) WITHOUT THE WALK". Rev 2.1 defined a RUN's P(e) through
  `rr_alt_union`, which is walk provenance. Rev 2.2 finds a SUPERSET from facts and the IR: a position counts if its
  set MEETS the entry's position-0 set inside the entry's stated offset window. That window is
  `[pcrec_run_omin, whole_maxoff]` for a run and `[0, req_set_maxoff[b]]` for a member. The test is "meets", never
  "contained in", because a guard can narrow a run (`(?=b)[ab]cd`). Every worked example keeps its P(e).
- H1, THE ALIGNMENTS: the meet is "intersection, the rule the walk's meet applies", computed by LC. "Item" there means
  a stated description. Nested lookbehinds are placed by LC itself, and one it cannot place constrains nothing.
- H1, EXACTNESS: the exact mark reads the description's own `PdGroup.exact`; no item bit is read.
- H1, "THE ITEM AND RM-7": replaced by "THE LOOKBEHIND DESCRIPTIONS AND RM-7". It covers:
  - what the item is (three facts, each with its command), and why it stays;
  - the rule (1) and the fact (2): inputs, output, one walk, the PF_FACT row with its reasons, its readers;
  - a new "WHY THIS IS NOT A SECOND PRODUCER" (G4): not of RUNS, and not of the left-context SETS, which have one
    producer (the description) and two readers;
  - the H1 superset decision, KEPT and restated (nothing gains a superset form; S15 is not touched);
  - "WHY LC IS NOT A SECOND PRODUCER", with its inputs updated to the fact, the entry facts and the IR.
- H1, WORKED: "the item's extent" becomes "the lookbehind's extent".
- H2: no change (it cites no item).
- H7, PCREC'S OWN READERS: F1 applied (nine reads by role; `req_site_define`'s second read is the entry's `need`).
  2b's landed names are added (`req_pres_byte`, `pcrec_memfn_pres_kind`).
- D186 table: the RM-7 row becomes "arch RM-7 as revised"; the new fact moves no emitted byte.
- Census, unit table: 2a/2b LANDED, 2c BUILT. 2d is re-sized to M: the rule, the alphabet, the walk's default writes,
  one owner file, the row, the listing hunk, a fixture check, five sabotage rows, no re-anchors. Its gate: byte
  identity, and the facts stream identical except for the named new row.
- Small refactors: the intro gives the unit states. 2a adds F4 (scanedge.c's three local spellings, a PLAN ride-along
  on register row 52) and LANDED (`dfa_edge_stays`, S4610). 2b adds F1, F2 (S459 re-anchored) and LANDED. 2c adds F3
  (the `seedit-pre8-s1g` witness corrected) and BUILT. 2d is rewritten. Within it, [CTX-SIDES-PRODUCER] no longer
  "owns this unit": it moves the item only if it needs the walk's item.
- Units and landing order, item 2: 2d as revised, plus the unit states. Item 4 ((b)1) changes:
  - "the item's width groups" becomes "each lookbehind's stated width groups";
  - depends `req_whole_run req_set req_set_maxoff` plus 2d's fact. `req_set_maxoff` is new: the member window of
    H1's P(e) rule reads it.
  - the non-pass mechanism is stated (`pf_ask(..., false)`, so no `_stated` accessor for 2d's fact);
  - "LC reads NOTHING of the run walk".
  Item 5 ((b)2) cited no item: unchanged.
- What is deleted: the RM-7 bullet now names the byte alphabet and the inline per-kind choices; the item is NOT
  deleted. "Prevented" adds "a second spelling of the description's rule". "Withdrawn" adds rev 2.1's move and
  re-anchors.
- Answer-risk tests, T-WIN: adds nested-lookbehind shapes (`(?=(?<=ab)c)cd`, `(?<=(?<=a)b)cd`, `x(?=(?<=ax)y)yd`) and
  guard-narrowed RUN entries (`(?=b)[ab]cd`, `[ab]cd(?<=bcd)`). These are what LC now places itself, where the walk's
  item (S3372/S3378) used to.
- Sabotage rows: `lc-offset-shift` is reworded. [2d] goes from "no row, five re-anchors" to five new rows by name:
  `lbdesc-first-group-only`, `lbdesc-negative-listed`, `lbdesc-ctx-next-as-prev`, `lbdesc-nested-skipped` and
  `pdrule-split-as-copies` (one plant, two readers, after the r246 lesson).
- Kit requests (KR-1, KR-2): checked, cite no item or RM-7. Unchanged.
- Register and roadmap rows: row 52 adds the LANDED state and F4's ride-along. No other row cites the item.
- Standing questions, 3: "RM-7 and (b)1" becomes "2d (its new fact) and (b)1".
- Today numbers: new C-T7 with every rev 2.2 "today" claim and its command.

F1-F4 placement:
- F1: H7 and 2b.
- F2: 2b.
- F3: 2c.
- F4: 2a and register row 52.

## Sites and anchors

`python3 -I scripts/anchor_map.py` at main 458649680, over every function the revised 2d touches or names as
untouched. Each line gives the row, the file, the anchor's count, its line and the enclosing definition.

Touched by 2d (the walk's description writes, its config line, desc.c's combinators and rule neighbour):

| row | file | count | line | function |
|---|---|---|---|---|
| S1910 | req.c | 1 | 1210 | `rb_rep_unit_val` |
| S3374 | req.c | 1 | 1207 | `rb_rep_unit_val` |
| S1907 | req.c | 1 | 1873 | `pcrec_req_walk` |
| S3382 | req.c | 1 | 1886 | `pcrec_req_walk` (pair 2) |
| S1653 | req.c | 1 | 1538 | `rb_row_into` |
| S1927 | req.c | 1 | 1538 | `rb_row_into` |
| S1887 | req.c | 1 | 1633 | `rb_walk_at` |
| S465 | req.c | 1 | 1571 | `rb_walk_at` |
| S1886 | desc.c | 1 | 153 | `pcrec_pd_cat` |
| S1920 | desc.c | 1 | 187 | `pcrec_pd_pow` |
| S1891 | desc.c | 1 | 333 | `pcrec_ph_node` |
| S3357 | desc.c | 1 | 322 | `pcrec_ph_node` |
| S299 | facts.def | 1 | 60 | the `REQ_PIECES` row |

Notes:
- The new rule must not repeat the anchor text of S1891 or S3357; both quote `pcrec_ph_node` case arms.
- The new facts.def row must not repeat S299's quoted row.
- No anchor sits in `rb_gap_into`, `rb_class_into`, `rb_zero_unit_into`, `rb_assert_into`, `rb_rep_exact_val`,
  `rb_rep_split_val`, `rb_rep_best_val`, `rb_rep_gap_val`, `rb_pd_join`, `rb_pd_same`, `rb_init`, `rb_cat_into`,
  `rb_alt_into`, `rb_zero_item_fin`, `rb_zero_item_into`, `rb_guard_of_head` or facts.c's `pf_derive`. The tool
  printed no row for them.

NOT moved (the item; rev 2.1 would have re-anchored them): S3372, S3373 and S3378 in `rb_look_item` (lines 1443,
1451, 1450), S3376 in `rb_ctx_item` (1473), S3377 in `rb_zero_look_pos` (1382). Each has count 1.

Rows anchored in `req_pres_spans` (C26: S1101, S1102, S3048, S3412) bind 2b and (b)1, not 2d.

## Open points

1. STOP RULE (not fired): does LC truly need walk state? Rev 2.1 left one walk read implicit: a RUN entry's P(e)
   "in every branch the walk united" (`rr_alt_union`), which no fact carries. Rev 2.2 replaces it with a fact-derived
   SUPERSET. It reads the entry's sets and its stated window from `ReqRun` (`pos[0]`, `pcrec_run_omin`,
   `whole_maxoff`), `req_set_maxoff`, and the IR. The superset is sound, because a superset of P(e) only widens the
   union, and it gives the same P(e) on every worked example. A critic should check two things: the "meets" test,
   and that the window bounds every guaranteed occurrence. The second rests on `ReqRun`'s invariant F, quoted from
   facts.h. This is the one place rev 2.2 changes LC's DEFINITION, not only its plumbing.
2. ARCH NOTE (manager's call, an addendum?): option (b) changes the note's site map for RM-7.
   - S15 is now AS-IS.
   - The sites are now desc.c (the description's per-kind rule and the byte alphabet), req.c's description writes,
     and one NEW src/facts/ owner file with its facts.def row. None of these is mapped.
   - The note's lines on RM-7 (r237 N-1) and its "facts -> gen, the left-context item" seam row
     (`--emit-facts` row "for the stored item") say "the desc.c move and the stored fact fire". Under add. 5 that is
     not so.
   - The design reports this as departure (5) and does not design around it.
3. "A desc.c producer" vs the carve-out: the ruling's wording read literally (desc.c owns the fact) breaks
   [facts-include] (`run_facts_checks.sh` CARVE). Rev 2.2 reads it as the rule in desc.c and the derivation in a
   facts owner file. If the manager or owner meant desc.c should stop being a carve-out, that is a different change,
   with its own check edit.
4. WHEN THE FACT LANDS. Rev 2.2 keeps it in 2d, a unit before its reader. The case for 2d: unit 4 is census-justified
   and scheduled, and a wrong description then reds its own fixture check at 2d. RULING-5's precedent (the membership
   accessor was booked to its first reader) points to unit 4 instead. This is the manager's call; either is
   answer-identical.
5. THE WALK JOINS THE RULE in 2d (byte-identical). The alternative is a producer-only 2d, with the walk joining
   later, which would leave two spellings of the per-kind rule in the meantime. It is rejected in the text, citing
   src/facts/CLAUDE.md's "HAND RE-SPELLING" and the `pcrec_ph_node` precedent. This makes 2d touch req.c's
   description writes, but none of the item's lines.
6. `A_REP`'s width-0 row: the walk decides it by `runs.maxw == 0`, and the rule by "only width-0 groups" in the body's
   description. I argued these agree under default arms (every wall has unbounded width). The gate is what proves it:
   facts stream 6's `req_pieces` must not move. A mover there is a STOP for 2d.
7. SUMMARY DRIFT, not caused by this lane: `python3 -I scripts/summary_lint.py --drift` names
   docs/summary/checkers_lookaround.md (anchor [FLIP-LOSSES]) and docs/summary/search_kit.md (memfn/docs/requests.md,
   [FLIP-LOSSES]). Both were verified at be39d948b; the plan row and the ledger moved since. Separately,
   checkers_lookaround.md's "flipcand_design.md rev 2.1 (r244)" will read stale once rev 2.2 lands. I did not edit
   it, because a `verified:` bump needs the whole summary re-checked against the other drift.
8. The `seedit-pre8-s1g` witness text (F3) and the S459 note (F2) record what the build lanes found. Neither has been
   re-checked here.

## STATE AT HANDOFF

- Branch lane/fliprev: design commit e1984d35f, plus this report's commit.
- Rulings file docs/dev/lanes/fliprev_rulings.md: read at start, before the design commit and before this report.
  It is empty, so the last R-n applied is: none.
- Owed runs: none (design only; no build, no make test, no sabotage run).
- Not done (by brief): no src/, cli/, lib/ or memfn/ edits; no facts_listing.md hunk (it lands at the build, D80); no
  sabotage ids (named only).
- Scratch: $PCREC_TMPDIR/scratch/fliprev/ (f2.md, a copy of lane/flipref2's report; h1new.txt and 2d.txt, edit
  inputs). Not committed.
