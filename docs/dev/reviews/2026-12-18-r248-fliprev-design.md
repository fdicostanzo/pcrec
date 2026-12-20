# Review r248: flipcand design rev 2.2 (DESIGN mode, RE-CHECK of a revised design), 2026-12-18

DRAFT by the r248 coordinator. Every disposition is PROPOSED; the manager rules them.

## Subject

- Design: docs/design/dfa_engine/flipcand_design.md rev 2.2 (PROPOSED), commit e1984d35f (branch lane/fliprev; head
  15cd37dea adds only the lane report). Last reviewed revision: rev 2.1 (c987f63c4; r244's fix, manager-checked).
  Critics got the rev 2.1 -> 2.2 diff as a file (597 lines).
- Accepted arch note: flipcand_arch.md at main 2f218a41d (rev 3 + the manager's alignment addendum).
- Build tree: main 2f218a41d. The subject cites main 458649680; `git diff --stat 458649680 2f218a41d` touches only
  decisions.md and its owners index (src/lib/cli/memfn/tests/scripts identical). Rulings frozen at 2f218a41d (D168
  add. 5 at decisions.md:9930; D212 add. 1/2; D191 add. 1/2).
- FREEZE NOTE (rulings): the manager's R-a, R-b, R-c (2026-12-18, after rev 2.2) have no record yet; they were given
  by message and quoted verbatim in COMMON. Every lens reviewed the subject as if they hold.
- FREEZE NOTE (evidence): the subject's "Sites and anchors" lives in the denied lane report (fliprev_report.md); the
  coordinator ran `scripts/anchor_map.py` over every function 2d touches instead (kit/anchor_map_2d.tsv). The
  subject's C-T7 greps were re-run at 2f218a41d: every count reproduces.
- FREEZE DRIFT at hand-back: none (main still 2f218a41d, lane/fliprev still 15cd37dea; no change under src, cli, lib,
  memfn/src, tests, decisions.md, plan.md or docs/design/dfa_engine).

## Overall verdict (PROPOSED)

NOT READY FOR UNIT 4. READY WITH LISTED TEXT FIXES FOR UNIT 2d.

- Unit 4 (LC, plus the fact under R-b) has three ANSWER-LEVEL defects in rev 2.2's new LC text. Each one was
  confirmed by splicing the rule as written into the real rx.c against libpcre2, and re-verified by the coordinator:
  * F1: the EMPTY clause misses an empty consumed extent at 0.
  * F2: the text has no PLACEMENT rule. A lookbehind that a match may skip (it sits under a repeat that admits zero
    iterations, in another alternation branch, or inside a negative lookaround) is placed anyway, so LC loses true
    matches.
  * F3, F4: two readings of the new P(e) sentence are undefined, and the natural reading of each is wrong.
  The P(e) superset idea itself is SOUND where the text is complete (sound's PROBED-AND-HELD, 51 spliced rows, 0
  diffs). F2 is not a sentence fix: it is a new rule. The rule LC needs is knowledge that rev 2.1 took from the walk's
  item and rev 2.2 cut off. By r244's own condition ("unless the fix changes the rule's text beyond ... sentences"),
  the fold needs a SIZED soundness re-check: one opus critic on the P(e) and placement text, with these witnesses.
- Unit 2d (byte-identical rule refactor, under R-b) needs one design choice: F7, how the rule's `A_REP` decision meets
  the walk's restored `empty` arm. A build that does what the text says moves bytes on its own restore-arm gate. The
  rest of 2d is text fixes: anchors, the sabotage witness, one wording, and the R-b sweep. 2d can be built once these
  are folded, ahead of unit 4's re-check, since unit 3 (the kit's) sits between them anyway.

## Lenses as run

| lens | model | one question | why chosen | wall time |
|---|---|---|---|---|
| sound | opus | Is rev 2.2's fact-derived P(e) a superset of the walk's in every case, and does any answer move when LC is derived by the text and spliced into real artifacts vs libpcre2? | launcher: SOUNDNESS lens; claim of answer identity by proof | ~10 min |
| fixind | opus | Does each rev 2.2 change add a read, row, check or claim that fails at the build tree, or breaks under R-a/R-b/R-c? (+ standing questions; owner-quote check) | launcher: FIX-INDUCED on every touched section | ~5 min |
| ready2d | opus | Unit 2d under R-b: can the per-kind rule as written be byte-identical against the walk's 15 description writes, and are its anchors, sabotage row, gate and separability ready? | launcher: READINESS on 2d; skill: one readiness critic per unit | ~8 min |
| ready4 | opus | Unit 4 under R-b: is the fact's spec buildable/correct (PF_FACT row, `used`, deny identity, A_CTX input, bounds, spelling), and can each fixture and `lbdesc-*` witness fail? | launcher: READINESS on unit 4 (now carries the fact) | ~9 min |

All four were launched in one message at 16:07. All four files reached CRITIC COMPLETE and lanecheck DONE. All final
replies were undeliverable, as expected. Compiles used: sound 102 (+~70 listings), ready4 ~75, ready2d 0 gcc
(+~255 listings), fixind 0. Total under the 1,200 cap. No timing was run.

## Which lens caught what

- sound: F1-F5 (every answer-level finding).
- fixind: F6 (with ready2d and ready4, three independent lists), F19-F23.
- ready2d: F6, F7, F8, F9, F10.
- ready4: F6, F9, F11-F18.

## Findings (consolidated; PROPOSED dispositions)

### Answer level (LC's new text)

**F1 (SOUND-1) — the EMPTY clause misses an empty consumed extent at 0.** CONFIRMED, verified.
- The rule: H1 "HOW LC FINDS P(e)" makes LC EMPTY when `cons_lo > 0`. An AHEAD run with an empty tail has
  cons_lo == cons_hi == 0 (`rb_top_ahead`, facts.c:324-325), so the clause does not fire.
- Witness: `z[ac]?(?=cde)` on "zacde". libpcre2 gives 0-2. The literal LC (-1 {z}) gives no match: 647 diffs out of
  821k runs.
- PROPOSED FIX-NOW. Write "lo > 0 or lo == hi". Add the witness as an answer-risk test and as the sabotage witness
  `lc-cons-empty-at-0`.

**F2 (SOUND-2, SOUND-3) — no PLACEMENT rule: LC places lookbehinds that no match is guaranteed to assert.** CONFIRMED,
verified.
- Rev 2.2 says the fact lists every positive lookbehind "in tree order, nested ones included" and that LC places each
  "like any other". There is no path or polarity condition. Four shapes are red:
  * Under a repeat admitting zero iterations (`(?:(?<=ab))?cd`, `{0}`, `(?:(?<=ab)|)cd`): "cd" is lost.
  * Equal-width alternation branches, intersected (`(?:(?<=b)|(?<=x))cd`): an EMPTY meet makes e "never" and every
    match is lost.
  * A cross-branch placement that drops a live alignment (`(?:x(?<=ax)|y)cd`): "ycd" is lost.
  * A positive lookbehind under a NEGATIVE lookaround (`(?!(?<=ab))cd`, `(?<!b(?<=ab))cd`): LC states the exact
    inverse, and every true match is lost.
- Root cause: rev 2.1 read the walk's item, which already encodes these cases (`rr_alt_affix` drops guards, a
  zero-admitting repeat is a gap, a negative body yields no guard). Rev 2.2 removed that source and put nothing in its
  place.
- PROPOSED FIX-NOW (design). State ONE placement rule: an alignment places a lookbehind only where every match
  through that alignment asserts it. That means on the alignment's own branch path (a lookbehind-bearing alternation
  is a per-branch alignment choice, even at equal width), never under a zero-admitting repeat, and never under an
  enclosing negative lookaround. Count it in THE BOUNDS. Add the six witnesses as answer-risk tests. Then run the
  sized soundness re-check.
- Design note for the manager's ruling: the placement facts (polarity, optionality, branch) are exactly the
  walk-private knowledge D168 add. 5 left with the walk. LC re-deriving them on its own IR walk is the HAND
  RE-SPELLING shape that src/facts/NOTES.md names. Two leanings:
  * (i) The fact states, per listed lookbehind, its placement context (under a negation, under a zero-admitting
    repeat, its branch path). LC then reads it; it does not re-derive it.
  * (ii) desc.c's per-kind rule gains the placement arm beside `unit`/`zero`, so both walkers read one spelling.
  The coordinator leans to (i): it keeps the fact the one place LC learns about lookbehinds. This is linked to F19.

**F3 (SOUND-4) — "places p at an offset inside the window" is undefined behind an unbounded piece.** CONFIRMED
(the wrong reading is red), verified.
- Witness: `(?<=ab)dq|x*dq` on "dq". The reading "not placed" loses the match. The reading "p's offset INTERVAL meets
  the window" holds (0 diffs).
- PROPOSED FIX-NOW (one sentence).

**F4 (SOUND-5) — "consuming pattern position" does not state its grain.** CONFIRMED (the wrong reading is red),
verified.
- Under `-e utf8`, `(?<=q)[aé]bc` with the character-grain reading gives LC (-1 {q}) and loses "qébc". Byte grain
  (the description's positions) holds.
- PROPOSED FIX-NOW: say "a BYTE position of the consumed pieces' description".

**F5 (SOUND-6) — the superset P(e) can demote EXACT to HULL, and shorten LC; nothing says or counts it.** CONFIRMED
(both splices hold; a strength move, not an answer move).
- Witness: `(?<=ab)[dx]d` (member `d`). Under the walk's P(e), LC is EXACT to -3. Under the superset it is
  (-1 {b,d,x}, -2 {a,b}), HULL, and -3 is lost.
- HULL to EXACT is impossible, by argument.
- PROPOSED DOC (one sentence in EXACTNESS) plus a unit-4 count line: entries whose LC differs between the walk's P(e)
  and the superset, counted while the walk is still present, with a bench cell only on a mover. SUSPECTED speed;
  measure, do not presume.

### Unit 2d (byte-identical refactor under R-b)

**F6 (FIXIND-1, READY2D-5, READY4-1) — the fact is still placed in 2d in ~14 places, which breaks R-b.** CONFIRMED
(three independent lists agree).
- The places: STATUS (5) (it also miscounts "adds two" sites while listing three), Approach 2 and 6, H1 ITS READERS,
  the H6 table, the census row 2d (size and gate), the Small refactors intro and the whole of 2d (ii) with its gate
  filter, restore-arm exception, CHECKS and fixture check, Feature units 2 and 4, Deletes ("before its second walker
  exists": under R-b the second walker arrives at unit 4, so H1 (1)'s "precedent is this case exactly" must be
  restated), the Sabotage rows [2d] tag, and Standing questions 3.
- PROPOSED FIX-NOW: one sweep that moves (ii) into unit 4 wholesale and leaves 2d as (i) only. READY2D-5 is the
  ready-made move list.

**F7 (READY2D-1) — the rule's `A_REP` decision and the walk's T2 rows disagree under `--harness=restore=empty`.**
CONFIRMED today's value; the mover is hand-derived.
- The walk decides a width-0 repeat by `b->runs.maxw == 0` (row 1, which the `empty` arm skips). It then falls to
  the EXACT/SPLIT writes, which the subject says "read the rule". For a width-0 body the rule says `unit`; today's
  SPLIT write says `none`.
- Witness: `[ab](?<=(?:a{0})*b)x` under restore=empty. Today it gives req_set 120 and req_whole_run none. Under the
  rule it would give 98,120 and 6278. That is a mover on the subject's own restore gate, and the corpus is
  SUSPECTED blind to it.
- PROPOSED FIX-NOW (design choice). Either:
  * (A) the walk's rows decide and its writes call only the rule's ARMS. The decision is then spelled twice, and
    `pdrule-split-as-copies` reaches nothing at 2d.
  * (B) the walk asks the rule's decision once, and the restored `empty` arm overrides it as a fourth "keeps its
    own" write. Name the witness in the restore gate, and anchor S1905/S1906.
  Coordinator leans (B): one spelling, which is the point of the unit.

**F8 (READY2D-4) — "`A_REP` is `unit` where the body has only width-0 groups" is vacuously true of `none`.**
CONFIRMED.
- Witnesses: `xy(?:b*){2}(?:zw|u)` and `(b)xy(?:\1){2}(?:zw|u)` would become unsound `unit`.
- PROPOSED FIX-NOW: "where the body is DESCRIBED and every group has width 0".

**F9 (READY2D-2, READY4-11) — `pdrule-split-as-copies`: one reader at 2d, and the cited witness moves only the `why`
column.** CONFIRMED.
- `x(?:ab){1,2}y` under the plant is `none`/`decline:one-group`, so a value-column fixture passes the plant.
- PROPOSED FIX-NOW: use the two-group witness `x(?:ab){1,2}(?:y|zz)` at 2d (only under F7 (B)). Fix the fact-side
  witness now as `(?<=ab{1,2})c`, whose planted LC loses "abbc", and book it at unit 4.

**F10 (READY2D-3) — the ANCHORS list misses S1925 and S1926.** CONFIRMED.
- Both sit in `rb_zero_into`, the function holding "`rb_zero_unit_into`'s callers". S1926's SAB_BEFORE is exactly
  the argument line the rule rewrites.
- PROPOSED FIX-NOW: add both. Under F7 (B) also add S1905/S1906 (and S1921/S1922/S1928/S1929 if the row tables
  change).

### Unit 4 (LC + the fact under R-b)

**F11 (READY4-2, READY4-3) — two `lbdesc-*` answer witnesses cannot red at unit 4.** CONFIRMED, verified.
- `(?<=ab|xyz)c?d` is a GAP entry ((b)2), so it gets no LC at unit 4. Replace it with `(?<=ab|xyz)c` on "xyzc".
- `(?=[ab])bd` has no PRE site. Replace it with `(?=[ab])bd|q(?=[ab])bd` on "bd".
- PROPOSED FIX-NOW.

**F12 (READY4-4) — the fact's A_CTX selection is not pinned to the PREV row; `(?m)^` and `\b` also read the previous
character.** CONFIRMED, verified.
- A listed `(?m)^` gives LC (-1 {\n}) and loses "cd" at 0 of "cd\ncd".
- PROPOSED FIX-NOW: write "fn is the PREV row exactly". Add the fixtures `(?m)^c` and `\bc` (no item), and optionally
  the sabotage row `lbdesc-mline-as-prev`.

**F13 (READY4-5) — the fact's listing value has no spelling.** CONFIRMED. Under D80 the spec hunk must be writable
from the text, and today it is not:
- ¶8c's one-group rule writes `none`;
- there is no item separator and no key;
- there is no exact mark;
- there is no per-item NONE reason;
- "tree order" is undefined (the fixtures imply pre-order);
- one fixture is given only as "`3:` and `4:`".
The values themselves are right. PROPOSED FIX-NOW.

**F14 (READY4-6) — unit 4 under R-b is size L, and its gate must take over the checks that 2d's gate carried.**
- PROPOSED FIX-NOW: resize to L, as two commits (the fact with its fixture check first, then LC).
- The gate takes over: the facts stream identical once both new rows are filtered; `--emit-facts` under every restore
  arm; the fact's identity under `-fno-req-byte`, `-fno-req-run` and `-fno-req-run-fold`; and the [DD-10]
  nested-lookbehind depth row.

**F15 (READY4-7) — "both lowerings state one value" fails under `-e utf8` for a lookbehind outside the one-byte
repertoire.** SUSPECTED (the fact is not built). `(?<=é)` gives `none` with the ctx node and `2:[195][169]` without it.
PROPOSED DOC: qualify the sentence; confirm at the build.

**F16 (READY4-8) — reusing PCREC_MAX_REQ_PIECES and PCREC_MAX_REQ_RUN_SCAN adds a reader to limits.def text that
`--list-limits` prints.** CONFIRMED. PROPOSED FIX-NOW (book the hunk and say the bytes move), or the manager rules
that the reader list is not kept.

**F17 (READY4-9) — THE BOUNDS counts a lookbehind's ALTERNATIVES, but the fact LC reads is hull-merged by width
group.** CONFIRMED (quote, l.213-214).
- The worked 12 cannot be computed from the fact; per-group counting gives 8, sound but weaker
  (`b(?<=ab|cd)z` goes from EXACT to HULL).
- PROPOSED FIX-NOW (design choice): count per GROUP and recount the example (coordinator leans this way), or carry
  the alternatives in the fact.

**F18 (READY4-10) — LC's PF_FACT row names a directory as owner ("src/facts").** CONFIRMED.
`run_facts_checks.sh` requires a file. This predates rev 2.2 (it is rev 2.1 text). PROPOSED DOC: name the file.

### Design text (G4, producers, cites)

**F19 (FIXIND-2) — rev 2.2's "LC is not a second producer" argument fails its own definition.** CONFIRMED (text
against text).
- LC now derives consumed-position byte sets off the IR, so by the paragraph's own definition it is a producer.
- There are THREE description walkers by unit 4, not the "two" the text claims.
- "LC reads NOTHING of the run walk" is false: its depends `req_whole_run req_set req_set_maxoff` are walk outputs.
  What holds is "nothing of the walk's PRIVATE state".
- With F2, LC's own walk now also carries the placement rules.
- PROPOSED FIX-NOW (text: name three walkers and say why the third is acceptable, or reduce them) plus a PLAN/register
  row for the general form: a per-node DESCRIPTION fact that LC reads for both slices. Its trigger: unit 4's LC walk
  design, or [CTX-SIDES-PRODUCER].

**F20 (FIXIND-3) — [CTX-SIDES-PRODUCER] and D172 are redirected to a fact that has no lookahead side.** CONFIRMED.
- The plan row names ctx_before AND ctx_after; the fact lists only positive lookbehinds.
- PROPOSED DOC (name the lookahead gap and drop "one producer" for that reader) plus a PLAN unlock: the fact per
  positive LOOKAROUND, both sides, triggered by [CTX-SIDES-PRODUCER]'s start or D172's restatement. Not built now
  (D77).

**F21 (FIXIND-4) — H7 "PCREC'S OWN READERS" keeps cites from before 2b.** CONFIRMED.
- The cited emit_dfa.c and memfn_sites.c lines moved at d8f9ea6b9. The header's "this tree's src is identical" is
  false at the build tree.
- PROPOSED DOC: re-cite at 2f218a41d.

**F22 (FIXIND-5) — H1 ITS READERS calls LC's `_stated` read "a pass".** CONFIRMED. Unit 4 and facts.h:732-744 say
non-pass. PROPOSED DOC.

**F23 (FIXIND-6) — four sentences name desc.c / "the description layer" as the PRODUCER.** CONFIRMED.
- Under R-a, desc.c is the RULE and the owner file's fact is the producer.
- D168 add. 4's "the ITEM is the one producer of positive one-sided lookaround sets" is not repealed by add. 5, and
  arch S15 repeats it.
- PROPOSED DOC: write "one RULE (desc.c), one stated fact (the owner file)". The add. 4 narrowing goes in R-c's arch
  addendum, and the manager may add a line to D168 add. 5.

## PROBED-AND-HELD (summary; full lists in review/*.md)

- sound: 51 spliced rows with controls. Every control had 0 diffs and every sabotage was red. Cases:
  * branch offsets and member windows at their bounds;
  * guards narrowing ("meets" not "contained": `.(?=b)[ab]cd`, `.[ab]cd(?<=bcd)`);
  * positive-in-positive nesting (`(?<=(?<=a)b)cd`, lookbehind in a lookahead body);
  * width-0 repeats with rmin >= 1;
  * `\K`;
  * case-insensitive bodies;
  * UTF-8 runs;
  * one-char A_CTX outside the repertoire.
  Pools: exhaustive to length 7 (to 8 over 4 letters) plus 3,000 random up to length 40. MINIMUM WITNESS LENGTH: every
  subject of length 6 or less. A BACK run (whole_maxoff < 0) always has K < 0: no stated LC.
- fixind:
  * The D168 add. 5 owner quote matches word for word in 3 of 3 copies.
  * The withdrawn-shape grep over the whole document: every hit is marked except one STATUS nit.
  * F1, F2 and F4 folds HOLD against the tree: nine role reads, S459, scanedge :459/:505/:586.
  * All 20 named functions exist.
  * The lookbehind per-offset-set producer census over src/ HOLDS for lookbehind bodies.
- ready2d:
  * The 15 `desc = ` writes classed against the rule: 15/15, with one conditional disagreement (F7).
  * The rule covers all 17 kinds in kindrow.def.
  * 19 witnesses x 2 lowerings: the rule matches today on all 38 (with F8's wording).
  * About 200 restore-arm listings.
  * The 12 named anchors re-located.
  * The moved alphabet carries no anchor.
  * The unit is separable.
- ready4:
  * The PF_FACT row fits facts.def's definitions.
  * `used no` holds (pf_enter sets `used` only on a pass read; force_all asks with false).
  * run_facts_checks.sh in the head: no check reds from the new row as written (F18 aside).
  * The deny and restore identity hold by construction.
  * Bounds: LC reads at most 8 back, within 32.
  * All 9 fixture values hand-derived as right.
  * The `lbdesc-negative-listed` witness reds.

## By-id completeness

SOUND-1..6 map to F1, F2 (2 and 3), F3, F4, F5. FIXIND-1..6 map to F6, F19, F20, F21, F22, F23. READY2D-1..5 map to
F7, F9, F10, F8, F6. READY4-1..11 map to F6, F11 (2 and 3), F12, F13, F14, F15, F16, F17, F18, F9 (11). Nothing was
dropped.

## Recommendation (PROPOSED)

1. Fix lane on rev 2.3 for all FIX-NOW/DOC items, after the manager rules F2's home ((i) or (ii)), F7 ((A) or (B)),
   F17 (per group or per alternative) and F16. The R-c arch addendum (with F23's add. 4 narrowing) rides the same
   lane.
2. Then a SIZED soundness re-check, one opus critic, on rev 2.3's P(e) and placement text with F1-F4's witnesses.
   This round's kit (`kit/`, `sound/tools`) is reusable as-is (src unchanged). Unit 2d may be built before that
   re-check: none of F1-F5 touches it.
3. A D27 spec-first author for the fact's fixture check is worth considering (its expected values are "from the
   text"; F13 shows the text cannot yet fix the spelling).

## Lessons for the guide

- A revision that REMOVES a reader's source (here, LC losing the walk's item) loses every PROPERTY that source
  carried implicitly, not only its values: path, polarity and optionality (F2). A soundness brief on such a revision
  should list the properties the old source encoded and drill each. Proposed text for the soundness row: "When a
  revision replaces a reader's input with another producer, list every property the OLD input encoded implicitly
  (polarity, optionality, branch path, domain cut) and drill each on the new input."
- R-b-type rulings that move a piece between units produced the same ~14-line list from three lenses (F6). Next
  time, give the "what moves under the ruling" sweep to ONE lens.

## Manager's ruling (2026-12-18)

Every proposed disposition RULED AS PROPOSED. Choices: F2 home = (i), placement facts IN THE FACT (the fact lists a positive lookbehind only where every match through that alignment asserts it: its own branch path, never under a zero-admitting repeat, never under an enclosing negative lookaround); F7 = (B), one spelling of the rule's decision, the restored `empty` arm overriding as its own write, witness named in the restore gate, S1905/S1906 anchored; F17 = count per WIDTH GROUP (sound; `b(?<=ab|cd)z` EXACT -> HULL accepted, recount the worked example); F16 = the limits.def reader list IS kept (`--list-limits` prints it, a caller-visible text: book the hunk, say the bytes move). Fix lane fliprev2 (opus) writes rev 2.3 and the R-c arch-note addendum (with F23's narrowing), then a SIZED soundness re-check (one opus critic) on rev 2.3's P(e) and placement text with F1-F4's witnesses before unit 4 is ready. Unit 2d builds after rev 2.3 (its own text fixes F7-F9 come first). Process change (soundness lens: drill every property the replaced input carried implicitly) ACCEPTED into the pcrec-critic skill.
