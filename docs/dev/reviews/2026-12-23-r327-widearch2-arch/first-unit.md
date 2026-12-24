# r327 widearch2: first-unit critic

## Read

READ: COMMON, arch_mode, the note rev 2, rulings, r325 W3-W7 W13 W19-W21, r325_proto. 20:43 building the prototype at the new place.

## Status of prior findings

- W3 FIXED (S22, RM-2 "asked once, where the driver picks the record today"). Toy at the new place: `--engine=vm`, with and without `-fprefilter`, is byte-identical to today on `\p{L}+`.
- W4 FIXED (RM-1's table, S17). Toy: `--emit-ir '\p{L}+'` prints today's text, not the word-boundary one.
- W5 FIXED (S23, RM-1's fourth row). The change has one consequence the note does not state: FU2-2.
- W6 FIXED (RM-1: one field; `EngineFit.engines`; the hazard sentence). Prototype identical.
- W7 FIXED (RM-2, `forced` reads the node). Prototype identical. U4's half by reading only.
- W13 FIXED (RM-2's accessor with `&` and the encoding; summary item 3). Prototype identical.
- W19 PARTLY: `anchor_map.py` replaces the hand list for the feature (item 11) and F3 is named; RM-2's own Binds list still misses S4481 and names two of five stale rows, RM-1's names one of three: FU2-3.
- W20 FIXED (the gate paragraph names the `-e utf8` arm, the two streams, the floors; the streams exist in scripts/emit_sweep.py:47-53, 736).
- W21 FIXED (RM-2: the `continue`, both halves of row 54; the form's home is `EngineFit`). Prototype identical.

## Findings

**FU2-1 CONFIRMED (by reading; probe follows). `never_matches` is NOT known when the table is asked.** The note's condition table says "the `never_matches` fact (E2): known". src/facts/kset.c:701-706: the fact reads the BUILT machines and fails the compile, "internal error: the never_matches fact was asked before the machines were final"; `machines_final` is set at compile.c:4172, after every build, and the table is asked before the first NFA.

**VERDICT: READY WITH LISTED TEXT FIXES.** RM-1 and RM-2 as worded are answer-identical at the new place, and the place is right. No finding moves a row, a remodel or the place. (A lead line for FU2-1 stands above; the full entry is here.)

**FU2-1 CONFIRMED. `never_matches` is not known when the table is asked; asking it fails every compile the preferred row considers.** Severity design; effort XS in the note, open in the design. Note: "The condition" table, row `empty`: "the `never_matches` fact (E2): known"; also S22 "The facts the condition needs are sealed later still (E2...)".
- Code: src/facts/kset.c:701-706 refuses to answer before `Job.machines_final`, set at compile.c:4172, after every build. docs/spec/facts_listing.md 4.1.2 para 12: "asked only once the compile's machines are final". E2 is its epoch, not its availability.
- Run: first-unit/toyA (toy `yields` = end_pin or never_matches). `\p{L}+`, `\p{L}{2,30}@`, `\p{L}+$a`, at auto, `--engine=dfa`, `--tune=2`, `--emit-ir`, `--emit-facts`: "internal error: the never_matches fact was asked before the machines were final". `\p{L}+$` compiles only because end_pin answers first. toyB (end_pin alone): `\p{L}+$a` becomes `char-step`, the "empty" matcher lost (27,522 -> 48,189 bytes, .c and .h together).
- No other fact seen to say it: on `\p{L}+$a` today `--emit-facts` gives end_pin declined, req_whole_run "none".
- TEXT FIX, not rework: the row stays in the table, at the same place; only its "known" cell is wrong, and ruling R-2 already says what follows. Replace the cell by: "its proof (`never_matches`) reads the built machines and refuses to be asked before they are final: NOT known. As for `landmark-walk`, the design finds a predictor on the tree or yields on a wider test". In S22: "(E2; `end_pin` only)". In design item 2: "above all `landmark-walk` and `empty`, neither known in time".

**FU2-2 CONFIRMED. With RM-1's `decline_arrival`, a preferred machine over 8 sets or 32 atoms ends in an internal error, so the ladder row the note relies on never runs.** Severity answer (of the feature, not of RM-1); effort S. Note: "Who answers for each limit" row 3, RM-1 table row 4.
- Code: dfa.c:449-453. The route's text is looked up BEFORE the decline is recorded; `island-sets` and `island-atoms` have a text for the island route only (dfa.c:421-424). After RM-1 a preferred pattern is on the `vm` route, since the VM can host it. (Under today's reading it would be on the island route and be recorded.)
- Run: toyB on PROBE 6's nine-script pattern, auto and `--engine=dfa`: "internal error: limit 'island-sets' has no text for the vm route". Today both compile (442,250 bytes). `island-atoms` by reading only.
- An added text would not be enough: tests/core/decline_refusal_check.c's audit wants a case that PRINTS every text, and a decline that always retries prints none.
- RM-1 itself is unaffected (no such pattern exists today). TEXT FIX: in the limits table, row 3, add: "RM-1 puts a preferred machine on the `vm` route, where these two limits have no text, and `decline_arrival` fails by name before it records the decline; the feature records it first, or counts early (design item 5), and decline_refusal_check.c's audit moves with it".

**FU2-3 CONFIRMED. Binds lists.** Severity maintenance; effort XS. `anchor_map.py` over the whole tree, before and after the prototype: nine rows go stale, S3685 S3896 S4006 S4022 S4428 S4481 S4926 S5086 S5087; nothing else moves.
- S4481 (hybrid lowered from the PRODUCT NFA; its anchor is `const NfaLower *exact_lo = ...`, compile.c:3948) is in neither list, though RM-2 deletes `exact_lo`. It is the guard of the new table's pre-filter row.
- RM-2 calls only S4022 and S4428 stale; S3685, S3896 and S4006 also go when the exclusion rows lose their mask, and S3685/S3896 edit that very mask, so they need a new edit, not a re-anchor.
- RM-1 says only S5086 needs a new edit; S4926 and S5087 go stale on the same line and S4926's edit names the deleted `island`.
- TEXT FIX, RM-2: "Binds: S4022, S4428 and S4481 go stale; S3685, S3896 and S4006 need new edits if the exclusions lose their `mask`; live and unmoved: S3032, S3035, ...". RM-1: "S5086, S4926 and S5087 all go stale (one new edit each)".

**FU2-4 CONFIRMED (by reading). The form is not always set, and can disagree with the final engine.** Severity doc; effort XS. The driver asks only when a DFA scan is built, so under `--engine=vm`, or a VM artifact with no pre-filter, the field stays empty; and compile.c:4189-4195 turns a VM hybrid that matches nothing into a DFA artifact AFTER the table answered "the VM's pre-filter". Harmless for RM-1 and RM-2 (no reader of the form there). It matters for S15's stamp. TEXT FIX, one sentence in RM-2: "The form is unset where no DFA scan is built, and is not re-asked when the never-match step later changes `chosen`; a reader outside the build tests for both."

**What runs between today's place (the mask loop's end in selection) and the new one, and what each would see**

| in order | reads | sees after the move |
|---|---|---|
| `span_refuse`, `island_refuse` | island verdict, masks, captures verdict | unchanged; they do not read the form |
| `fit.engines`, the `--engine=` switch | the mask | writes `chosen`, which the table now takes as input |
| `prefilter_decision`, `esel_of` | `chosen`, E1 kinds, ladder state | not the form. A preferred pattern has the DFA chosen, so no pre-filter is asked |
| `product.dfa` latch | `chosen` | true for a preferred pattern; harmless, a lookaround product excludes the form |
| `run_possessify`, `run_revdet` | `chosen` | nothing on a DFA |
| fit self-checks (trace build), `pcrec_postresolve` | ladder state; the tree's offsets | nothing |
| the describe stop (`--count-groups`) | - | returns before the table: the form is never asked. The refusals stay in selection, so nothing moves |
| the `&` engine check | `chosen` | nothing |
| `pcrec_lower_enc` | rewrites the tree | THE ONE THAT MATTERS: wide classes are now `A_WCLASS` (`u.wcls`), a set with no encodable member is an empty `A_CLASS`. The size fact reads the lowered node; context sets, start anchors and the recorded node are not rewritten |
| the E2 seal | the tree | `end_pin` can be asked; `never_matches` cannot (FU2-1) |
| a failure in this window (`fit_sel1_eligible`) | `engines` | already set; the form is still unset and is not read |

## PROBED-AND-HELD

- Prototype (first-unit/edit.py, diff proto_new.diff): RM-1 and RM-2 as rev 2 words them, at the new place (after lower_enc and the E2 seal, before the first NFA), rows carry `NfaLower *`, `engines` for the three readers, `forced` on the recorded node, the exclusion accessor with `&` and encoding rows, both halves of row 54. Sweep against R/tree: 480 rows + 14 rows, IDENTICAL (exit code, artifact, stdout, stderr); base side holds 85 `char-step` artifacts and over 100 refusals of this route.

- The gate population: 494 rows; 480-row base side: 262 exits 0 (listings included), 218 refusals, 85 `char-step`. 46 of those rows are refused at option parsing (raise-only limits, `--emit-ir` with `-o`), so they test nothing; 14 added rows redo `--emit-ir` properly and reach the NFA cap and the state cap on the vm, island and `&` routes. All identical.
- The nine `--count-groups` rows (the describe stop) identical.
- Dropping the loop's `continue`: no text or stamp moved.
- tests/core/first_row_check.py is green on the prototype (17 tables, as at T).
- Toy B at the new place (24 rows). Same bytes as today: `--engine=vm` with and without `-fprefilter`, `\p{L}+$`, `\p{L}{2,30}$` (yields, overflows, retries as today), `^\p{L}+`, the compound `^a|\p{L}$`, `(\p{L}+)x`, `\p{L}+(?=ab)`, `&`, the forced `\b\p{L}+`, `-e byte`. Stepped: `\p{L}+`, `\w+` with `(*UCP)`, `\p{L}{2,30}@` (also `--engine=dfa`), `\p{Nd}+:` (landmark-walk lost, as the note says), and `--tune=2`, since the toy has no dial row.
- Without K-form an over-limit stepped attempt goes to the VM with a changed `RX_ENGINE_WHY` (`(?:a|\p{L})*a(?:a|\p{L}){15}`: 32000 states, today 20833). This supports the note's K-form ladder row, placed first among the declines.

**Not covered by the prototype.** RM-1 alone, built without RM-2 (only the two together at the new place; r325 had the readers alone but not `decline_arrival`). No artifact was run: identity stands for answers, and the toy's stepped artifacts were not run at all. The two keys, the ladder rows, the dial row and the rescue. The K7, auto-budget and size-cap arrivals on the island route. The exclusion rows for `&` and for the encoding are never the printed answer. Compiler calls: 1,048, of which 92 were refused at option parsing (cap 1000). No sabotage row re-aimed or run, no suite, no emit_sweep.py. U4's effect on `forced`.

## End
CRITIC COMPLETE
