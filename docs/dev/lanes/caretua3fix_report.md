# Lane caretua3fix: the repairs of review r385 on the one-pass `^` search

Branch `lane/caretua3fix`, off `lane/caretua3` 9269d1c88. 2026-12-26. Everything is behind `--harness=one-pass-caret`, off.

## Summary

- **Page figures that got worse than the owner saw: one.** The largest code growth of a short pattern in utf8 is 2.68 times (page: 2.6). Every other figure of the page holds or is better; the typical ordinary-text figure is 0.35 (page: 0.4; measured 0.38 before). (`^x|\n(?m:^)a$` cost 0.36 at 200fdb514; "Last repairs" brought it back to 0.00.)
- **F1.** `rev-end` is declined for a moved pattern that states a needed byte or run: one conjunct in the row's predicate (`rev_end_drops_test`, src/gen/emit_dfa.c). The forward search runs, with today's test in front.

  | pattern | its tail repeated, 4 / 64 KiB: before | now | ordinary text (tuning.md / dfa.c): before | now |
  |---|---|---|---|---|
  | `(?:^\|\s)#(\w+)$` | 90 / 125 | 1.00 / 1.00 | 0.00 / 0.00 | 0.02 / 0.01 |
  | `(\A\|\s)@(\w+)\z` | 105 / 146 | 1.00 / 1.00 | 0.00 / 0.03 | 0.01 / 1.00 |
  | `(?:^\|;)\s*(\w+)=(\w*)$` | 91 / 125 | 1.00 / 1.00 | 0.00 / 0.00 | 0.35 / 0.38 |
  | `(?:^\|\s)TODO:\s*(.*)$` | 52 / 73 | 1.00 / 1.00 | 0.02 / 0.03 | 1.00 / 1.00 |
  | `(^\|,)"[^"]*$` | 46 / 62 | 1.00 / 1.00 | 0.00 / 0.03 | 0.13 / 0.05 |
  | `(?s)(?:^\|\n)BEGIN(.*)$` | 45 / 62 | 1.00 / 1.00 | 48 / 46 | 1.00 / 1.00 |
  | `(^\|\s)ERR(?:\w+\s)*=\z`, one match | 37 / 70 | 1.22 / 1.03 | 0.00 / 0.01 | 0.03 / 1.00 |
  | `(?:(b\|c)\|^\b)*ba{1,3}.*+$` | 131 / 187 | 1.00 / 1.00 | 0.00 / 0.00 | 0.10 / 0.06 |
  | `(?>^\| )cfoo*?\z` | 104 / 145 | 1.00 / 1.00 | 0.00 / 0.00 | 1.00 / 1.00 |

  Where it says 1.00 on ordinary text, today's test already answers most of the call. A pattern without a needed byte still reads from the end.
- **F2.** The check compares each line the compiler says, in order, and the size it states with the shipped artifact's size.
- **F3, stamp sentence, S5551's text:** done.
- **F4.** `clsctx` by `present` is dropped: no witness needs it. The unroll-rescue landing, the match-here machine's early end and `nfa.prime` have a witness and a row each. The memo key has a stated reason (Decisions).
- **F5.** The owner's page has a dated block. The review's 270 hand-made patterns were priced again: ordinary text 2.1, 2.1, 1.8 and 1.6 times at worst; the two utf8 patterns filed as over the no-match limit (4.16 and 4.00) and the 1.8 are calls that give up, today too ("Last repairs", F2).
- **F6.** Checked with libpcre2 10.46: default and NO_START_OPTIMIZE miss the match, NO_AUTO_POSSESS finds it, python agrees with pcrec. Row U32. The generated run gave a second witness, ` \d+(a)?+(?!b)` on ` 12ab`, added there.
- **K249** has the probe cure as a candidate, with what is unmeasured.
- **Job 300** (committed in `caretua3_evidence/results/loss_*`): four runs, 0 different answers, no cell unread, every figure of the page repeated to the last digit (byte 8.87, 7.49, 3.16, 3.35 for one, long, short, no match; utf8 5.62, 5.10, 2.96, 3.19), no loss that grows with the length. The same probe on this branch gives the same eight figures; 168 of its 1,440 patterns, which had moved by their `REQ_RUN` stamp only, are today's bytes again.

## Decisions

- **The conjunct reads the `front` cell of the scan table,** not the lever: it is about moved patterns because only they have the cell. `--list-axes` describes the row with it, so that listing's text moves; no artifact does.
- **`clsctx`: dropped, and why it is safe.** It turns on the bound for an accept that varies with the next byte. Forward, only the byte before a position is asked for `present`; the reverse machine's varying accept is in the by-class table. What moves is where an accept is noted (`-bounded` start scans become plain). Price, both ways: over the loss probe's 1,440 patterns 31 are worse by over 2 % (largest `(?:^|x)[a-z]+[0-9]`, 3.37 to 3.87) and 125 better (largest `(?:^|foo)\w+@\w+`, 3.75 to 2.87). Cause of the losses, read from the object code: the C statements a byte runs are the same; gcc loads two table addresses inside each of the two loops (reverse loop 14 instructions, was 12) that it kept in registers. The compilers compared differ in this one condition for those patterns.
- **The memo key's `present` has no witness, and cannot have one:** a compile holds machines with the row or without it, never both, and the memo is freed when a one-pass run ends. The member states the key's meaning.
- **S5548 had lost its witness** to the `rev-end` decline (its pattern needs a `b`, so the part no longer moves). The pattern now ends in `[bc]`; the row is red again. All of S5535 to S5560 were planted by hand in a copy; each is red.
- **Prices in the check are counts of basic blocks and bytes read,** at most 1.25 times today's plus 60, since CI has no instruction counter. The instruction figures are in the evidence.
- **Not a wrong answer:** the price run marks `(?<=key=)[a-z]+[^#]*d(?:$|^)` in utf8 DIFFERENT, as every earlier run of the design did: today's VM gives up on the 8 KiB text and the new search answers.
- **Stop rule: not met.** The page promises 0.4 for the typical pattern of the 54; it is 0.35.

## Checks run

| check | result |
|---|---|
| lever off, 6,767 corpus and realistic patterns, byte and utf8, default (with the facts and IR listings), `--no-captures`, `--engine=dfa`, `--engine=vm` | 0 artifacts differ, 0 bad under the lever |
| answers against libpcre2, 3,260 generated patterns (260 of the `rev-end` shapes), 40 texts each | byte 1,687,590 questions, utf8 1,688,330; 0 wrong; one pattern where libpcre2 is wrong (U32) |
| answers, corpus movers, three settings, both encodings, 60 texts each | 487,164 questions, 0 wrong |
| answers, the 281 generated artifacts `clsctx` moved | 228,706 questions, 0 wrong |
| `one_pass_caret_check.py` | 30 shapes, 27 patterns, 93 texts, 9 prices, 5 levels, green |
| sabotage S5535 to S5560, planted by hand | 26 of 26 red |
| strict, core, registry, cli, spec, spec-history, plan-lint, claudemd-size, doc-lint; anchors, reach arms, cloud population, summary lint | green |

## Last repairs (r386)

Lane caretua3end, 2026-12-26, on the same branch. Still off. Evidence: `caretua3end_evidence/`.

- **The red of cloud test shard 3 (`test-compound`, B1): the CHECK was wrong, not the code, and its message named the wrong thing.** No part with an unstated field was accepted. The self-check crashed (exit 139). `compound_drive selfcheck` copied the split row's admission list into a buffer of eight and left the row's own count standing. U-A3 made the list nine long (`A1h`), so the row check read one entry past the copy. `check_parts.py` reported any nonzero exit as "a part with an unstated field was accepted".
  Repaired: the copy is as long as the list; the message gives the wrong verdicts, or says the driver itself failed. Siblings: no other test copies a table of the compiler into a buffer of fixed length (grep of `memcpy` and of `< N ? .. : N` over tests/). Every line of the self-check holds, and `check_parts.py` whole: 438,462 cells, 0 failures. test-core and test-registry, which hold the other table checks, are green.
- **F1, and one step beyond its ruling.** The ruled conjunct, "the compile is not a part's", was built and measured first. It brings `^x|\n(?m:^)a$` back to 0.00, and it brings back the loss r385 F1 closed, for a split whose WHOLE pattern needs a byte:

  | pattern, on 64 KiB of | at 200fdb514 | "not a part's" | as delivered |
  |---|---|---|---|
  | `^x\|\n(?m:^)a$`, `a` / ordinary text | 0.35 / 0.36 | 0.00 / 0.00 | 0.00 / 0.00 |
  | `^\d+\|(?:\n(?m:^)\|\s)@.*$`, `a ` | 1.17 | 0.29 | 0.29 |
  | `^#x\|\n(?m:^)#\w+$`, `a` | 1.00 | 136 | 1.00 |
  | `^#\d\|(?:(?m:^)\|,)#\w+$`, `a` | 1.00 | 125 | 1.00 |
  | `^\d+@\|(?:\n(?m:^)\|\s)@.*$`, `a ` | 1.00 | 73 | 1.00 |

  Cause: today's search of the last three tests for the `#` or `@` once and stops; the split's part walks back from the end with no test. What is lost is the whole pattern's test, so the whole pattern is asked: the walk hands its answer to the part (`PcrecEmitIn.whole_needs`, read by `rev_end_drops_test`). Where the whole pattern states no needed byte or run, the case r386 found, a part is never declined. Main may still want the ruled form: it is one line.
  Price of the repair on 300 generated patterns of the shape, four texts each: 192 of 1,200 cells change, 154 cheaper, 38 dearer than at 200fdb514 (at most 0.76 of today's: the part reads back at 13 a byte where the forward scan read 7). Largest against today 2.29 byte, 3.08 utf8, both unchanged by the repair, both one match over the whole text.
- **F1's answers:** the review's 260 patterns, byte and utf8, and 400 more in each encoding (a third with a byte the whole pattern needs), four option sets each: 0 wrong of 2,033,692 questions. Corpus movers: 108,684 questions, 0 wrong.
- **Cases and rows:** two shapes, nine texts and one price in `one_pass_caret_check.py`. S5561 (the part asked for itself: the review's loss) and S5562 (a part never declined: the 136) are red, and so are S5554 to S5556, run in the matrix at 4c5196d2c: 5 rows, 0 undetected. S3654, S5555 and S5556 were re-anchored.
- **F2.** `two_drv.c` prints the code a find-all ends on, and `handmade.py` files such a call as `gave-up`. Both utf8 patterns: -3 today and with the lever. **The same is true of a row the review did not name:** the page's `(?:^|\b)(#(?:[^"\\]|\\.)*\d)(?!\w)`, 1.8 on the tuning guide; it left the page's table. Of the 270 patterns 14 give up somewhere, each of them today too, with the same code. True no-match maxima: 3.28 byte, 1.77 utf8. No search named in the page's own table gives up.
- **F3.** Line added. Cause of 3.34 against 1.68 in byte: the utf8 machine has no skip for the state inside the quotes, forward or back; its one skip is for another state, entered once and never used (counted). With the byte artifact's skips taken out by hand: 3.29.
- **F4** stands under K249. The other two patterns were traced: `drop-prefilter` and `drop-handoff`.
- **The page's 54 patterns on the final tree** (53 move in byte, 52 of 53 in utf8), median (largest); of the 84 priced in each encoding only `^x|\n(?m:^)a$` differs from 200fdb514:

  | times today's | page, byte | final, byte | page, utf8 | final, utf8 |
  |---|---|---|---|---|
  | ordinary text | 0.38 (1.21) | 0.35 (1.21) | 0.38 (1.16) | 0.35 (1.17) |
  | worst text, 256 KiB | 1.27 (3.00) | 1.24 (3.00) | 1.23 (3.00) | 1.22 (3.00) |
  | object size | 1.12 (1.62) | 1.12 (1.60) | 1.22 (2.05) | 1.21 (2.05) |
  | match-here | 0.06 (1.00) | 0.06 (1.00) | 0.07 (1.00) | 0.07 (1.00) |

- **Lever off:** 6,767 patterns, both encodings, default (with the facts and IR listings), `--no-captures`, `--engine=dfa`, `--engine=vm`: 0 artifacts differ from the tree before the unit, 0 bad under the lever.
- **Green on this tree:** strict, core, registry, cli, plan-lint, claudemd-size, doc-lint, spec-history, anchors, reach arms, cloud population. **Not yet run whole on this tree: test-compound and test-codegen** (a trial of `run_codegen_tests.sh` alone hit my 100 s limit, no failure up to there). They are first in the queued job.

## State at handoff

- Rulings file: header only, no entry to apply.
- OWED, queued: `caretua3end-suites` (the 19 suites and test-fallback-table on the final tip, test-compound and test-codegen first; `scripts/boxqueue state caretua3end-suites`; logs in `/var/tmp/pcrec-pcrec/scratch/caretua3end/suites/`). Do not change this worktree before it ends.
- OWED, main's: one cloud `mechrows` run of S5535 to S5562 and S3654 at the final sha, and the cloud test kind again (shard 3's red).
- Jobs 299 and 301 test lane/caretua3 as it was before these repairs.
- Not merged. The plan row, the journal and the owner's list are main's.
