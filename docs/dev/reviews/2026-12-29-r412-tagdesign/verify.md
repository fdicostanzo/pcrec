# r412 verification (coordinator, inline; box free until 00:50, no timing)

Oracle here: Python `re` for the group answers (a second witness beside the critics' libpcre2 10.46), the kit's libpcre2 driver for the model runs, today's compiler at 3b9166b12.

| finding | verdict | the run |
|---|---|---|
| evidence re-run | HOLDS | instr_findall, instr_here, instr_none, instr_record, ratio: byte-identical to the committed files; verify big / cases: 0 wrong; plant shift on the 28: 0 caught, as the page says |
| PREMISE-1, STEPS-4 | HOLDS (answers, admission); the finish's failure follows, nothing is built | `(?:(a+)(?=bc)\|(a+))`: `aabc` g1 = 0..2, `aabd` g2 = 0..2. `--engine=dfa --no-captures` compiles; with groups it is refused for the captures alone. The model: SKIP, "lookaround body wider than one character" |
| PREMISE-2 | HOLDS (lookbehind) | `(?:(?<=fo)(a+)\|(a+))` from 2: `foaa` g1, `xoaa` g2. The `\G` pair not re-run |
| PREMISE-3 | HOLDS | build trace: `(?m)^(.*),(.*)$` builds `site=attempt` only, RX_DFA_MATCH "search-filter"; `(\w+)=(\d+)` builds match-here. The count 21 of 28 not re-counted |
| PREMISE-4 | HOLDS | here.sh again, 1,000 missing calls: 400 / 4,000 / 40,000 bytes: today 3.44 M each; DFA 3.99 / 38.6 / 384.9 M |
| PREMISE-5, STEPS-3 | HOLDS by quote | select_engine.c:735 `if (caps != CAPV_LIVE) return NULL;`; :1834 the full move, `\|\| !(others & ENGM_VM)`; both `&` patterns refused today with the captures text |
| PREMISE-6 | HOLDS | nginx interned 501 / minimized 447; uri 18 / 4; comma-12 15 / 15; access log 58 / 25 |
| SOUND-1 | HOLDS (code, answers); the wrong answer follows, nothing is built | `(a+)(\s*$)?`: `a` g2 = 1..1, `ab` g2 unset; `rx_anchored_eol_view[4] = {65535,65535,65535,6}` |
| SOUND-2 | HOLDS | chk.py `(?:(a)\b\|.)`: 2,145 of 22,384 matches wrong in both forms |
| SOUND-3, STEPS-5 | HOLDS in the answers | Python's find-all on `(\|a)`, `(a)??`, `(?:\|(a)(b))`: the second match at 0 is non-empty with its groups set. The 3,500 of 3,505 not re-run |
| SOUND-4 | HOLDS on the two witnesses | shift: `(a)?(.)*.` 1,639 of 1,880 wrong. Label: `(?:.b\|(a))*(a)` with copies left out of the minimizer's label: 256 of 1,742 wrong; unplanted 0. The families and the big table not re-run |
| SOUND-6 | HOLDS | `(a(?:$\|b))(?!c)`: 158 of 1,836 wrong |
| GROWTH-1 | HOLDS | nginx with six tails: 530 states, raw 1,094, 29 registers, 17,098 writes + 4,431 copies |
| GROWTH-2 | HOLDS, and its CAUSE is found: PARTLY curable | next section |
| GROWTH-3 | HOLDS | `{1,8}` / `{1,16}` / `{1,34}`: 1.24 / 7.78 / 99.6 G instructions of gcc; C 25 / 96 / 432 KB |
| GROWTH-4 | not re-run (its ord.py counts; the last-in-first-out worklist is in tagmodel.py, `work.pop()`) | |
| GROWTH-5 | HOLDS | 1,075,556 bytes refused without groups; the default is "size-cap-retry", prefilter "none" |
| GROWTH-6 | not re-run | |
| OWNER-1 | HOLDS | frameless.json: 248 of 283 can back up, 35 cannot; of the 28: `(\w+)=(\d+)` and the class access log cannot |
| OWNER-3 | HOLDS | by quote: fixcap_design.md:714 multiplies TWIN2 (a second today arm), the page a TAGGED arm; 0.40 x 1.06 = 0.42 |
| STEPS-1 | HOLDS | harness lever on `(a)b`: RX_ENGINE "vm", RX_VM_SEARCH "dfa", RX_VM_PROGRAM_BYTES 642 |
| STEPS-2 | HOLDS by quote | `vm_free_search_on` / `split_open`, select_engine.c:1692-1712: one switch |
| STEPS-6 | HOLDS by quote | emit_vm.c:12141 `job->vm_frameless = !v->has_push`, after the program is emitted |

## GROWTH-2: the cause of the loss on long texts, by changing one thing

`^(.+)\W(.+)\W(.+)\W(.+)$`, one match, three of the repository's documents as text: 1.31 to 1.36 times today's instructions (1.13 on one 1,280-byte cut). The SAME pattern under `(?m)`: 0.72 to 0.89.
The finish differs in three states. Read in the emitted C: a steady state steps to itself on a word byte with `r5 = r0; r6 = r2; r7 = r4` and on a separator with a true shift. `loop_of` runs a
self-loop's writes once only when ALL of a state's self steps have the SAME list, so here the three writes run at every byte. Under `(?m)` the word bytes happen to get a state of their own and the loop is clean.
Trial (verify_files/loop_rule.patch): collapse the widest GROUP of self steps that share one list which is no shift; the others keep their step.

| pattern, text | as committed | trial |
|---|---|---|
| the pattern above, nine texts | 1.13 to 1.36 | 0.74 to 0.90 |
| `^(.+)\s+(.+)\s+(.+)$`, 40 KB | 1.20 | 0.84 |
| `^(.+)\W..(.+)$`, 12 groups, 40 KB | 2.12 | 0.93 |
| `(.*)[a-z](.*)..`, 8 groups, 40 KB | 1.04 | 1.02 |
| 12 comma fields, 4,000 commas | 1.44 | 1.48 |
| 32 comma fields, 4,000 commas | 1.59 | not run |
| the 28 (find-all) | 2 comma fields 0.672, 4: 0.221, 8: 0.014 | 0.591, 0.179, 0.011; the other 25 within 1 % of what they were or better |

Answers under the trial against libpcre2: the 28, 283,814 matches, 0 wrong; 700 random patterns, 2,965,900 matches, 0 wrong.
What is left is the text where nearly every byte is a separator: the finish then shifts at each one; that cost is real and belongs on the page.
