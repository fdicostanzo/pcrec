# Lane flipdes21 report: flipcand_design.md rev 2.1 from review r244

## Summary

docs/design/dfa_engine/flipcand_design.md is now rev 2.1. It applies every FIX-NOW and DOC item of review r244 as the
manager ruled them (F1-F14). Status stays PROPOSED until the owner's go. Design only: no src/, cli/, lib/ or memfn/
edits. flipcand_arch.md is not edited.

The two answer silences now have their sentences, and a splice drill against libpcre2 on the real emitted rx.c proves
both, with one witness per piece kind the description builder knows that the rule's text did not name (r244 lesson 1).
Result: 39 of 39 cases as expected, 156 compiles, every control at 0 diffs.
- F1 (H1 "WHERE A MAP ENDS"): an unbounded piece or a wall (backreference, call, variable, consuming callout,
  saturated width) between a position and a context byte ENDS every alignment's map at the first offset the piece can
  occupy. An item across such a piece from the position is not placed. Zero-width kinds are read through, and
  transparent kinds contribute their body's width groups.
- F2 (H1 "A NEGATIVE LOOKBEHIND"): a negative lookbehind constrains nothing in its alignment, and that alignment still
  counts. Separately, an all-256 position counts as constrained, so it does not end LC.

No narrowing was needed, so the STOP rule did not fire. Both rules are 0 diffs on the drill. Each natural wrong reading
reds on its witness.

PREMISE TEST (before editing): `python3 -I $PCREC_TMPDIR/scratch/flipdes21/tools/run3.py x1-w0 x1 x2-w0` (the r244
critic's run3.py with the critic's pool, seed 9, repointed at this worktree's build). `(?<=ab)x*dq` with LC at x*'s
minimum width (-1 {b}, -2 {a}) gave 561 diffs on `--engine=dfa` and 561 on `--engine=vm`, minimal subject "abxdq"
(libpcre2 2-5, spliced no match). The union over widths gave 0. Log: `$PCREC_TMPDIR/scratch/flipdes21/premise.log`.

## Finding by finding (F1-F14)

- F1 (FIX-NOW, answer): H1 gains a new "WHERE A MAP ENDS" section. It sorts every desc.c piece kind into three classes:
  wall/unbounded ENDS the map, zero-width reads through, transparent contributes its body's groups. The section names
  the min-width and group-bytes readings and the minimal subjects that red. A tighter reading (an unbounded repeat's
  mandatory copies) is an unlock, and C-b1 counts its trigger. H2 places K unbounded: no static landing, and the
  true-world bullet holds with [st, c'). C-b1 names any consumer the drill did not reach. Witnesses A1-A9. Sabotage
  rows `lc-unbounded-min-width` and `lc-wall-read-through`, both (b)1.
- F2 (FIX-NOW, answer): H1 gains "A NEGATIVE LOOKBEHIND". It covers the mixed entries `(?<=ab)d|(?<!x)d` (LC empty)
  and `(?<=ab)d|(?<!x)yd` (LC -1 {b,y}). Negative lookbehinds are removed from "LC IS NOT STATED". The all-256
  sub-item is stated in "THE FACT" (constrained, so it does not end LC). Witnesses C1-C4. Sabotage row
  `lc-negative-skipped`, (b)1.
- F3 (FIX-NOW): "THE BOUNDS" now states the COUNT: alignments enumerated before any drop or union, with each lookbehind
  alternative counting. The worked example counts 12. The CAP is LC's own constant: value 16, labelled UNMEASURED
  (D149), with a cited limits_check.sh allowlist entry, the same as DIS-3's 4. It is not `PCREC_MAX_REQ_PIECES`. C-b1
  counts the distribution, and the trigger is a mover over the cap. The cap lands at (b)1.
- F4 (FIX-NOW): RM-7's PF_FACT row is given in full: epoch 2, PF_CORE, deny 0 with the reason, owner desc.c, read
  through a `_stated` accessor. No tuning.md line moves. (b)1's row gains epoch 2 and the `_stated` accessor
  requirement, for both LC's read and LC's read of the item.
- F5 (FIX-NOW): H7 gains "PCREC'S OWN READERS OF THE ENTRY'S SHAPE", listed by role:
  - the entry byte: nine `term[0]` sites;
  - the run-vs-member classifier: `pres_record`, `req_pres_run`;
  - the printer: `stmt_record`, whose MFWSTMT content moves;
  - kit-side S1106.

  Check 7's fixture header defines `runlen`, `members` and `ctx_w` for a widened entry. A new small refactor (2b, the
  entry-byte accessor) joins the nine sites first. I verified the cites by grep on this tree, whose src is identical
  to 8d086dcd2.
- F6 (FIX-NOW): every fixture and sabotage row carries its unit tag. (b)1's hull fixture is the gap-free
  `(?<=ab)d|xd`. `(?<=ab)c?d` reads ctx_w 0 at (b)1 and 2 at (b)2. "LC IS NOT STATED" gains bucket (iii): gap alignments
  at (b)1 only. `b?(?<=ab)c` is (b)1's, because its `b?` moves no context byte.
- F7 (FIX-NOW): `seedit-unanch-rows` is now REACH-ONLY with a counting witness. The reason given is emit_dfa.c
  5076-5093, the widening that is not load-bearing. "Answer-red" is dropped.
- F8 / F9 (FIX-NOW): one VERDICT RULE table now decides the census, every feature unit and an end-of-go check. It has:
  - a third cell kind (CENSUS cells, instructions:u only);
  - the comparison table V1 INVALID (an arm moving bytes off its axis), V2 OWNER (any LOSE or UNDECIDED), V3 PASS
    (land), V4 STOP (all NEUTRAL; for (b)1, a joint (b)1+(b)2 measurement first);
  - E's arm A = main at unit 6 (B), so B+E vs B IS E's verdict;
  - an end-of-go TODAY vs main comparison judged by the same table;
  - seven constructed outcomes (A-G) drilled through it, each reaching one verdict.

  C-b1's own STOP clauses are replaced by "MUST SHOW" lines that point to the table.
- F10 (FIX-NOW): "THE ITEM AND RM-7" now states this design's DECISION under arch H1 (superset form: NO; the item stays
  exact; LC's union is reader-local; D168 add. 4 quoted). It is no longer written as a reading of S15. It adds the
  one-paragraph argument "WHY LC IS NOT A SECOND PRODUCER". The STATUS block reports S15 / general form 2 / RM-7's
  shape bullet as the fourth arch-note departure.
- F11 (FIX-NOW): EXACT now means "every remaining alignment gives the same exact set", so `b?(?<=ab)c` stays EXACT
  consistently (fixture exact 2).
- F12 (DOC): fixed "arch RM-1's" in the STATUS block. Added the third arch departure (the membership accessor moved to
  E's wiring). Register row 40 now reads NOT CARRIED here / carried to KR-1 (3). Row 47 now reads FIRES on branch B,
  serialised against [FLAG-DEMOTE], default TWO `MF_SITE_ABI` events. Added the line "DIS-5's bound = the existing
  `more` hook: no field, no unit".
- F13 (DOC): the verdict rule now names the IQR (x[3] - x[1] of five sorted runs) and the A/A ratio
  (max/min of the two medians). After an A/A re-run, rules 2-4 read only the re-run's sets, and the first round is
  reported, never pooled.
- F14 (FIX-NOW): RM-7 re-anchors S3372, S3373, S3378 (`rb_look_item`), S3376 (`rb_ctx_item`) and S3377
  (`rb_zero_look_pos`) in the same commit as the move. The C26 rows (S1101, S1102, S3048, S3412) moved to 2b and (b)1.
  "Deletes req.c's private item statics" now names the three functions.
- Also from the review's recommendation: T-WIN's D27 brief adds the F1 and F2 shape classes and one row per piece kind.

## Answer witnesses

The design's "Answer witnesses" section has a new REV 2.1 table (A1-A9, B1-B14, C1-C4). Here is how it was run:
- Command: `. scripts/tmpdir.sh; python3 -I $PCREC_TMPDIR/scratch/flipdes21/tools/drill21.py`, log `drill21_final.log`
  in that dir: "cases 39 bad 0 compiles 156".
- Tools: r244's soundness critic's `splice.py`, `lc.py` and `cmpdrv.c`, copied from
  `$PCREC_TMPDIR/scratch/crit-flipcand-design2/` and repointed at this worktree's `build/pcrec` (src identical to
  8d086dcd2).
- Two additions: `cmpdrv.c` and the driver gained a passing callout stub (for B6), and `~` in a subject stands for a
  newline (for B2).

Rule rows are all 0 diffs. Sabotage readings are all red:

| Witness | Pattern | Diffs | Minimal subject |
|---|---|---|---|
| A1, A2 | `(?<=ab)x*dq` | 705 each | "abxdq" |
| A3 | `(?<=ab)x+dqq` | 3 | "abxxdqq" |
| A4 | `(?<=ab)[xy]*zd` | 384 | "abxzd" |
| A5 | `(?<=ab)x*+yd` | 834 | "abxyd" |
| A6 | `(ab)(?i:\1)dq` | 39 | "abaBdq" |
| A7 | `(a\|bc)\1yd` | 39 | "bcbcyd" |
| A8 | `(?<=ab)(x?)(?1)dq` | 79 | "abxxdq" |
| A9 | `dx*(?<=ad\|zdx)` | 44,416 | "zdx" |
| B14 | `(?<=ab)[aé€]d` (utf8) | 2,531 | "abéd" |
| C1 | `(?<=ab)d\|(?<!x)d` | 382,957 | "d" |
| C2 | `(?<=ab)d\|(?<!x)yd` | 79,788 | "yd" |

Not drilled, with reasons (in the design):
- the pcrec variable and the consuming callout have no libpcre2 oracle;
- `\G` and `\K` are VM-only at T.

Several first-choice shapes had no PRE landing site at T, and I replaced them with variants that have one. Every
artifact reported "spliced sites" >= 1.

Box: every compile ran before 19:00, so none fell after 20:00. No timing. 156 + 6 (premise) + probes, all compiles
under nice.

## Census and size of the build

New design section "Census and size of the build" (it replaces "The fail-fast census ..."). It contains:
- C-b1, C-E1 and C-E2, each with a "MUST SHOW" line judged by the one verdict table. C-b1 now also counts:
  - LC-empty entries by cause (F1/F2);
  - the omission buckets, gap included;
  - the alignment-count distribution;
  - the tighter-reading unlock.
- The units in order with rough sizes (estimates, not measured):

| # | Unit | Rough size |
|---|---|---|
| 1 | census | a lane-day |
| 2a | RM-5 | S |
| 2b | entry-byte accessor | S |
| 2c | arch RM-1 | S-M |
| 2d | arch RM-7 | M |
| 3 | kit seam + kit RM-1 | kit-sized; pcrec's half S |
| 4 | (b)1 | M |
| 5 | (b)2 | S-M |
| 6 | E wiring | S (pcrec) + kit |
| end | end-of-go comparison | timing window |

- Which units a census STOP drops: C-b1's STOP drops 2b, 2d, 4 and 5. C-E1's STOP drops 2c and 6. 2a and 3 land
  either way, as [CLASS-RUN-SKIP]'s prerequisites.

## Small refactors

The section is renamed "Small refactors (D191 add. 2)" and lists four answer-identical refactors for the pre-go
briefing:
- 2a RM-5;
- 2b THE ENTRY-BYTE ACCESSOR (new in rev 2.1, from F5; inside site S1; nine `term[0]` reads and two layout tests
  joined);
- 2c arch RM-1, with `seedit-unanch-rows` now REACH-ONLY;
- 2d arch RM-7, with its PF_FACT row, the five re-anchored rows and the shape decision.

None needs its own go. Each is byte-identical under the arch note's emit_sweep gate.

## STATE AT HANDOFF

STATE: done. Branch lane/flipdes21.
OWED: none Last ruling applied: none (flipdes21_rulings.md was empty at every check). No
runs owed. Scratch: `$PCREC_TMPDIR/scratch/flipdes21/` (tools, logs, artifacts under w/; the manager may clean it).

Scope slips, both corrected:
- The first `make` log went to the temp root's `scratch/` level; I moved it into scratch/flipdes21.
- Before I sourced scripts/tmpdir.sh, gcc's own temporary object files for the first drill went to /tmp. gcc deletes
  them; nothing persists. Every later run had TMPDIR set.

For the manager:
- The arch note's four departures listed in the STATUS block, to align at landing.
- The [CLASS-RUN-SKIP] `next:` line (already ruled PLAN).
- The STATUS block's arch alignment is the manager's, as ruled.
