# Lane fliprev2 report: flipcand_design rev 2.3 (review r248) and the R-c arch addendum

## Summary

docs/design/dfa_engine/flipcand_design.md goes from rev 2.2 to rev 2.3. Every FIX-NOW and DOC disposition of review
r248 (docs/dev/reviews/2026-12-18-r248-fliprev-design.md on main) is applied as the manager ruled it, together with
the rulings R-a and R-b. docs/design/dfa_engine/flipcand_arch.md gains a dated addendum (R-c). The body of the arch
note is not rewritten; its STATUS header gets one pointer line to the addendum.

Answer-level fixes: F1, F2, F3, F4 and F12, with F17 as a count fix. I applied the new text to every review witness by
hand, then spliced each one into the real emitted rx.c and compared against libpcre2 10.46 using r248's kit. The kit
was copied to `$PCREC_TMPDIR/scratch/fliprev2/tools` and repointed at the main tree's build/pcrec, whose src is
identical to 2f218a41d. Results:

- 17 rule rows: 0 diffs each.
- 15 wrong readings (the rev 2.2 reading or the planted fact): every one red.
- Every unspliced control: 0 diffs.

No witness is wrong under rev 2.3's text, so no STOP fired. The full table is in the design under "Answer witnesses",
REV 2.3. The log is `run11.log` (plus `run11_f17.log`) under `$PCREC_TMPDIR/scratch/fliprev2/`. The run took 34
artifact pairs, about 140 gcc compiles, and finished well before 19:50.

The fix for F7 (B) turned up one item the review did not have. Under the restored `zero` arm, the rule's `A_REP`
decision differs from today's row-1 test, because a cut zero-width node is described as `none`. If the build follows
the text naively, `xy(?:\b)*zw` under `restore=zero` would move (today `req_whole_run 78797a77`). Rev 2.3 treats this as
a second restored-arm override, next to the ruled `empty` one, and names the witness in 2d's restore gate. See Open
points 1.

The next step under the r248 ruling: a SIZED soundness re-check (one opus critic) on rev 2.3's P(e) and placement text
before unit 4 is ready. Unit 2d may build before that re-check.

## Findings addressed

Each line gives the finding id, the section of flipcand_design.md (rev 2.3), and what changed. Every cited section
title is a heading or a CAPS paragraph label in the design.

- F1 (EMPTY clause): H1 "HOW LC FINDS P(e) WITHOUT THE WALK". The new label THE EMPTY CLAUSE now reads: position 0
  outside `[cons_lo, cons_hi)`, meaning `cons_lo > 0` OR `cons_lo == cons_hi`. Witness `z[ac]?(?=cde)`: LC is EMPTY,
  0 diffs; rev 2.2's (-1 {z}) gives 797 diffs ("zacde"). Added as answer-risk test T-LC23 and as sabotage row
  `lc-cons-empty-at-0` ([(b)1]).
- F2 (placement): H1 "THE ALIGNMENTS" has a new paragraph, THE PLACEMENT RULE, with three conditions:
  - The lookbehind's own branch path, where an alternation with a lookbehind-bearing branch is an alignment choice.
  - Never under an enclosing repeat with `rmin == 0`.
  - Never under an enclosing negative lookaround.

  The manager's ruling (i) is honoured: the placement facts sit IN THE FACT. The output has a PLACEMENT per item: an
  `unplaced:under-negative` or `unplaced:under-optional` item carries no description, and a placed item carries its
  branch path. LC reads this and re-derives nothing. "WHERE A MAP ENDS" got the matching sentence about lookaheads.
  THE BOUNDS now counts branch choices. Eight witnesses each give 0 diffs, and each rev 2.2 reading is red (13,490 to
  93,951 diffs; `(?:(?<=b)|(?<=x))cd` loses every match). Added: T-LC23 tests, (b)1 rows (`lc-optional-lookbehind-
  placed`, `lc-alt-lookbehind-intersected`, `lc-branch-path-ignored`, `lc-pos-in-negative`), the fact row
  `lbdesc-placement-dropped`, and fixture values (Units 4.1).
- F3 (offset interval): H1 "HOW LC FINDS P(e)", bullet 2. "Places p at an offset" now means p's offset INTERVAL
  meets the window, saturating at unbounded. Witness `(?<=ab)dq|x*dq`: EMPTY, 0 diffs; the other reading gives 93,724
  diffs. Added as row `lc-unbounded-interval-dropped`.
- F4 (byte grain): H1 "HOW LC FINDS P(e)", bullet 1. A position is a BYTE position of the consumed pieces'
  description. Witness `(?<=q)[aé]bc -e utf8`: (-1 {q, C3}), 0 diffs; the character-grain reading gives 1,084 diffs.
  Added as row `lc-char-grain`.
- F5 (superset demotes): new paragraph in EXACTNESS, "THE SUPERSET P(e) CAN DEMOTE", plus a C-b1 count bucket
  ("Census and size of the build").
- F6 (R-b sweep): every place rev 2.2 put the fact in 2d was moved:
  - STATUS: item (5) and the site count of three, split by unit.
  - Design summary items 2 and 6; G4.
  - H1 (1): the precedent is restated as "one unit earlier".
  - H1 (2): the fact is now UNIT 4 and has no reader-less period.
  - H6 table.
  - Census table rows 2d and 4, and the STOP sentence.
  - "Small refactors": the intro, and the whole of 2d (rewritten as the rule only, its gate with NO facts filter).
  - Units items 2 and 4 (4 is now two commits, 4.1 the fact and 4.2 LC).
  - What is deleted / Prevented.
  - Sabotage rows: the `lbdesc-*` rows are now tagged [4.1].
  - Standing question 3.
- F7 (ruled (B)): H1 (1), new paragraph "HOW THE RUN WALK READS IT", and Small refactors 2d. The walk asks the rule's
  `A_REP` decision once per repeat; that answer is both T2 row 1's predicate and the description every row writes.
  The restored arms keep their own writes, with two overrides: `empty` (ruled, witness `[ab](?<=(?:a{0})*b)x`) and
  `zero` (new, witness `xy(?:\b)*zw`). Both witnesses are named in 2d's restore gate. S1905 and S1906 are anchored.
- F8: H1 (1), the `A_REP` arm is now "unit where the body is DESCRIBED and every group has width 0", with the two
  wall witnesses named.
- F9: Small refactors 2d CHECKS and the Sabotage rows. The walk-side witness is now `x(?:ab){1,2}(?:y|zz)`, verified
  today as `none`/`decline:not-fixed-width`, which becomes the `4:`/`5:` pieces under the plant. The fact-side witness
  is `(?<=ab{1,2})c`, red at 4,980 diffs ("abbc"), and is booked at unit 4.
- F10: the 2d ANCHORS list adds S1925 and S1926 (rb_zero_into), plus S1905 and S1906 under (B). S1921, S1922, S1928
  and S1929 are added only if the row tables change, and the design does not change them.
- F11: Sabotage rows [4.1]. The `lbdesc-first-group-only` witness is now `(?<=ab|xyz)c` on "xyzc" (red 1,475); the
  old `(?<=ab|xyz)c?d` is kept as its (b)2 witness. The `lbdesc-ctx-next-as-prev` witness is now
  `(?=[ab])bd|q(?=[ab])bd` (red 31,525).
- F12: H1 (2) INPUTS: `fn == CTXFN_PREV` exactly. Added to "WHERE A MAP ENDS"; fixtures `(?m)^c` and `\bc`; row
  `lbdesc-mline-as-prev`, witness `(?m)^cd` (red 4,035).
- F13: H1 (2), new label THE LISTING VALUE. It spells items as `L<k>@<path>=<description>`, `;`-joined in pre-order,
  using the GROUP spelling of §4.1.2¶8c (one group is spelled out), an exactness mark `!`, `none:<reason>` per item,
  and `none` with `decline:no-lookbehind`. Every fixture in Units 4.1 is written out in full.
- F14: Census row 4 is now L, built as two commits, and its gate takes over what 2d's gate carried (Units item 4,
  UNIT 4's GATE).
- F15: H1 (2) OUTPUT. The "both lowerings state one value" sentence is limited to sets within the one-byte repertoire,
  with the `(?<=é)c` case and its build-time confirmation command.
- F16 (ruled: reader list kept): H1 (2) INPUTS and Units 4.1. Unit 4 books the limits.def description hunk for
  `PCREC_MAX_REQ_PIECES` and `PCREC_MAX_REQ_RUN_SCAN` and says the `--list-limits` bytes move. Standing question 3
  says so too.
- F17 (ruled: per width group): THE BOUNDS counts per width group as the fact states them. The worked example is
  recounted from 12 to 8, and its LC is unchanged. "16 admits ... the largest, 8" is updated, as is the worked
  example's wording. `b(?<=ab|cd)z` is spliced: per group (-1 {a,c}) HULL and per alternative (-1 {a}) EXACT, both 0
  diffs. This is relative to the RUN entry's `b`; the review's offsets were taken from `z`.
- F18: Units 4.2. LC's PF_FACT owner is now a NAMED src/facts FILE; H1 (2)'s row names a file too.
- F19: H1 has three new or rewritten parts. "WHY THIS IS NOT A SECOND PRODUCER" now says one rule, one stated fact.
  "THE WALKERS, COUNTED" names three walkers and says why that is acceptable. "WHAT LC IS" replaces "WHY LC IS NOT A
  SECOND PRODUCER": it is a producer of the consumed sets, it re-spells nothing, and it reads none of the walk's
  PRIVATE state (its depends are walk outputs). Units 4.2 has the same wording. A PROPOSED PLAN row was added under
  "Register and roadmap rows": the per-node DESCRIPTION fact.
- F20: H1, new paragraph "THE LOOKAHEAD SIDE IS A NAMED GAP"; the 2d [CTX-SIDES-PRODUCER] line; a PROPOSED PLAN
  unlock (the fact per positive lookaround, both sides) under "Register and roadmap rows".
- F21: H7 "PCREC'S OWN READERS" is re-cited at 2f218a41d: `req_pres_byte` 1614/1617, 11 calls by role,
  `pcrec_memfn_pres_kind` memfn_sites.c 690, `pres_record` 831, `req_pres_run` 1626, `stmt_record` 877, and the comment
  at 850. The false claim that "this tree's src is identical" is gone.
- F22: H1 (2) ITS READERS. LC's `_stated` read is now called a NON-PASS read (facts.h 732-744).
- F23: STATUS, G4, H1 "WHY THIS IS NOT A SECOND PRODUCER", and Prevented now say "one RULE (desc.c), one stated fact
  (the owner file)". The narrowing of D168 add. 4's producer sentence is stated in H1 and in the arch addendum.
- R-a: H1 (1) and (2). The rule is desc.c's and the derivation an owner FILE's; desc.c is still the carve-out.
- R-b: see F6.

## Arch note addendum

docs/design/dfa_engine/flipcand_arch.md gets a new last section, "Addendum 2026-12-18: RM-7 under D168 add. 5", and
one pointer line in its STATUS header. The addendum contains:

- RM-7's site map as a table:
  - S15 is AS-IS (the item and its five anchors stay put; no superset form, no stored item).
  - NEW S30: desc.c's per-kind rule and byte alphabet (unit 2d).
  - NEW S31: req.c's description writes and T2 row 1's predicate, read at the default arms, with the restored arms'
    two overrides (unit 2d).
  - NEW S32: the new src/facts owner file and its facts.def row, the lookbehind-descriptions fact with its placement
    (unit 4).
  - LC's row.
- The body's RM-7 bullet is withdrawn where it differs: no item move, no stored item; 2d deletes only the alphabet and
  the inline choices.
- [CTX-SIDES-PRODUCER] is re-read: it moves the item only if it needs the walk's item. Its lookbehind side reads S32,
  and its lookahead side is a named gap with an unlock.
- The appendix's facts.def row is re-read.
- D168 add. 4's producer sentence is narrowed (F23), with a suggestion that the manager may add the line to D168 add. 5.
- The seam row "facts -> gen, the left-context item" is narrowed: gen reads LC, never the item.
- The three-walker count, with the general form to come.

The design cites S30-S32 in STATUS item (5).

## Open points

1. F7 (B) needed a SECOND override, beyond what the ruling covered. Under restored `zero`, a cut zero-width node is
   described as `none`, so the rule's "described and every group width 0" is false while `runs.maxw == 0` still holds.
   If row 1 asked the rule there, `xy(?:\b)*zw` would stop joining under `restore=zero`. This is hand-derived from
   req.c 1177-1180 and 1275-1279 plus the harness listing today (`req_whole_run 78797a77`). Rev 2.3 keeps row 1's old
   predicate under any restored arm and names the witness in 2d's restore gate. This extends the ruled (B) in the same
   spirit (old forms stay inside the test lever). The manager should confirm it.
2. The placement fact's spelling (F2 + F13) is this lane's choice: `L<k>@A<i>.<b>/...=...`, `unplaced:<reason>`, and
   `!` for exact. Under the dd13b memory, spelling is the manager's call. The ruling's "lists ... only where" is read as
   follows: an unplaced lookbehind keeps a keyed entry with its reason but NO description. That keeps it visible to
   fixtures and sabotage.
3. The fixtures `(?:(?<=ab)){0}cd` and the `!` mark on a one-byte `A_CTX` group carry build-time qualifiers. Whether
   the lowered tree keeps a `{0}` group, and the exact bit `pcrec_pd_pos` sets, are read at the build and stated in
   Units 4.1.
4. Two PLAN rows are PROPOSED for the manager to file (F19: per-node description fact; F20: the fact per lookaround,
   both sides). This lane wrote no plan.md row.
5. The review's F17 example was taken relative to `z`. Relative to the real landing entry (RUN `627a`, position 0 =
   `b`) the readings are (-1 {a}) EXACT per alternative and (-1 {a,c}) HULL per group. The ruling ("EXACT -> HULL
   accepted") still holds.
6. The manager might add D168 add. 5's narrowing line (F23). The arch addendum states it; decisions.md is untouched.
7. Summary drift: docs/summary/checkers_lookaround.md was updated (rev 2.3, addenda) because this lane moved the arch
   note it cites. docs/summary/search_kit.md also drifts, but it drifts on main as well and was not caused by this lane.

## STATE AT HANDOFF

STATE: done. Branch lane/fliprev2, commits e8d5105b6 (design rev 2.3 + arch addendum), c149de6fd (summary) and this
report. Last ruling applied: none (worktrees/fliprev2/docs/dev/lanes/fliprev2_rulings.md was empty at every
checkpoint). Validation:

- The REV 2.3 splice drill: 17 rule rows at 0 diffs; 15 wrong readings, all red.
- `make -s test-plan-lint`: PASS.
- `make -s test-spec-history`: PASS.
- `scripts/summary_lint.py`: rc=0.

Owed: none. No src/cli/lib/memfn edits.
