# r453 walker-unit-c: the `^` and `\G` walker as the one writer's second customer (code)

**Subject:** lane/walkerc 3ecc9a16a against BASE b7e963b89 (an ancestor, verified). Unit C of docs/design/dfa_engine/one_writer_design.md (rev 3), D255.
**In one line:** no wrong answer; but one everyday shape, a list of words behind `^.*`, keeps its DFA only to a third of today's word count, takes gcc up to nine times as long and runs up to 1.5 times the instructions, and neither the design nor the frozen timing list holds it.
**Dispositions are PROPOSED; main rules them.**

## Lenses as run

| lens | model | question | why |
|---|---|---|---|
| answers | opus | where does an answer differ, or a read leave the text? | emitted C; G1 |
| seam | opus | is the record seam right; who still reads what was deleted? | second customer, D254; house rules |
| checks | opus | what wrong walker would the tests let through? | 26 rows new or moved, two deleted |
| cost | opus | what does it cost in a size the user controls? | size caps, switches for tables |
| contract | sonnet | is every sentence true of the compiler? | spec, listings, register |

Standing questions (sibling, general form) went to seam. Each finding below names its lens. Verification by the coordinator: `verify.md`.

## Findings

### Speed and size

**F1. Word lists behind a free run lose range, gcc time and instructions** (COST-1, COST-2, COST-3; cost). Shape: `^.*(?:w1|..|wN)`, also `(?m)^.*`, `\G.*?`, `^[a-z]*(..)$`, and the prefilter of a VM artifact with a capture round the list. Each state has 15 to 25 ways; the address table that held them was data, the `switch` is counted as code.

| what | BASE | SUBJECT |
|---|---|---|
| largest N on the DFA, `^.*(..)` / `\G.*?(..)` / `^[a-z]*(..)$` | 1,080 / 1,372 / 774 | 361 / 433 / 330 |
| gcc -O2, N = 20 / 40 / 80 / 160, s | 0.06 / 0.11 / 0.20 / 0.38 | 0.14 / 0.43 / 0.99 / 3.43 |
| instructions on 2,600 bytes, 8 log words, two texts | 23,422 / 23,482 | 31,535 / 29,020 |
| the same, 80 words | 26,018 / 26,086 | 38,383 / 32,309 |

Design section 6's table and D255 point 3 ("six of 21 families") do not name this family, so its loss was not among what the owner accepted. The corpus cannot show it: the widest `switch` in its 578 walkers has 7 case lines. The frozen rule over corpus cells will therefore not see it either. About half of the instructions is the loop over one letter that seldom repeats, tried first in every state; a trial that makes such a stay (one or two bytes beside three ways or more) a plain way gives 28,946 and 26,583 for 8 words, equal answers, 11 corpus texts moved, gcc's time unchanged.
- **FIX-NOW (a):** before the night's run, add the family to the timing cells (8, 20, 80 words, two texts) and to section 6's table, as an addition to the frozen rule that is written before any cycle is read.
- **OWNER (b):** the lost range and gcc time go to him as an addendum to D255 point 3, with main's leaning.
- **PLAN (c):** the remedy: a stay row for few bytes beside many ways (trial: `plants/coord-fewstay`), and a form for a state of many ways that are mostly another state's. Main decides whether (c) lands with unit C; the cells of (a) say so.

**F2. At --tune=-2 loops with a kit matcher take up to 1.52 times BASE's instructions** (COST-4). That tune asks for size. NOTED; one cell in the night's list.

### Answers

**F3. Main's K290 fix covers every body that holds a walker; the branch's own test can go** (ANSWERS-1; answers). In SUBJECT and BASE `_match` of a moving-group artifact runs the pre-check of `<p>__span` from an untested start: `(?m:^)([^\n ]{2,})?(\W{2}|ab{2}\b)*(b)(?=a)`, --engine=dfa, `_match` from SIZE_MAX on "abb", heap overflow under ASan in both. K290 landed on main during the round (416e1d553): its test stands in `attempt_entry`, in front of the clamp and the pre-check, and the same call on main's compiler answers -1, clean. It is left out where `dfa_writes_entries` is false; there (VM prefilter, compound part) the caller tests the start, by the critic's table in `review/answers.md`, and the states' `at == end` rests on that. **AT THE MERGE:** drop the `CAND_ONE_FROM` test; add a `_match` case from SIZE_MAX - k on a moving-group pattern if r452 has none; say in `walk_state`'s or `emit_attempt`'s comment that the callers' tests are relied on.

### Tests

**F4. Six wrong writers pass this change's tests** (CHECKS-2, CHECKS-3; checks). Plants and the witness that shows each:

| plant | witness |
|---|---|
| EOL view asked before END view at the text's end | `^a(?:\z\|$\n)` on "a" |
| the last newline's accept read for a plain byte | `^a(?m:$)\Z` on "a\n" |
| matchers shared by the number of intervals | `^(?:[acegikm]+1\|[bdfhjln]+2)`, --tune=-2, on "ba2a", "bb2" |
| the last interval widened to 255 | `^[^\xff]+` on "b\xff" |
| byte 255 left out of the class table | `^(?:\xffa\|a\|bb)$` on "\xffa" (not re-run by me) |
| the start's case "at 0" dropped before one that asks the byte before | `(?<=b)\G`, reads subject[-1], seen by ASan alone |

**FIX-NOW:** the first five as blocks of walker_ends.gen.py; the sixth as a text check in state_code_check.c (no `subject[at - 1]` without the test for 0 in front). One sabotage row each for the newline's atom, the matcher's compare and the start's dropping; the others ride on the cases.

**F5. S6104 and S6105 go red on other patterns than they name** (CHECKS-1). S6105's pattern has no `switch` and does not move under the plant (0 differences in 22,807 calls); S6104's pattern has no subject that would show it. **FIX-NOW:** subjects "a\nb", "a\n\n"; a group pattern whose text has a `switch` with writes; SAB_REACH on S6097, S6098, S6103 to S6105.

**F6. Loops can be lost for a whole class unseen** (CHECKS-4). No class with '\n' stays: 29 corpus texts change, every test is green, the lever still moves 24 (floor 20). **FIX-NOW:** name the patterns that must move: `^[^,]*$`, `(?s)^a.*`, `(?m)^[^c]*`.

**F7. Nothing holds the walker's `every_byte = true`** (CHECKS-5). **FIX-NOW:** print it in the STATERECORDS line and ask for it.

**F8. match_here.py's form `next-byte` counts last newlines now** (CHECKS-7): 408 splits have that line, none has an end on a way, and the floor went from 160 to 700. **FIX-NOW:** rename it `last-newline`; an own form and floor for an end on a way, or the sentence that there is none.

**F9. span_store_check.py skips by prefix in compounds** (CHECKS-8). **FIX-NOW:** the two names, not the prefix.

**F10. The cloud tables lack the new rows** (COORD-1; coordinator). `tests/ci/cloud_population.sh` is red: S6090 to S6105 and the axes job of the lever are in no shard, S1112 and S1125 are in one and not on disk. **FIX-NOW at landing:** `make cloud-reweight KIND=mech` and `KIND=axes`.

**F11. Half of the `stay_writes` condition has no mover** (CHECKS-6, ANSWERS-2): without `has_last_nl && !last_nl.writes` no text of 4,578 changes. NOTED: a sentence that says why it stays, or an internal error there.

### Documents

**F12. tuning.md 2.66¶2 is wrong twice** (SEAM-2, CONTRACT-2). A loop does pass bytes before which an end is due (`^a*`), as long as the end does not depend on the byte; and no "last byte" is left out, but every '\n' where a last newline decides an end. `--list-axes` has the first error too. **FIX-NOW.**

**F13. "One place a state"** (CONTRACT-3, CONTRACT-4): a line of plain states has one label for all (`^(?s:.{5})x`), and unreachable states none. match_api.md 6.3.4, tuning.md 2.66¶1, APPROACH.md, the abi entry, the emitted comment. **FIX-NOW:** "at most one".

**F14. The abi entry 124** (CONTRACT-5): a class table stands where a `switch` reads it; RX_ENGINE_WHY moves by its byte count (1 corpus pattern, 2 under utf8); 53 compounds move, whose part is a walker. **FIX-NOW,** with the merge's 125.

**F15. Register row 61 says the opposite of the design** (CONTRACT-6): design section 3 calls the open loops the noted deviation "now with two customers"; the row lists the walker as "not one of them". **FIX-NOW.**

**F16. A listing lost a column against the spec's own rule** (CONTRACT-7): table_contract.md 2¶4 says columns are never removed and names `--emit-facts`; `copyable` went, as the accepted design says. **FIX-NOW:** one sentence of exception in facts_listing.md 4.4.

**F17. state_code.h promises what the walker does not do** (SEAM-1, SEAM-3, SEAM-4, SEAM-5): '\n''s own way stands last; every dead step goes to CODE_DONE, also where no end can have been passed; the writer needs `at`, `subject` and the registers declared, and `s<N>` free; which promises the record check holds. **FIX-NOW:** four sentences in the header. PLAN, trigger the first combined pass ([ENG-TDFA]): the writer gives the declarations from `reg[]`.

**F18. Stale words** (SEAM-6, CONTRACT-8): emit_dfa.c `find_body_shared` cites section 5 for 4; emit_dfa.c 17923 and 18392; src/gen/NOTES.md:52; run_vm_frameless.sh:48; startset_checks.py:28; run_gstart_identity.sh:7; S1113's text; src/ir/dfa.c:5091; the design's `pcrec_code_open`. **FIX-NOW,** one pass.

**F19. Under -fcomments a walker's artifact explains tables it has not** (SEAM-7, CONTRACT-1). BASE prints the same guide and legend; CONTRACT-1's "new" was withdrawn by its critic. PLAN, or with this abi step if cheap.

**F20. The start list drops cases only from the last** (seam, standing question): section 11's trigger, "unit C has landed", comes true with this landing. PLAN row.

**F21. For the bench** (SEAM-8): its copy of the axes listing has row P2. NOTED: one line in the inbox at landing.

**F22. Nits** (SEAM-9): the placeholder prefix in STATERECORDS (BASE has it); `.start` reaches nobody. NOTED.

## Rows of the change

All 21 rows whose suite I ran on a plant are caught, and so are S1114 and S1120 (30 and 36 failed checks, clean 0). S82 and S6100 were run by the checks critic and are caught. S693 was read only. Every plant of the ledger still applies and compiles (2,716, 0 red). The two deleted rows: justified, row P2 and its only source are gone; a part gcc refuses to copy is now red in the evaluator.

## PROBED-AND-HELD

- Answers, SUBJECT against BASE and libpcre2, every start and all groups: 578 corpus walkers under five flag sets, 4,000 random patterns at the default and 2,500 under three sets, 0 differences; about 71 million calls asked of libpcre2 by the coordinator, more by the critic. 640 `&` and `&~` patterns against a by-hand judge: equal. `_match`, `_next`, `_next_n`, the iterator, `_search_in`: equal.
- Movers: 579 of 7,523 at the default: 526 walkers and 53 compounds with one; at --engine=dfa also 328 group steps. No engine moves, none is refused by one alone.
- Record check: 1,422 walker machines and 162 group steps, 0 refused. P2's reason is gone: no gcc failure in over 400 artifacts with forced layouts, 18 of them large.
- pcrec's own time and memory: linear to 8,000 sets. Edges of the caps: the same kind of refusal, the raised caps work.
- D252: no row or condition names a compiler. Goals served in order: G1 holds, G2 holds, G3 holds for the corpus and not for F1's family, G4 is the night's, G5 holds.

## By id

ANSWERS-1 F3, -2 F11. SEAM-1, -3, -4, -5 F17; -2 F12; -6 F18; -7 F19; -8 F21; -9 F22. CHECKS-1 F5; -2, -3 F4; -4 F6; -5 F7; -6 F11; -7 F8; -8 F9. COST-1, -2, -3 F1; -4 F2. CONTRACT-1 F19 (corrected); -2 F12; -3, -4 F13; -5 F14; -6 F15; -7 F16; -8 F18. COORD-1 F10.

## For the guide

- A size table made of families that a design's author thinks of needs one family per FORM of the new text at its widest (here: a state of many ways). F1 was found by asking for each form's worst shape.
- A frozen timing list is asked which form each cell reaches; a form whose widest case is absent from it is added before the run.

## Freeze

Main moved from 54579c0df to 416e1d553 during the round; the one change under src is K290's merge (abi 123). A trial merge of the subject with it conflicts in abi_changelog.md, match_api.md, src/gen/emit_dfa.c, run_codegen_tests.sh and S693: the abi number and the range test, as foreseen. K290 adds rows S6120 and later to the shard tables, so F10 is done after the merge. The merged tree was not built by this round: the answers of `\G` patterns beyond the end are asked again on it. lane/walkerc is at 10862f3e1 now: besides its report and evidence it changes S6090 and S6095 (six lines), which this round did not read.

## Main's rulings (2027-01-01)

- **F1.** (a) FIX-NOW, as proposed: the family (8, 20, 80 words, two texts) joins the timing cells and section 6's table, written before any cycle is read. (c), its first half, is **pulled in front of the timing**: the stay row for one or two bytes beside three ways or more is built in unit C (trial `coord-fewstay`), as a row of the loop's choice with its own reason, and is timed as part of it. Its second half (a form for a state of many ways) is first a study: compile and instruction counts only, of at least two forms, one of them today's address table as a row of the one writer, each with the copying problem of row P2 answered; no build. (b) goes to the owner AFTER those two, with cycles and the range as they then stand: D255 point 3 does not cover this family, so unit C does not land before his answer.
- **F2:** one cell in the night's list. **F3:** at the merge, as written, with the `_match` case.
- **F4 to F9, F12 to F18: FIX-NOW,** with the rows F4 asks for from S6106 to S6109. **F10:** after the merge. **F11:** the sentence.
- **F19, F20: PLAN** rows. **F21:** one line in the bench's inbox at landing (main writes it). **F22:** noted.
- **Process change accepted:** at setup, a round on text that will be timed lists, per form of the emitted text, which timing cells reach it and its widest case; a form without one is a finding.
