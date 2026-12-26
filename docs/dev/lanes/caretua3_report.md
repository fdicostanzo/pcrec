# caretua3: the one-pass `^` search behind its lever (unit U-A3, 2026-12-26, opus)

## Summary

- Built as `docs/design/caret_scan_design.md` states it: a pattern with `^` on some branches takes the one-pass search under `--harness=one-pass-caret`. The lever is off: no byte of C text, header, message, exit code or listing moves over 6,767 corpus and realistic patterns, both encodings, four engine settings.
- With the lever on, 0 wrong answers against libpcre2 and no pattern refused by the lever alone.
- The owner's page repeats: every named text, match-here cell and object size is the design's to the last digit shown.
- **For the owner before U-A4: one kind of loss is not on his page.** A pattern that now searches back from the text's end (`rev-end`) has no test for its needed byte in front. On a text that is the pattern's tail over and over, without that byte, it reads the whole text:

| pattern | text, 64 KiB | today | new | times |
|---|---|---|---|---|
| `(?:(b\|c)\|^\b)*ba{1,3}.*+$` | `,a` repeated | 6,325 | 1,179,808 | 187 |
| the same | `docs/spec/tuning.md` | 1,255,504 | 491 | 0.0004 |

  The page's largest figure for "no match" is 3.4. **Cause,** checked by changing one thing (D233): K249 ruled that `rev-end` asks for no such test, for every pattern. With the test put in front, a sibling, `(?>^| )cfoo*?\z`, goes from 148 to 1.02, and its ordinary text from nearly 0 to 1.00 of today's, so the whole gain is lost. Nothing was changed. **Reach:** 5 of 290 sampled generated movers; no corpus or realistic pattern. **Why the design missed it:** plain bodies with `$`, as in its loss probe, are split today and already read from the end: `(?:^|,);[a-z]*$` costs 13 a byte before and after. The movers have a capture, `\K`, `\b` or a possessive tail that stops the split.
- **One attempt stays one attempt** (r383 F2). No corpus or realistic pattern goes from one attempt to a scan, and none of the 290 sampled generated movers. The full generated set is job 301.
- Which patterns move, by default: 84 in byte and 84 in utf8 change their scan; 26 and 27 split patterns gain one `#include` line. 53 of the design's 54 are among them. The other, `(?(DEFINE)(?<g>\Aa))x?(?&g)`, is one attempt and stays. The 31 new ones are mostly possessive and atomic groups added to the corpus since.

## Decisions

- **A row `does-not-fit` stands before `ordinary`** in the scan-choice table: the second run of a compile whose one-pass machines passed a limit. The deny of `ordinary` is a function; U-A4 replaces its answer.
- **"Can one attempt answer it?" is asked of the machine** where the tree cannot tell: the forward machine is walked from every start but the one at 0. If no accept is reached, the first run ends (`one-attempt`) and today's compile answers.
- **Messages are collected with the artifact** (`CompileRun.says`) and printed once for the one that ships. A split's parts hand theirs to the shell. A part thrown away says nothing on a moved pattern only: today's compile still prints such messages, and the output without the lever may not move here (the [COMPOUND] plan line).
- **The byte-count cells are in `one_pass_caret_check.py`,** not in `needed_level.py`'s own list as the design has it, because they need the lever. The measure is `needed_level.py`'s.
- **`--list-axes` moves,** as the design asks: the 17 `fallback` rows say what a one-pass run does there. It is the only listing that moves.
- **A sabotage row was replaced.** S5542 as first written (the landmark walk's facts without `present`) could be seen by nothing, so the bit was taken out there too. Its number now holds the walk's own needed-byte test.
- Rows re-anchored, intent unchanged: S1160, S1171, S3654, S3794, S4193, S4780, S5458, S5495, S5496, S5521, S5522. S5500 has a new plant.
- Not done, main's: the state line of [ENG-ABS-CARET] in plan.md.

## Checks run

| check | result |
|---|---|
| lever off, 6,767 patterns, byte and utf8, four settings, with `--emit-facts` and `--emit-ir` | 0 differ in all 8 arms |
| lever on, the same 8 arms | 0 refused by the lever only, 0 messages said twice |
| corpus movers against libpcre2: every start, match-here, captures, iterator | 81,652 (byte) and 81,734 (utf8) questions, 0 wrong; again without captures, 0 wrong |
| 4,000 generated patterns (my alphabet), byte and utf8 | 774,394 and 669,878 questions, 0 wrong |
| 4,000 from U-A1's generator, byte; utf8 with `--engine=dfa --no-captures` | 246,556 and 177,406 questions, 0 wrong by the lever. 6 patterns differ from libpcre2 with and without the lever. Of the 4 looked at, 3 differ where libpcre2 returns an error (-52, recursion loop) and 1 where its own start shortcut skips a match (it agrees with `PCRE2_NO_START_OPTIMIZE`) |
| the price tables (`caretua3_evidence/results/`) | the 54: 0.38 (1.21) byte, 0.38 (1.17) utf8 on ordinary text; worst text 3.00; object 1.12 (1.62) and 1.18 (2.05) |
| movers new to the corpus | ordinary text up to 1.40, `(?:a(?:c\A)?+)+`, over the page's 1.21 but inside its margin of a quarter; worst text up to 4.79, `(?:^\|,)a.*zz` on `azz` repeated: one match over the whole text, whose figure is 8.9 |
| compile cost | the design's patterns 1.44 (5.51) byte, 1.40 (4.64) utf8. The utf8 firewall rule 5.83, page 5.4: both its artifacts are built, then the one-pass one ships |
| `one_pass_caret_check.py`, new, section (g) of `run_fallback_table.sh` | 269 of 269 in the suite |
| S5535 to S5553, planted one at a time | 19 of 19 red; the unplanted tree green |
| `make strict`, `test-core`, `test-registry`, `test-cli`, `test-spec` | green |
| sabotage anchors, reach arms, cloud population, `harness_levers_check`, lever fence, CLAUDE.md sizes | green |
| allocation failures: new witness W14 (a held one-pass search) | green, single and sustained; 173 of its 200 trials fall in the kit's window ask, which reads "internal error" (K222) |

Not finished here: `test-compound` and `test-alloc` ran into my two-minute bound with no failure printed. Both are in job 299.

## State at handoff

Built, committed, not merged; base 93e620360 (lane/caretua1), which lands first. No ruling was filed. lane/landk262's file is untouched.

Owed, in the box queue, all of them over the final code:

| job | what | read |
|---|---|---|
| `299-caretua3-suites` | 19 suites, `test-codegen`, `test-compound` and `test-alloc` among them | 19 `SUITE GREEN` lines |
| `300-caretua3-loss` | the design's loss probe, 540 and 180 generated patterns, both encodings | `caretua3_evidence/results/loss_*.txt` in this worktree beside `caretdesign3_evidence/results/`: page's largest 8.87, 7.59, 3.16, 3.35 (byte), 5.62, 5.10, 2.96, 3.19 (utf8) |
| `301-caretua3-genprice` | the price of every generated mover, both encodings: patterns gone from one attempt to a scan, and the reach of the loss above | `/var/tmp/pcrec-pcrec/scratch/caretua3/qo.*.tsv`, columns 2 to 4 |

Main's: the cloud suites (`make test`, axes, the sabotage rows in their own suite).
