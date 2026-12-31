# r442: the finisher table's unit C (lane/finc), code round

**Subject** 5ec3ff499 on lane/finc; **base** 788926f01, the lane's parent. Main at the freeze fa54c9936, at hand-back b30b6280d: no source file and no ruling changed between.
Unit C: `finisher_rows[]`, one table that says who finishes a match, with its strikes, its settle after the machines are built, and the attach that asks it. Built to docs/design/dfa_engine/finisher_design.md, go D253.

**Result (proposed):** nothing moves. No finding changes an answer, a text, a stamp, a message or an exit status. The branch may land after two test rows, one reach probe and some comments.

## Lenses

| lens | model | question | why |
|---|---|---|---|
| `equiv` (emitted vs replaced) | opus | can any input give another engine, text, stamp, message, status or cost, above all where selection is asked again? | the change claims to move nothing |
| `checks` (check adequacy, slot tracing) | opus | does the table hold the whole decision, guarded, and does anything left behind mean the old thing? | one table, 15 new or re-aimed sabotage rows, two new checks |

Two critics. No speed or contract lens: no emitted byte moves. `equiv` found EQ-1; `checks` found CK-1 to CK-7. The coordinator found F9 and part of F5.

## The launcher's three questions

1. **Another engine, text, stamp, output or cost?** No, by reading and by run; compile cost rises a little for a program with an `&` (F7).
   - Selection now decides the split earlier, so a refusal between selection and the machines would strike it and try once more. The one user refusal there is a lookbehind whose width is judged late, and such a pattern keeps the DFA out, so no split stands (18 patterns, one attempt on each side).
   - A strike lives where the old "denied" flag lived: for one run, not taken back by the late ladder.
2. **Does the table hold the whole decision?** Yes. No other place decides who finishes. Every row is reached. One order is unguarded: F1. A split for moving groups fits as one row: added alone (review/t3.patch) it builds, agrees with the VM on 14 patterns (83,540 calls each), and is struck under lowered limits. Groups written in the scan do not fit as one row: F6.
3. **Does a deletion leave an old meaning behind?** No code reads a deleted name. Some comments do mean the old thing: F5; one more appears at the landing: F9.

| sweep, base against subject, 9,633 patterns | movers |
|---|---|
| every stream, `--engine=vm`, `--emit-ir`, `--emit-facts`, `--list-*`, messages among them | 0 |
| `--engine=dfa`; `-e utf8 --ucp` | 0 |
| limits lowered, byte and utf8: auto, `--engine=dfa`, `-fprefilter` | 0 |
| the 359 `&` patterns, plain and `-e utf8 --ucp` | 0 |
| limits lowered, main + base against main + subject: auto, utf8 | 0 |

No sweep showed a pattern refused on one side only. They ran without the instrument's own self-check. The last one, in utf8, ends red for a reason outside the subject: a pinned pattern lacks a message tag under lowered limits, on both sides. `equiv` adds about 1,200 random patterns over 13 to 17 option sets, with trace and lowered limits together: every retry record equal, `decline-split` fired 268 times.

## Findings

### F1 (CK-1) Nothing holds the order of the first two rows. Test gap. FIX-NOW, one row
With `and-refused` and `boundary-refused` swapped, all seven suites run stay green, but `^\b(?:a+&aa)` with `--features all,bool-ops -e utf8 --ucp` is refused with the other text, at another place. The row in review/verify.patch (tests/reject/run_reject_tests.sh) was run by the coordinator: green on the subject, red on the plant.

### F2 (CK-2) The one-writer check sees one spelling. FIX-NOW, small
`|=`, a value on the next line, and a write to `by[]` pass it. `by[]` decides the walk and the strike, and internal.h says all four fields have one writer.
Proposed pattern: `(\.|->)(chosen|search|by\[[^]]*\])[[:space:]]*[-+*/%|&^]?=([^=]|$)`. By the coordinator's grep it finds those three faults, and on the clean tree only `finisher_set`'s three lines and the excused `p.chosen`; the expected text gains the `by[]` line. The critic's longer form (checks.md) also catches a pointer, `memcpy` and a whole-struct write; I propose the short one, since the design says whole copies are not writes.

### F3 (CK-3) S6012's reach probe cannot fail as it should. FIX-NOW, one word
It asks whether `RX_DFA_SCAN` is there; `(a)b` and `abc` have it too ("cover"). Ask for `"empty"`. Confirmed on three patterns.

### F4 (CK-4) Half of a condition is dead. FIX-NOW, one line, or say why it stays
`ir_needs_vm` (select_engine.c:649): `|| pcrec_capv_tracked(..)` can never decide. The row above takes a tracked group with no other reason; with one, `hosts` already lacks the DFA. Argued from the code; the plant without it moves nothing.

### F5 (CK-5) Sentences that mean the old thing. FIX-NOW, words only; all read by the coordinator
- compile.c:4298 and internal.h:5602: the overflow row joins a "fixpoint `forces_captures` already drive"; that row no longer votes.
- select_engine.c:28: "WHAT FORCES THE VM TODAY ... TWO rows", the captures row among them.
- select_engine.c, the `dfa_overflow` row: "`node_derived` ... is never actually read". The loop reads it on that retry, and `dfa_over_limit` comes from it. Wrong at BASE too; the diff edited the sentence.
- run_core_tests.sh:890: "the first two readers" are now others.
- run_kreset_diff.sh:30 and :525, run_trie_identity.sh:157: "the override" is `refuse_dfa` now.
- S5602's header: the plant is a refused compile ("leaves the groups unwritten"), not a split with no place written.
- compile.c:3045: "a slot only the VM can track excludes the DFA": say that no row gives it to the DFA.

### F6 (CK-6) Groups written in the scan need more than a row. SUSPECTED, by reading. DOC, in the design at the landing
Such a row needs a fourth `fills`, a second fill allowed for moving groups in `fill_serves`, and the success writer (`group_fill_rows[]`, emit_dfa.c), which goes by the verdict and the walk, not by `fills`. A row for match-here cannot ask about the prefilter and cannot be struck. Every miss is a refusal, not a wrong artifact. No code now (D77): G3 should say its "0 edits" is for a row with an existing `fills`.

### F7 (EQ-1) A program with an `&` asks its refusal rows twice. Compile cost, very low. NOTED
+0.9 % instructions at 800 words, +1.1 % at 1,600, +0.01 % on a small pattern; linear. Critic's figures, not re-run.

### F8 (CK-7) The walk's line in the split's writer is reached by no pattern. NOTED
emit_vm.c:14508; the design says so. The later row for moving groups must bring its test.

### F9 (coordinator) The landing: one conflict in source, one comment that goes stale in silence. FIX at the landing
Main's K285 put the rows' state into `RowState`. The merge conflicts in one hunk of src/core/compile.c: keep main's side and add `cx.finisher_struck = finisher_struck;` after `dfa_was_engine`. Main's comment above `RowState` names the driver's `split_denied`, which this branch deletes: say `finisher_struck`. The trial merge built this way compiles without a warning and sweeps clean, as above. Other conflicts: docs__dev__lanes.md (history), docs/summary/testing.md, cloud_mech_shards.tsv.

## Plants (57 in one compiler, review/mut.patch, plants_verdict.txt)

42 are seen by one of `reject`, `core`, `fixedcaps`, `dfastamps`, `fallbacktable`, `vmidentity`, `vmfree`; each run stopped at the first red, so a verdict names one suite. 15 survive those seven:
- 3: F1. 34 and 55 (`dfa_over_limit`) are seen by tests/captures/run_finish.sh.
- The other twelve cannot be shown by any input; reasons in checks.md, plant by plant. They also move nothing over about 6,000 compiles of `checks`' own. Two become real faults with the later row for moving groups (39, 40: one half of `pcrec_finisher_walks`).

## Probed and held

- `make strict` is clean. All ledger anchors hold and all 2,619 compiled plants compile.
- The re-aimed sabotage rows plant what their headers say, but for S5602's words (F5). S5601, S5602, S5605 and S5607's plants were run in `vmfree`: red.
- NOT RUN by this round: `make test` whole, the sabotage matrix, `.rxt` sources outside `equiv`'s own probes, C callers of the library.

## By id

EQ-1: F7. CK-1: F1. CK-2: F2. CK-3: F3. CK-4: F4. CK-5: F5. CK-6: F6. CK-7: F8.

## Patterns for the suite

`^\b(?:a+&aa)` (`--features all,bool-ops -e utf8 --ucp`): refused, `'&' beside a word boundary over the Unicode word set ...`, offset 1 (F1's row).

## Lessons for the guide

A check that greps for writers of a field is planted with another operator and with a sibling field, not only with another pointer name.

## Rulings (main, 2026-12-31)

- F1, F2 (the short pattern, as proposed), F3, F4 (drop the dead half), F5: **FIX-NOW**, lane finc2 on lane/finc.
- F6: **DOC**, the same lane: finisher_design.md's G3 says that its "0 edits" is for a row with an existing `fills`.
- F7, F8: **NOTED**. The walk's line gets its test with the row for moving groups.
- F9: **at the landing**, as written.
- Process: SC-56 and SC-40 extended; one lesson in docs/dev/guide/critics.md. The branch lands after fixed-place groups.
