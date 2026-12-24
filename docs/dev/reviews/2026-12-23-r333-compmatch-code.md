# r333 compmatch code round (one critic, opus)

SUBJECT 06ed50da2, BASE 757a400c4. Started 23:44, 2026-12-23.

## Findings

### F1 (question 1): the `pred-memchr` condition is NOT redundant, and no check holds it
Repro: `^a|(?<=\n)a$` (also `(?:^|(?<=\n))a$`, `^a\z|(?<=\n)a\z`), default options, byte and utf8; both are splits. Plant: `attempt_cand` (src/gen/emit_dfa.c) does not read BOUND under a one-attempt request.
Observed with the plant, subject "axa\na", match-here at 1: 1. Expected (and the subject's answer, and libpcre2 anchored): -1; the match is at 4.
Why: `(?<=\n)` leaves the newline as the only live predecessor byte, as `(?m)^` does, but unlike `(?m)^` it keeps Q on rev-end, so the split is admitted. The memchr then moves `start` inside the iteration, past `start_max`, which is tested only at the loop head.
Count: pool `mem` (864 patterns, 1,728 artifacts, 576 splits): plant moves 432 split texts, 222 artifacts wrong, 4,114 cells; subject 0.
The new check is green under it because its pool has no `(?<=\n)` arm.
Proposed: FIX-NOW (test only): add `(?<=\n)` to MIDS of match_here.py and a sabotage row for this condition.

### F2 (question 3): the loss is not 13 to 15 instructions; it grows with the pattern's bounded width
Instructions per call, 64 KiB text, -O2, before / after, text begins with W bytes the pattern can consume and the attempt then fails:
| pattern | search | match-here at 0 |
|---|---|---|
| `(?:^\|b)q{1,20}$` | 117 / 347 | 71 / 301 |
| `(?:^\|b)q{1,200}$` | 114 / 2505 | 68 / 2459 |
| `(?:\A\|b)q{1,400}\z` | 114 / 4108 | 51 / 4045 |
About 10 to 12 instructions per byte consumed, up to the pattern's greatest width, on every such search. The 13 to 15 is the two-byte near miss only. The lane's report states the bound in words but shows only small figures.

General form that has no loss: in a one-attempt body the window is a VERDICT, not a move: `if (subject_length > W && search_from < subject_length - W) return 0;` (a match begins at n-W or later, so the position asked about has none). Same kind as the minimum-width check. Built as tree `verd` (window row admits again; `pcrec_emit_end_window_clamp` writes `return 0` under a one-attempt request):
| pattern | search, every text | match-here |
|---|---|---|
| `(?:^|b)a$` | 84 (111 before the fix, 107 after) | 38 (65, 61) |
| `(?:^|b)q{1,200}$` | 73 (114, 109 to 2505) | 27 (68, 63 to 2459) |
| `(?:\A|b)q{1,400}\z` | 89 (114, 108 to 4108) | 26 (51, 45 to 4045) |
Answers: pools `mem`, `a` and the lane's own 1,800: 0 wrong of 8,628 artifacts. It is cheaper than both forms on every cell measured.
Proposed: FIX-NOW if main wants no regression against 0.2.0 (about six lines; S5290's text and the tuning.md 2.26 paragraph 4b sentence change with it; the part's stamp reads W again), otherwise a PLAN row. Not a reason to hold the wrong-answer fix. Unlock, not tested: a verdict lands nowhere, so the utf8 and `\G` declines need not apply to it.

### F3 (question 2): the check's generated splits miss four forms
Counted in the emitted text of the pool's 882 splits, against the pools of this round:
| form | lane's pool | this round's pools |
|---|---|---|
| Q never (floor only, `a{0,4}\A`) | 0 | 282 |
| F with a start state chosen by the byte before (`seed_state`) | 0 | 2,110 |
| F with accept read by the next byte (`\b`, `(?m:$)`) | 0 | 2,204 |
| split with groups (`(?:^|b)a$(z){0}`, NCAPS 2) | 0 | 8 |
The subject answers right on all of them. The corpus holds a few floor-only splits (4 of 15 in a one-in-ten sample), none in the arm the sabotage rows run.
Match-here WITH captures is asked and compared per group with libpcre2, but on the VM only (392 generated artifacts): no split in the pool has a group.
Proposed: FIX-NOW with F1: MIDS gains `(?<=\n)` and `\b`, plus a short hand list (`a{0,4}\A`, `(?:^|b)a$(z){0}`), and floors for these forms.

### F4 (question 2): the corpus half costs most of the 2m27 and holds no row red
The generated pool alone: 15 to 17 s at 2 jobs, and it alone is what the mech arm runs. Red artifacts by plant, whole pool / every 10th pattern: S5290 70 / 6; S5291 452 / 46; S5292 452 / 46.
The corpus has 0 artifacts red before the fix (the script's own header) and its 36 byte splits have identical text under F1's plant. One in ten corpus patterns: 1,156 artifacts, 14 s at 2 jobs, and still red under S5291 (12 artifacts).
What the corpus half does add is VM and search-filter match-here at every position, so a sample is worth keeping.
Proposed: FIX-NOW or PLAN, main's choice: the splits whole plus `EVERY=10` in `make test` (about 30 s at 2 jobs), the whole corpus by hand or in the full battery. `--every` exists and scales the floors.

### F5 (question 2): leaving the script out of asan and ubsan is not justified by its cost
The exclusion's reason names 13,500 artifacts. The generated pool alone under `-fsanitize=address,undefined` took 44 s at 2 jobs, 0 reports; `MH_CFLAGS` already carries the flags. The excluded line itself says a split's match-here is run under no sanitizer.
Proposed: PLAN (small): the script reads GENCFLAGS and the sanitizer run asks `ONLY=splits`. No defect found: 13 option arms of 336 splits each under both sanitizers were clean.

### F6: one sentence of the lane's report is wrong
"The pre-check's handoff raises the loop's first start but not its last": no pre-check is emitted on a one-attempt body, the `one-attempt` row of PRESENCE takes it (REQ_WHY reads `one-attempt` or `none` on all 3,998 splits read here), so there is no handoff. Were it emitted, the sentence would hold (plant `pres`, below). Proposed: DOC.

## Question 1: every place that can move the start, and what declines it
| place | what stops it on a one-attempt body | tried |
|---|---|---|
| end window (`attempt_entry` calling `pcrec_emit_end_window_clamp`) | `cand_window_applies`, the fix | held |
| minimum-width check | returns no match, never moves; WIDTH reads none on this route | by reading |
| needed byte / run pre-check and its handoff (`pcrec_emit_req_byte_check`) | PRESENCE row `one-attempt` (`req_route_one_attempt` through BOUND), so FIRST's rows have no pre-check to use | plant `pres` (row off): 1,820 artifacts of pool `a` emit it, 0 wrong: a raised first start exceeds `start_max` and the loop is empty |
| predecessor-byte memchr (NEXT `pred-memchr`) | `attempt_cand` reading BOUND | F1: load-bearing, unheld |
| offset skips, first-byte / class searches, handoff re-entry | routed on the unanchored route or the VM only; `pcrec_emit_dfa` and `pcrec_emit_vm` refuse a one-attempt request on any other route | by reading; F's DFA_PREFILTER "none" on all 3,998 |
| rev-end, cover, landmark walk, char-step (LOCATE), RECOVER | CAND_ROUTE_DFA only; same refusal | by reading |
| encoding guards in the loop (K50, K73) | `continue` past the only start: no match, never another start | 91,056 mid-character cells per utf8 arm |
| the loop's own `start++` | BOUND `gstart`: `start_max = search_from` | held |
| startpos guard of the entry | anchored form answers -1 under align | align arms |
| captures form of the split | the same call of F | compared in every cell |
| `unwrapped` body, DFA iterator retry | own anchored body: start-zero and startpos guards only, no clamp, no search | by reading, not probed apart |
| VM match-here, VM iterator retry | the VM writes its clamp in the search entry only | match-here by the lane's pool; retry by reading |

## Probed and held (subject, 0 wrong)
- Against libpcre2 anchored at each position and the artifact's own search, byte and utf8: pool `a` 5,100 artifacts (3,140 splits, 2,012,212 cells); `mem` 1,728 (576 splits, 675,722); `dead` 432 (282 floor-only splits, 171,726); groups 8 splits; the lane's pool 1,800 (882 splits).
- 13 option arms (startpos guard off / align, utf check with each, -i, no handoff, no start set, min-size, max-speed, simd), 336 splits each, 404,544 cells each, ill-formed UTF-8 and mid-character positions included, asan and ubsan on. The control here is the artifact's own search, not libpcre2.
- BASE is red on the lane's pool: 70 artifacts, the lane's figure.
- One-in-ten corpus sample: 1,156 artifacts, 0 wrong.
Not done: `make test`, any suite, the whole corpus, the mech rows through their runner (S5291 and S5292 were built from their own texts, S5290 is BASE's condition), the iterator entries.

## Verdict
MAY LAND: the fix is right and no wrong answer was found in it. F1 should land with it (test only: the sibling condition gives K243's wrong answer when removed, and nothing would see it). F2 is a measured loss against the release with a cheaper form ready; main chooses now or a row. F3 rides with F1.

REVIEW COMPLETE

## Rulings (main, 2026-12-23)

- F1, F3: FIX-NOW: the arms `(?<=\n)` and `\b`, the hand list, floors for the four forms, and a sabotage row for the `pred-memchr` condition.
- F2: FIX-NOW, the critic's general form: on a one-attempt body the end window is a verdict (`return 0`), never a move. It replaces the decline; the cost against the release goes and the class stays closed. The unlock (utf8 and `\G` need not decline a verdict) is a line in K243's entry, not built (D77).
- F4: FIX-NOW: the generated splits whole and one corpus pattern in ten in `make test`; the whole corpus by hand (the command in the script's header).
- F5: FIX-NOW: the splits ride asan and ubsan.
- F6: DOC, with the lane's report.
- Lane compmatchfix, then landing; no second round: main reads the diff, and the critic's pools `mem` and `dead` are the fix lane's acceptance runs.
