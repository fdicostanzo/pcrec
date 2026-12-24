# r322 stampabi (code): three stamps and a guard, abi 118

**Subject:** lane/stampabi at 112541766, base 8ff9a5217 (K36, K209, K233). **Reviewed:** 2026-12-23, trees frozen at 19:14.

## Outcome
The three fixes do what their entries ask. One result contradicts the promise "no answer changes": a pattern that compiled by default is now refused (F1). The rest is spec wording, one check gap and one older defect. Nothing found makes a matcher return a different answer.

## Lenses
| lens | model | question | why |
|---|---|---|---|
| stamps (contract) | opus | do the table and capacity stamps say what the artifact holds, over a population the author did not use? | the subject is about stamps callers read |
| moved (emitted vs replaced, check adequacy) | opus | is the reordered region exit right and no slower, did every reader move, do the rows bind? | emitted C moved; five new rows |

The coordinator ran the corpus comparison, the plants and the detecting suites. Dispositions are PROPOSED.

## Findings
**F1 (stamps-2; verified; made by the change; a refusal, and size).** The floor of 1 changes what the size ladder picks. At K=1 the trail holds less than one byte's worth; that arm used to round to 0 and be ignored, so the rung declared 250 (the frame arm alone). It now declares 1, less than the default's 6 in the second pattern below, and is dropped.
- `(?:(?:a{1,3}+b?c?[d-f]?[g-j]{0,2}[k-m]{0,3}n?o?p?[qrs]?){4000}x?){1,500}z`: 64,288 bytes before, now "pattern too large ... try --unroll=4", which does compile.
- `(?:(?:a{1,3}+b?){4000}x?){1,500}z`: 51,701 to 169,281 bytes, same answers.
- limits.md section 8a, paragraph 5 asks for exactly this choice, so the old one broke the spec. No corpus pattern moves. libpcre2 refuses the first pattern itself.
- **Proposed: FIX-NOW, small:** say it in the abi changelog (its "no program byte moves but (1)'s" is wrong here) and in K209's entry, and add a cell to the size-term suite. **For the manager to rule:** whether a cap rescue should refuse a pattern rather than ship a rung with a lower ceiling. That question is older than this lane; PLAN if wanted.

**F2 (stamps-1; verified; older, but the new spec sentence promises it).** The ceiling divides the capacity by a cost per byte, and iterations that match empty cost frames and no bytes. `(?:(a)?){4000}x` stamps 768 and gives up on `x`; `(?:(a)?){2100}x` on `x` gives up where libpcre2 matches. Recursion that eats no byte does the same: `((?=a|b)(?1)?(a)|b)` stamps 307 and gives up on `aa`. **Proposed: FIX-NOW** for the sentence in match_api.md section 6, field 11 (except bodies that can match empty); **a new K entry** for the number.

**F3 (stamps-3; verified; made by the change; doc).** Field 11 gives `1` two meanings: "sure up to 1 byte" and "can run out on any length". `((a?b)*)*` with `--backtrack-frames=1 --unroll=1` stamps 1 and gives up on the empty subject. **Proposed: FIX-NOW:** say that 1 promises nothing; limits.md section 8a repeats the wording.

**F4 (MOVED-1; verified by a built plant; made by the change; check).** The [K36] check sees the restores and not the return's own read, which now depends on the same test. A compiler that emits the test only where there are restores passes every check, and `a(?R)?b` then returns untested. **Proposed: FIX-NOW:** also count `call_frame = run->call_top`, add `a(?R)?b` as a second witness, and add a row for the variant. The cure was tried: clean on the subject, red on both plants.

**F5 (stamps-5, MOVED-2, MOVED-3; doc and comments).** **Proposed: FIX-NOW, a sentence each.**
- match_api.md section 6.3.4 leaves out the priming walk's table: `\w+(?<=ab)` stamps "premultiplied" and also holds an indexed `rx_prime_fwd_next`. The guard's comment says there are two table writers.
- `--list-axes` still gives the old condition for `RX_DFA_TABLE "none"` (src/dump/axes_dump.c).
- Comments in src/core/compile.c (above `cap_or_inf`) and src/gen/emit_vm.c (about line 2771) still say 0 is "unset" or "not applicable".

**F6 (stamps-6; not verified; check).** table_stamp_check.py reads types, not the step expression or the cells; it never checks `_DFA_SCAN_EDGE`, and checks folds on five witnesses. The critic's fuller reader found no bad artifact. **Proposed: PLAN**, or fold in if cheap.

**F7 (stamps-4; NOTED).** Call patterns that moved 0 to 1 are far below their real reach: `(a(?1)b|(?:c)*)` stamps 1 and first gives up at about 1,000 bytes. Safe direction; the old 0 was false.

**F8 (moved; NOTED, older).** The headers of S146 and S168 name patterns that are now spliced and no longer reach the plant. Other cells still do. DOC when next touched.

## Probed and held
- **Corpus text**, 6,436 patterns under eight option sets: no return code moved; every moved line is the region-exit test, a named stamp, or a byte count in a reason text or size figure.
- **Table stamps:** 0 disagreements in 1,420 generated patterns with an independent reader, which flags 49 artifacts on the base. The new guard never refused, and no compound form was lost.
- **Capacities:** 217 artifacts, 14,274 answers at the stamped sizes, one below, 0 and 1: the default's answer or a frames give-up, nothing else. 351 sanitizer runs clean. No artifact stamped 0 gave up (120 run, up to 4,000 bytes).
- **Calls:** 764 generated patterns, 24,448 cells, subjects to 28 bytes: equal to the base everywhere and to libpcre2 wherever neither side gave up. The 119 corpus patterns whose region exit moved equal the base; one differs from libpcre2 as before (upstream issue U18).
- **Speed:** worst instruction ratio 1.000 over seven call-heavy patterns; text -26 to +17 bytes.
- **Readers of the abi number:** none left at 117 outside history. pcrec-bench pins 116 by its own procedure.
- **Rows:** S5256 to S5260 each go red in their suite on the lines their headers name. The shard table holds each once and lost none.

## By id
stamps-1 F2, stamps-2 F1, stamps-3 F3, stamps-4 F7, stamps-5 F5, stamps-6 F6; MOVED-1 F4, MOVED-2 F5, MOVED-3 F5; header notes in moved's held list F8.

## Freeze drift
main went from 2b5d50c6a to 776de204f with no change under src, lib or cli. Text conflicts to resolve at landing: docs/dev/known_issues.md, tests/ci/cloud_mech_shards.tsv. Main's newer stamp suite passes on the trial merge (45/0). K235, filed during setup, covers the new guard being silent inside a compound part; it was not reviewed here.

## Not covered
`-e utf8` call patterns against libpcre2; `--emit-ir` text; whole suites other than vm, codegen and dfastamps; the landing gate.

## Lessons for the guide
- A stamp that a selection also reads is a selection input: a fix to its value is probed on patterns where the ladder has a choice, not on the corpus alone (F1).
- When a check is moved ahead of several reads, its test counts every read it now covers, those through a local copy included (F4).

## Rulings (main, 2026-12-23)
The three fixes stand. No landing before a small fix round; no second review if main reads its diff.
- **F1: accepted as is, FIX-NOW for the texts and the cell.** The ladder does what limits.md section 8a asks: it does not ship a rung that reaches less far than the default. The refusal names an option that compiles, libpcre2 refuses the same pattern, and no corpus pattern moves. No plan row: nothing asks for the other choice.
- **F2: FIX-NOW** for the sentence; the number is K236.
- **F3, F4, F5: FIX-NOW as proposed.** F4 takes both witnesses and the row.
- **F6: fold in where cheap, at the landing merge:** main's own stamp suite (K225) already reads `_DFA_TABLE` over whole artifacts, and the two readers must become one. No plan row.
- **F7: NOTED. F8: DOC,** in the same lane, two header lines.
- **Added by main:** the cloud test and ubsan runs are red on one IR listing that moved, `(?:(a{2,5}(?1)?b)((?1)c)){0}(?2)`. The lane shows that the move is the region-exit reorder and nothing else, then re-pins that baseline.
- Process changes 1 to 3: accepted (SKILL 5.4, SC-2, CHECK-36).
