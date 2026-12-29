# caretua4: the one-pass `^` search is on by default

## Summary

- **Built:** a pattern with `^` on only some branches is searched in one pass by default. `-fno-one-pass-caret` (`PCREC_NO_ONE_PASS_CARET`, bit 60) brings the old search back for a pattern, to the byte. 26 of the 64 flag positions were free; 25 are now.
- **Not built, by rule: the look before a repeated library call.** Every such call is written by the kit, so it is R-66's. The census, the count of movers and a trial patch are below. D243 wants it in first: land this after the kit's change.
- **Movers**, of 6,879 corpus patterns: 124 (byte) and 125 (utf8). 97 of each get another search; the rest are split patterns that gain an `#include` line nobody needs. Captures off: 134 and 135. Five patterns leave the VM for the DFA, because the DFA now hosts their lookbehind: `(?<!ab)c|^d`, `(?<=ab)c|\Ad`, `(?<=ab)c|^d`, `(?<=key=)[a-z]+[^#]*d[^#]*;(?:$|^)`, `(?=ab)(?<=ab)a|^d`. Under `--engine=vm` only these five move, and only in the reason given for the engine (a comment, `RX_ENGINE_WHY`, `.engine_why`): it is now the request, not the lookbehind. (Corrected by lane caretua5; this report first said none.)
- **Answers:** every mover equals libpcre2, in both encodings, with and without captures. Of 1,500 generated patterns none answers differently on and off.
- **Found on the way, on main already: K265, a wrong answer.** `b+(k*+)\1` on `bbk` finds no match; libpcre2 and Python answer 0 to 1. No `^` is involved. Cause: the pass that makes loops possessive, at a reference to a cut group. Main has filed it; lane k265 fixes it (R-1).
- **K199 and K238 are narrowed, not closed.** Cured where the search applies; both headings name what is left.
- **The guide says a tenth, not a quarter.** The design's rule of thumb ("more than a quarter of the text inside matches") does not hold against the night's times.

## Decisions

- **No abi step** (D207). No interface or scaffolding byte moves, only which search a pattern gets. 122 stays the next number and no reader of it moved.
- **The deny is a cell of the scan-choice table,** not a test beside it, and `--list-axes` has a new axis `scan-choice` that lists the table's seven rows. Before, no listing showed why a pattern is on the attempt scan.
- **`--harness=one-pass-caret` stays, as a trace:** it prints how a first run ended and moves no byte. Checks that used "without the lever" as their control now use the switch.
- **"A tenth".** The night's find-all cells at 4 KiB, time over the old search's, by the share of the text inside matches (`share.py`):

| share | cells | median | slower than before |
|---|---|---|---|
| under 2 % | 135 | 0.41 | 28 % |
| 2 to 5 % | 139 | 0.89 | 45 % |
| 5 to 10 % | 4 | 1.68 | 3 of 4 |
| 10 to 40 % | 36 | about 1.6 | most |
| over 50 % | 334 | 1.8 | 92 % |

  Most cells between 5 and 40 % are a reviewer's made-up patterns; the four of our listed patterns there read 0.7. So "a tenth" is a hint to measure, and the guide says so.
- **The guide's four slow texts carry times** (11, 9, 7 and 200 times), the worst of the night and of caretwhy. By the cycles below the third should fall to about 3 when the kit's change is in (not timed): one line to edit then.
- **Witnesses of the attempt scan keep their meaning by taking the switch.** Where the pattern now moves, most checks ask both: the start-boundary cells, the engine choice, the thread-safety scan, and the `&` span check.
- **The mech shard table keeps 120 shards.** `cloud_reweight.sh mech` writes 90 again, the count that reached the 180-minute wall (bfd9754d4): the kinds table still says three waves and a set-up of 35 s. I ran the planner by hand with 120. Worth a fix of the kinds row.

### For the kit: R-66's evidence

**Rule:** a find asked from inside a loop, whose position is overwritten in place, looks at the byte it stands on before it calls. A search's one first call stays.

| writer in memfn/src | repeats? |
|---|---|
| `pf_memchr_use`, pffind.c: the start state's hop, the start filter, the landmark walk's next hit | yes, always. BOTH texts of the report come from here |
| `memchr_body`, ofsskip.c: the offset-skip and run functions | yes, in the verify loop |
| `wf_b_memchr`, window_find.c: the window search | yes, in the retry loop |
| `landmark()` under PC1, precheck.c | yes, over the landmark's hits. Not in the trial |
| `pf_memchr_back` (the `(?m)^` jump); `ofs_pair_text` | they look already |
| `landmark()` under PC2, `gate`, `set_rest` | one call a search: leave |

**Movers if all three are changed** (6,879 patterns; `census.py`), patterns without a start anchor / with one:

| arm | `pf_memchr_use` | `memchr_body` | window | any |
|---|---|---|---|---|
| byte | 931 / 0 | 881 / 48 | 736 / 1 | 2,446 / 49 |
| byte, no captures, this branch's search on | 892 / 10 | 748 / 40 | 894 / 23 | 2,450 / 73 |
| utf8 | 1,051 / 0 | 951 / 48 | 760 / 1 | 2,638 / 49 |
| utf8, no captures, this branch's search on | 1,011 / 10 | 838 / 40 | 914 / 22 | 2,639 / 72 |

So the change is about patterns WITHOUT `^` far more than with it: for the one writer the two texts need, about 900 to 1,050 against 10. The rule holds for them too (the call repeats), but the timing owed is theirs.

**Instructions a byte**, only `pf_memchr_use` changed (`look_cost.py`; one run each, 64 KiB, answers equal; the cycle column is a hint):

| pattern, text | instructions, before to after | cycles |
|---|---|---|
| `(?:^\|x)q[^;]*;(?:$\|\s)` on `xqa;` then `q` | 67.1 to 40.1 | 20.2 to 8.2 |
| `(?:^\|\W).*=\d(?:$\|\s)` on `=a=a..=7` | 71.1 to 59.1 | 17.6 to 13.2 |
| `.*=\d(?:$\|\s)` on the same | 42.6 to 31.1 | 11.3 to 5.6 |
| the first two on the specification and on source | 1.00, 1.01 times | same |
| `t[a-z]+\d` on the specification / on source | 1.03, 1.03 times | 3.30 to 3.42 / 2.85 to 3.04 |
| `e[a-z]*@[a-z@]*;` on the specification | 1.04 times | 0.40 to 0.42 |

The last three rows are the price where the call does move on: 3 to 4 % more instructions. Trial patch, evidence and not a method: `caretua4_evidence/look_trial.patch.txt`.

## Checks run

| check | result |
|---|---|
| `movers.py`: 6,879 patterns, 6 option sets, exit code + C + messages | with the switch: today's main, 0 different. By default: today's main under its lever, 0 different |
| `one_pass_caret_check.py` | no failure |
| answers, `caretua3_evidence/answers.py` | movers: 124, 134, 125, 135 patterns, 382,848 questions (search from every start, match-here at every position, find-all): all as libpcre2. Generated (seed 4041): 6,000 compiles, 2.27 million questions, 0 that only this build gets wrong or refuses |
| K199, K238 (`kcount.py`) | a match's byte at the end of 32 KiB: 3,068 million instructions, now 266 thousand. "Exactly here" at 32 KiB: 655 thousand, now 57 |
| S5770 (the deny not read), S5771 (the listing without the switch) | detected, detected |
| every sabotage row still reaches its place | 2,496 rows; the seven that had lost their witness are re-aimed and read as declared (S235, S744, S1160, S5274, S5291, S5292; S490 only needed the pins) |
| local sections | a whole `make -k test`, before R-2: 6 red sections, each a witness or pin that moved (test-assertions, uniform-fold, memfn-reach, memfn-targets, memfn-simdfloor, checkers-d27). All six repaired and green, as are codegen, rxtsource and startset after the last pins |

- **The start filter's own guard** ([dfa-bot], sound-F2) assumed that a pattern that asks "is this the text's start?" is never on the one-pass scan. It is now. The machine carries that question as a start state of its own (U-A3's `present` row), and the build refuses if the filter's premise fails. The check now asks both halves.
- **The stop rule.** It names any answer that differs from libpcre2. Two generated patterns do, the same on main and with the switch: K265, and U9 (libpcre2's own recorded bug; its `NO_AUTO_POSSESS`, Python and pcrec agree). I read the rule as answers this unit causes; R-1 confirms it. No pattern was left out of a sweep: the tool prints the two by name, `(?:b+\|(?m:^))((?i:k)*+)\1` and `(\W\|(?:\n^)?)\d*(a)?+\w{2}(?m:$)`.
- **The `&` span check built its machines without the `present` row** the driver sets, and read thousands of wrong answers that no artifact gives. It now builds what the driver builds, and asks each moved program on both scans: 1,488 programs in the full run, 0 wrong (`span_counts.tsv`, new column `one_pass`).
- **The kit's wide-class census (d3) read the wrong artifact.** It took the last one begun for the one that ships; after a second run it is the first. Fixed in `r33_sim/collect.py`; it lost no member. Its record count falls by two: six literal movers such as `(?:^)?ab` now search for the literal itself and need no needed-run test in front.
- **The uniform-fold check counted one machine twice.** A landmark walk writes the anchored machine a second time; the stamp counts tables by machine, as its contract says. Older than this unit (`(?:y|xx)q[^;]*;(?=;)` on main); a moved corpus pattern showed it. Fixed in the check, with a witness; no emitted byte moves.
- **Tests added** (tests/shown/anchored_starts, libpcre2's answers): 13 patterns in both encodings, among them the three of the brief the corpus lacked (`(?:^|\W)foo`, `(?:^|,)foo`, `^\w+`) and K199's two open shapes. Every pattern in caretwhy's list was already there.
- **test-assertions' population pin, 20 to 21** (R-2). `(?m)a$|^b` joined. The mechanism is live: its search loop asks the by-class accept table for the byte in hand, and the section compares its answers with libpcre2's. The older scan has such a table too, under a name this count does not look for.
- **11 blinded cells of test-checkers-d27 take the switch** (R-3; P10: 9, W3.7: 2), expectations unchanged. They promised the VM for a `^` beside a longer lookbehind, as `(?<=ab)c|^d`; `tuning.md` §2.32 row 2 moved in this change. The new default has rows of its own: the codegen section holds the engine of the four patterns (default, `--engine=dfa`, and with the switch), tests/shown/anchored_starts their answers.
- **The needed byte's early test** (`lone_byte.py`): its two quadratic witnesses are linear by default now even without that test (24 million loads to 8,200 on 8 KiB). They keep their meaning under the switch, and each has a second row for the default.
- **Not done:** no timing. Nothing here was run with the kit's change in.

## State at handoff

- **Last ruling applied: R-3.**
- **Landing order:** after the kit's R-66 (D243). Until then the two texts of caretwhy stay slower with this search on than need be. No abi step.
- **Cloud, all at `14a7faf4874e269c0ea8a8b9acfcb4cc98eae8c6`** (verdicts not awaited; the only later commit is this report). `git ls-remote origin` shows that sha at each of:
  - `refs/heads/cloud/main/test/caretua4`
  - `refs/heads/cloud/main/recidentity/caretua4`
  - `refs/heads/cloud/main/axes/caretua4`
  - `refs/heads/cloud/main/asan/caretua4`
  - `refs/heads/cloud/main/mechrows/caretua4.rows.S5770_S5771_...` (28 rows: my two, the six re-aimed, S4857 and S4858 of the early test, 18 caret rows). S1160 is declared unreached.
- **K265's entry is not in this branch**; it comes with the merge of main (R-1).
- **Owed, a re-cut of P10** of the checkers extract with a blinded author, at the next re-cut (R-3).
- **After R-66 is in:** edit the guide's third slow text (11, 9, 7 and 200 times), once timed.
- **For main, older than this unit:** a split pattern can carry `#include <string.h>` twice, since a part asks for the header the whole already has. `^a+|a+$` and `^ab|ab$` do it on main. Harmless to C. By default `^\s+|\s+$` joins them, so the include check's witness (`run_targets.sh`, d.c) takes the switch. The place is `need_string_h` in `pcrec_emit_prologue`; a fix moves artifacts of patterns without this search too, so I left it.
- **[ENG-ABS-CARET]'s status and next step** in plan.md are left to main.
- The borrowed copy is returned; nothing of mine runs on the box.
