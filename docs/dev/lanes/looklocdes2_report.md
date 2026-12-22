# Lane looklocdes2: revision 2 of the [LOOK-LOCATE] + [UTF8-RATE] design

## Summary

`docs/design/memfn/look_locate.md` is at rev 2 (PROPOSED), after review r275. All 19 findings are disposed as proposed.

- **RM** is ready to build and waits on no owner answer. It is no longer timed: identical C has nothing to time.
- **SPAN** no longer turns any search quadratic or into a give-up. Row `no-scan` is deleted (R-3). VM movers go from 15 to 4, all movers from 55 to 42 in byte mode. It needs `dense-in-new-byte`.
- **TABLE** is written so either answer to `table-order` fits, by one constant. It needs both answers.
- **The two tables**, 40 ordinary words in each of 32 languages: (a), the ruled table, makes 445 of 1,280 searches slower and 596 faster and harms 17 languages. (b), one rate for continuation bytes, makes 27 slower and 292 faster and harms one, Polish.
- **New in this revision, not in the review:** RM's guard, as rev 1 specified it, refused patterns that compile today, such as `^\B\b` (an empty machine is not an unbuilt one); it is corrected. SPAN must not trade a one-byte search for a two-byte one (row `nothing-better`, second half); the blinded listing moves 24 rows under SPAN, not 15, and three of them have a specification column that states today's rule; the
  K192 fix's check `[5.12l]` needs an arm for a run that starts in a lookbehind; and under TABLE the byte/utf8 pair check (run_encoding_checks.sh) goes red, which neither rev 1 nor the review listed.

No timing was run, no product code was changed, and every unit is still without a build go.

## Findings by id

"Re-checked" says what was looked at again on this lane's own tree before the text was changed.

| id | done in the design | re-checked |
|---|---|---|
| F1 | row `no-scan` deleted; `no-restart` asks for a forward scan; growth cells per row | reproduced on rev 1's prototype: x16 on four shapes; rev 2 x4.0, same C as today. For each of the ten rows a text on which today's search ends early: 0 new growth |
| F2 | two named answer tests | reproduced: today 0, rev 1 -2, rev 2 0; libpcre2 no match |
| F3 | both tables, how each is derived, what each does to 32 languages; the owner question | the review's 15 words: 10 lose under (a), worst x16.2; 0 move under (b) |
| F4 | the bench's six-table run is cited and set beside the counts | read from its records: 20 patterns, x0.78, 9 faster, 7 slower |
| F5 | goal 3 reworded; predictions come from the count | `(?<=ab)(?i:cdef)`: x3.8 on the 70-byte sentence, x0.45 on real English |
| F6 | all five crafted classes, both encodings; a real-file table; TABLE has its own regime table | re-counted for the rev-2 movers |
| F7 | `dense-in-new-byte` rewritten: key=value example, a non-English one, true sizes, gains and losses counted, the owner's words quoted | `(?<=status=)failed` x3.41, `(?<=key=)[a-z]+` x7.58. Largest sizes are now x204 and x277; the review's x330 belonged to a pattern that no longer moves |
| F8 | goal 4, the French and the ASCII predictions corrected | `x86_64` x3.38; `(?<=é)e` on French sentences x0.50 (the review's paragraph read x1.82: it has more accents) |
| F9 | verdict table with computed classes, pinned files, a noise and re-read rule, sizes printed in the owner row; RM's timing dropped | drill: 13 outcomes, 8 verdicts, 0 wrong |
| F10 | `holds` looks from the first consumed position on; the no-landmark case stated; negative pair | in the prototype |
| F11 | five text corrections; departures table; row 8 called an estimate, with a check | trap for the dropped half: 0 in 8,666 compiles. Pick and search disagree on 0 of 33 movers |
| F12 | scale, rounding, what the 30% is a share of, the C1 controls, 72.2%; D160 superseded in shape | (a) recomputed in integers: 256 of 256 rows |
| F13 | no marker comment; the note reworded; the switch by identity; `source authored`; the uprops sandbox | the stand-ins carry the switch and the note: see "Checks run" |
| F14 | the guard corrected and its test placed; new witnesses, each reaching a different answer below its row | rows printed by the prototype |
| F15 | suites run on both stand-ins; red lists with cures | see "Checks run". Two reds beyond the review's list: the pair check, and §15, whose cause is a duplicate block, not a wrong edit. `l2_promise.tsv` does **not** go red under TABLE (the review expected 32 lines) |
| F16 | one section, "Registering the two switches"; anchors corrected; the hand-written assertion stays; the no-rate test per landing order | the anchor lines of S474, S494, S311, S1707, S1712, S3405, S3484 read |
| F17 | goals 4 and 5 reworded; [SPAN-PICK-UTF8] re-scoped | |
| F18 | reader table with mover counts; texts that become false; private-use limit | the suspected threshold flip is **real**: 10 patterns move to `adaptive-dense`, 2 of them against byte mode, x1.12 at worst. Re-fitting is left to a trigger (PLAN) |
| F19 | all counts re-taken on a tree with unit 4 and the K192 fix; the recount is also a gate on the build | one consequence found, `[5.12l]` |

## The two tables

**(b)'s rate.** The continuation bytes' counts in (a) add up to 407,414. (b) divides that total evenly over the 64 of them and scales it by the same rule: 4,895 ppm each. It uses the same data and the same 30%, and no measured word or text. It sits below every lead byte (7,228 ppm and
up). ASCII letters rated commoner: a c d e h i l n o r s t u. Rarer: b f g j k m p q v w x y z.

| population | (a): lose / even / gain, mean | (b): lose / even / gain, mean |
|---|---|---|
| 32 languages, 40 words each, real sentences | 445 / 239 / 596, x0.88 | 27 / 961 / 292, x0.74 |
| nine scripts, 20 words each, a second text | 86 / 35 / 59, x1.23 | 0 / 180 / 0, x1.00 |
| the bench's 20 patterns on its 7 texts | 38 / 59 / 36, x0.83 | 8 / 93 / 32, x0.76 |
| ASCII patterns under `-e utf8`, 171 cells | 20 lose | the same 20 |

**Instrument check, fixed first:** counts of (a) must agree in direction with the bench on at least 15 of its 20 patterns. 17 of 19 distinct ones do. `(?<=é)x`: bench x0.36, counts x1.00, because unit 4 has since made both sides fast; on the tree without unit 4 the counts agree. `(?i)straße`: x0.94 and
x0.96, either side of the 5% line.

**Who loses, and why.** (a): the scripts whose letters share a middle byte (Lao, Thai, Sinhala, Georgian, Chinese), or whose common letter ends in a byte many characters have (Russian `о`). (b): Polish and some Czech, because the ASCII half of both tables is English and `z` is common in Polish. In every losing cell the
byte newly searched is commoner in that text than the old one.

**Not chosen here.** An observation for whoever takes up caseless search: raising lead bytes above any two continuation bytes together also wins caseless Cyrillic, 20 of 20 words. Those words were picked after seeing `(?i)москва`.

## Checks run

Trees: N = main eeedb8a06 plus lane/k192fix2 56e4670f8's code and tests; S4 = N plus SPAN rev 2; TBa, TBb = N plus table (a), (b).

| check | result |
|---|---|
| RM: SPAN's switch set, whole corpus (6,262, byte and utf8) and 2,799 generated patterns under six settings | 0 differ from today; before the guard's correction 154 of the generated ones were refused |
| the 118 generated patterns SPAN moves: answers and growth | 1.2 million cells, 0 differences, 0 growing |
| SPAN with its switch; without rates; forced VM in both encodings; `-fno-req-handoff` | 0 movers each |
| SPAN answers against libpcre2, every start offset: movers and 156 chosen patterns | 3.7 million cells, 0 differences, 0 newly growing |
| table (b) answers, 898 movers | 890 compared, 7.2 million cells, 0 differences |
| span counts and hashes in every counted cell, all arms | 0 differ |
| TABLE with its switch, both tables, `-e utf8` | 0 of 6,262 corpus patterns differ from today's result |
| the switch goes by identity | a caller's own `default.rxt` and `weblog` keep their digests; the built-in one, also by name, gives `none` |
| the note, reworded | prints for a byte-only analysis; also printed, falsely, for `--analysis default`: the design's rule corrects this, the stand-in does not |
| suites on N | all green but one: run_codegen_tests' `[SABANCHOR]`, because the scratch tree has no git. The same line fails on every stand-in |
| suites on S4 | red: run_facts_checks (2), run_prechecks (1), run_codegen_tests `[SABAFTER]` (S3677), the blinded listings (1 and 24). Green: the 13 others, listed in the design; run_dfa_stamps failed first, on the guard, and passes since. The rest ran before that correction, which only reaches patterns that can match nothing |
| suites on TBa | red: run_prechecks (9), test-findings (1,566 lines, 4 causes), run_encoding_checks (11), test-rxtsource (1), the blinded listings (1 and 20). Green: 11 others (test-uprops too, whose `--check` does not know the new product yet) |
| §15's cure, on TBa | passes: the 1,554 lines are one cause in the test's own tool |
| suites on TBb | run_facts_checks, test-encseam and run_startset_checks green; run_prechecks (8) and the listings (1 and 20) red; test-findings, run_vmhat_checks and run_dfahat_checks hit the 118 s cap: no verdict. The other suites were not run on (b) |
| `verdict2.py` | 13 outcomes, 0 wrong |
| test-plan-lint, test-doc-lint, test-spec-history, test-claudemd-size | rc 0 |

The SPAN answers ran on the build before row 8's second half. Its movers are a superset: on 4,840 patterns under four settings every pattern that differs between the two builds equals today's C on the new one.

## Open points

- **For the owner:** `table-order` and `dense-in-new-byte`, in the design's last section. I did not choose; for the second the design states a leaning of yes.
- **For the manager:** three blinded listing cells (A06, A10, A12) state today's rule in their specification column, so SPAN's build needs a contract change and a blinded author before them.
- **Not run:** any timing; run_dfahat_checks on TBa to a verdict; any sabotage row; a build with a shipped table and SPAN together (SPAN's utf8 counts were given the table as a named analysis); the second pair-check pass the design adds.
- **A gap in the pricing:** the two utf8 thresholds of F18 are left as they are, with a trigger.
- **Mistakes made on the way, and what they touched:**
  - My first tree lacked the two lanes' code: a dry-run of `patch` had consumed its input. All counts were taken again. Only the instrument check of that run is kept (`tables_result_main_alone.txt`), because the bench's pcrec lacked that code too.
  - I rewrote table (b)'s file while a census was reading it, which showed as one impossible mover. That census was run again.
  - (b)'s lead bytes were first set just above the flat rate. R-2 says the same lead bytes as (a), so it was changed and run again; no verdict per language moved.
  - The verdict table's "no gain" row first averaged my hand-picked cells and gave STOP for (a) and for SPAN under utf8. It now averages the drawn populations, whose make-up was fixed before. I changed it after seeing counts, before any timing.
  - The censuses first held only patterns with `(?`, so they could not have seen a move elsewhere. The whole corpus was run at the end: the same 42 movers.
  - One stray redirect created and removed `/tmp/x`, outside the allowed temp root.

## STATE AT HANDOFF

- Branch lane/looklocdes2, committed, not pushed, not merged. Changed: the design, its line in `docs/design/memfn/CLAUDE.md`, this report, `looklocdes2_evidence/`.
- Nothing of this lane is left running. Its prototypes are in `/var/tmp/pcrec-pcrec/scratch/looklocdes2/` (N, S4, TBa, TBb); the diffs that rebuild them are in the evidence directory.
- Next: the owner's two answers. RM can go first without them.

OWED: none
