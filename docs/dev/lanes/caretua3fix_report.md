# Lane caretua3fix: the repairs of review r385 on the one-pass `^` search

Branch `lane/caretua3fix`, off `lane/caretua3` 9269d1c88. 2026-12-26. Everything is behind `--harness=one-pass-caret`, off.

## Summary

- **Page figures that got worse than the owner saw: one.** The largest code growth of a short pattern in utf8 is 2.68 times (page: 2.6). One of the page's 54 patterns, `^x|\n(?m:^)a$`, which the page does not name, costs 0.36 on ordinary text, was 0.00. Every other figure of the page holds or is better; the typical ordinary-text figure is 0.36 (page: 0.4; measured 0.38 before).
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
- **F5.** The owner's page has a dated block. The review's 270 hand-made patterns were priced again: ordinary text 2.1, 2.1, 1.8 and 1.6 times at worst; two utf8 patterns pass the no-match limit (4.16 and 4.00 against 3.99), a third no longer does. The 4.16 rises to 4.29 at 1 MiB and levels.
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
- **Stop rule: not met.** The page promises 0.4 for the typical pattern of the 54; it is 0.36.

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

## State at handoff

- Rulings file: header only, no entry to apply.
- OWED, queued: `caretua3fix-suites` (19 suites on this tree; `scripts/boxqueue state caretua3fix-suites`; logs in `/var/tmp/pcrec-pcrec/scratch/caretua3fix/suites/`). Do not change this worktree before it ends.
- OWED, main's: one cloud `mechrows` run of S5535 to S5560 at the final sha.
- Jobs 299 and 301 test lane/caretua3 as it was before these repairs.
- Not merged. The plan row, the journal and the owner's list are main's.
