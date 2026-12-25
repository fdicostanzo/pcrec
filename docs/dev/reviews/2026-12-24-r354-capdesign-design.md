# r354 capdesign-design: one-critic round on fixcap_design.md at 389729b15 (tree e9732fa00)

One critic, all lenses. Own answers were written before the evidence directory was opened (own_answers.md). Freeze drift: main moved by journal lines only.
BASE = the worktree's build/pcrec; TRIAL = the lane's scratch trial. Paths below are relative to this directory. Costs are instructions, never time.

**May the page go to the owner: after these text fixes (F1, F2, F3).** The answers are right; the page leaves out the best alternative to its question 2.

## Findings
**F1 HIGH, CONFIRMED (question 2, D186, D208 add. 4). A rule that removes most of the match-here loss exists, and the design does not mention it.**
The 18 % is an average of two different groups, split by a value today's compiler already stamps, `RX_RESUME_FRAMES` of the VM artifact (`python3 recomp.py`, over the lane's own losses.tsv; it reproduces 458, 1.18 and 304):
| the 458 | patterns | match-here at a match | worse | search | dense find-all |
|---|---|---|---|---|---|
| VM needs no resume stack (stamp 1) | 312 | **x1.49** | 291 | x0.54 | x0.55 |
| the rest | 146 | **x0.72** | 13 | x0.44 | x0.47 |
Rule: search and find-all move for all 458; `_match`/`_match_caps` keep today's VM body where the stamp is 1. Computed: match-here x0.90, 13 worse, worst x1.78 (long match: 11 of 80 worse, worst x2.66). Search numbers unchanged.
Size, ESTIMATED from section sizes, not built: `foo(bar)` today 4,796, moved 2,567, mixed about 2,970; so most of the size gain stays.
Its costs: two engines in one artifact, so `RX_ENGINE`, `match_form` and the frame and budget stamps need a rule, and match-here keeps the work budget; the stamp is known only after VM lowering. No line of the design or of tdfa_arch.md argues against it (grep: 0 hits). Section 4.6's cure covers 160 patterns and not the long runs.
Disposition: FIX-NOW (text): add it to 4.6 and 5 with its costs, argue for or against, and offer it in `match-here-cost`. If it is taken, build a trial before U4d.

**F2 HIGH, CONFIRMED. The page understates the match-here loss.** (a) The column is headed "change, typical" but 18 % is the geometric mean; the median pattern is **x1.34**, p90 x1.98. The same row's "28 more on about 80" is itself 35 %.
(b) On 44 ordinary patterns of mine that move (`foo(bar)`, `^(\d+)$`, `"([^"]*)"`, `^(GET|PUT) `; `loss.py`): **x1.40** at a match (39 of 44 worse, `foo(bar)` 63 -> 154), x1.49 at a first-byte mismatch; at `--tune=-2` and `-1` x1.47 and x1.57. Search x0.51, dense find-all x0.55: those gains hold.
(c) "up to x4": the lane's `here-mid` cell has **x6.40** (`(z)(?:b(?:[ac]|[ab]b|x{..}))+d`, 349 -> 2,235). That cell is missing from 5.2's table (413 patterns, mean 1.20, 276 worse).
Disposition: FIX-NOW: give the median beside the mean, list the cell, say that ordinary short patterns lose about 40 %.

**F3 HIGH, CONFIRMED (section 6). The 1.35 line cannot do its job.** The 50 timed patterns, picked by the stated rule, average x1.09 in instructions (10 bench x1.10), below the population's 1.18 and far below 1.40. Row 2 could pass while the class of F1 loses half.
Disposition: FIX-NOW: judge H on the stamp-1 class as its own cell, and set its line from that class's instruction mean.

**F4 MEDIUM, CONFIRMED (question 3). `-fprefilter` stops compiling for the movers, and the design never names it.** `pcrec -p rx -fprefilter -o o.c --pattern '(a)b'`: BASE exit 0, a hybrid; TRIAL exit 1 "-fprefilter requires the VM engine".
tuning.md 2.5 already promises that refusal for a DFA pattern, so it is allowed, but accepted commands become refused. `--emit-ir` does the same (listed in 4.2). Disposition: FIX-NOW: a row in 4.2, a line on the page, a CHANGELOG line.

**F5 MEDIUM, CONFIRMED. Readers of "captures means the VM" missing from 4.5.** Each was checked by running its command on both compilers, except the fallback row, which was read:
- tests/core/run_core_tests.sh `rf2_chk "override: a live group..."`: expects `--engine=dfa '(a)b'` refused; TRIAL exit 0.
- tests/codegen/run_vm_identity.sh 4.7: expects `_prefilter` in `(a*)b`; BASE 3 lines, TRIAL 0 (only check (3) of this file is listed).
- tests/prefilter/run_prefilter_tests.sh: `(a)b` as the default hybrid, and `-fprefilter` on it.
- tests/partlayout/run_partlayout.py: wants `prefilter=inline` on `(a)b`; TRIAL stamps `prefilter=inline/none`.
- tests/codegen/run_fallback_table.sh `adm-default`: `(a)b` with `pf=1` (read, not run).
- the spec's WHY paragraph in match_api.md 6.3 ("a capture request ... wins the stamp"): an admitted pattern that overflows now stamps the overflow (`x([a-z]{20})y`).
Disposition: DOC: add them; U4d's gate should start from a sweep of test literals that change engine (`lit.py` is a rough one).

**F6 MEDIUM, CONFIRMED (question 5). Group 0 would rebuild part of this.** Section 7 separates the two WRITERS; three READERS still take slot 0 as the matched span:
`emit_match_def` and `emit_match_caps_def` (emit_comb.c:438 and :469, `capture_spans[0][0] != ctx->pos` -> -1, and the returned length) and `pcrec_emit_compound_match` (emit_compound.c:154, :156). With a reported start after the matched one, the search-and-filter match-here would refuse every match. That form serves most `^` patterns (85 of the 458 use it, 83 of them start-anchored).
Also `_match_caps` computes E as `ctx->pos + rx_len`, so `_match` must return the CONSUMED length, as `\K` does (match_api.md 3.1¶19); section 7 leaves that open. Disposition: FIX-NOW (text): name the readers and that constraint in section 7; no U4 code.

**F7 MEDIUM, CONFIRMED (question 4). The units do not all stand alone as written.**
- U4a folds emit_compound.c's pad. No artifact reaches it: sabotage S895 is declared UNREACHED, and the split patterns I tried gave none. The byte-identity gate cannot fail on it, and its text differs from the writer's loop. Say so, or leave it out.
- U4c's `--emit-ir` text cannot be reached in U4c: `&` answers "--emit-ir needs the VM engine", the UCP boundary answers the island row (both run on TRIAL). Move it to U4d.
- Section 12 says U4c's witnesses read U4b's listing; section 9 says U4b need only precede U4d.
- No unit owns `--engine=dfa` on every resolved pattern (4.1).
Disposition: FIX-NOW (text).

**F8 LOW, CONFIRMED.** After the move `(a)b&(c|a)b` is still refused at offset 0, the offset of `(a)`, which is now allowed; 4.2 fixes this for WHY only. DOC: the `&` row names the first tracked group.

**F9 LOW.** The dial is not mentioned. All five positions move `foo(bar)`; size positions gain the size and lose most on match-here, speed positions are where F1's rule fits best. DOC: one paragraph. Losses 5.2 does not name: `(\w)\b` search x1.41 already at 16 bytes and x2.42 at 4 KB; `(?:(\d+))px` in prose x1.33.

**F10 LOW (the questions).** Question 1 gives only "yes": add what a no costs and that 304 patterns lose on match-here. Question 3 gives reasons for one side: add that the lookbehind reading finds overlapping fields (`\w(?<0>\w)\w` on `abcdef`: 4 reports against 2). Question 2 lacks F1. FIX-NOW (text).

## Probed and found sound
- **Answers (question 1).** Own generator (`fz.py`, `drv.c`): 5,400 patterns, byte and utf8: alternations, nested and repeated groups, lookarounds, empty groups, atomic, possessive, calls, folding, `\G`, `(?m)`. 4,031,640 texts, 62.1 M calls (search and match-here at every start, find-all), 6,645,466 matches: **0 differences** in any slot. A planted off-by-one is caught. 2,632 of the patterns matched no text. `\K` patterns are all refused under `--engine=dfa`, so they never move.
- 480 more patterns with a UCP `\b` or `\B` in utf8 (`fzu.py`): 0 differences. This pays much of what U4c owes.
- **The rule's parts.** The 5,400 ran under `--engine=dfa`, so nullable patterns and those with a searching match-here are in: conditions 2 and 3 are about cost only, as the design says. `resolved` is the only answer condition, and it is enough on this evidence.
- **Compile cost** at 50 to 800 groups in a row, nested, and in alternations: instructions and emitted bytes grow at most linearly, and TRIAL ends below BASE. BASE refuses `(a|b)x` repeated 800 times; TRIAL compiles it.
- **Group 0.** All 7 rows of the table and the `123` example re-run on libpcre2 with my own loop: equal. Five spellings of a group named 0 are errors.
- **Numbers recomputed, all equal:** 877, 503, 458, 419, 45, 32 nullable, 14 searching, size 58 %, 3.6 -> 1.8 MB, 4 growers (two by 79 and 91 KB), search 49 % / 5 worse / 14 %, dense 48 % / 3 / 29 %, no-match 28 % / 6 / x2.3, match-here 1.18 / 304, +28 and +75, mismatch 1.05 / 295 / +17 / +30.
- Not checked: the 921's reasons, the 52 predicate patterns, the machine-time estimate, the `&` model (its result file was read), and any time.

## Order
F1, F2, F3, F4, F6, F7, F10 are text in the design; F5, F8, F9 can ride with them. No finding stops U4a (without the pad), U4b or U4c. U4d waits for the owner's answer to a corrected question 2.

## Rulings (main, 2026-12-24)

- F1 ACCEPTED, and not as text only: lane capdesign2 builds the split in the scratch trial (search and find-all from the DFA, match-here as today where the VM needs no resume stack), measures size and counts, and writes it as the design's proposal if the numbers hold. One place decides the engine of each entry; no second selection beside today's.
- F2, F3, F4, F6, F7, F10 FIX-NOW; F5, F8, F9 with them.
- Public deny flag: yes if any entry can get slower (D195, memory "flag follows caller effect"); it joins the axes. The old match-split exclusion stays dropped (34 cells right). The two utf8 patterns that grow by 80 to 90 KB are named on the page and wait for nothing.
- F1, second ruling (main, 2026-12-24, after lane capdesign2 built and measured both): EVERY resolved non-nullable pattern is split. One rule, known at selection; it loses on no match-here cell, where the rule first ruled loses on six patterns (one x6.4) and needs a second compile attempt.
