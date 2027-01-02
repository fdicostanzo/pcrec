# walkfin: what review r458 found in the one writer, mended

Branch lane/walkfin, cut from lane/walkfix 626e5ea31 ("before" below; "main" is 786e8782c). Ruling R-1, steps 1 to 6. Evidence: `walkfin_evidence/`.

## Summary

- A walk (the DFA that tries one start at a time, written as code) with more than **48** states that end in a `switch`, or more than **256** that end in a test, writes every choice as a jump by a table. Above these numbers gcc's time runs away; with tables it takes about what main's text takes.
- This also answers F1: its three patterns are DFAs again, and the one with `&` is built.
- The limit on the size of such a DFA is **111,000 cells**, derived from the text main wrote: no DFA that main could build has more than 110,998. A cell count is now states times (byte classes + 24, at least 36).
- No pattern that main runs as a DFA leaves it, and nothing main builds is refused: 0 of 126,804 cases from the corpora and earlier sweeps (21,134 patterns, six settings), and 0 of 12,000 made-up cases that are no lists of words, of which 1,093 are DFAs of over 300,000 bytes in main.
- Matching speed is not measured yet. Job 143 asks it. Counts of instructions put the new text at or below main's in most cells; against before some shapes execute more, see "The timing job".

## Findings one by one

| finding | what was done |
|---|---|
| red test (step 1) | `split_cases.tsv` has the new record; rows below the limit keep `fb-split-term` |
| F1 | tables throughout above 48 `switch`es. The two patterns without `&` have 294,705 and 276,804 bytes of code. All three are rows of `state_code_check.py`: engine, built, answers against `re` from every start. At -O0, for gcc -O2 takes 10 to 25 s on them (main's text 17 to 40 s) |
| F3, F4, F5 | one rule, one row (`table`) of `way_forms[]`, numbers in limits.def: `PCREC_WALK_MAX_SWITCHES` 48, `PCREC_WALK_MAX_TESTS` 256. What they rest on is below |
| F2 | 111,000; below |
| F6 | CHANGELOG and limits.md 8.6: raising the two limits on bytes no longer suffices for such a DFA |
| F7 | the refusal names `--max-attempt-dfa-cells` and says that `--max-emit-code-bytes` may be next |
| F8 | `--max-lookaround-dfa-cells` has its "Raise-only" back in the help |
| F9 | `size_unit`, one function from the kind of size to its unit, for both stamps that print one. The stamps' texts did not move; the specs say when a figure counts cells |
| F10 | the sentences in limits.md, state_code.c and tests/codegen/NOTES.md |
| F11, F16 | labels and comments, with step 3 |
| F12 | `PCREC_WORDLIST_MIN_CHOICES_PERCENT` 25 in limits.def, with a row at the quarter |
| F13 | the compile-time rows run under 2 s of CPU; F3's shape is among them |
| F14 | S6140's header and the comment at `HANGS` |
| F15 | the guard in `drop-anchored` is never reached (126,846 compiles with the limit lowered to 100 and 2,000 cells) and is gone. The guard in `drop-premul` is reached and has its witness. So is the one before the unroll ladder: new witness `seq-cellunr`, new planted bug S6173 |
| F17 | noted by the review, nothing to do |
| **F18, a PLAN line for main** | which refusals a ladder row can answer is a fact of the row: a column of `fit_rungs[]` with the kinds a row answers, instead of guards in the predicates. Trigger: the next kind of size refusal. It unlocks generating limits.md 8.1¶1a's list of rows |

**What 48 and 256 rest on.** CPU seconds of gcc 15.2 / gcc 14 at -O2, the walk on `switch`es or tests, main beside it:

| shape | count | before's text | main's text |
|---|---|---|---|
| `^(?:\d{1,N}[;,])*`, `switch` | 48 | .20 / .20 | .11 / .09 |
| | 64 | .30 | .12 |
| | 75 | .37 / .45 | .13 / .12 |
| | 80 | .45 / .46 | .15 / .14 |
| | 130 | over 1 | |
| | 400 | over 30 | |
| `^(?:.{1,N}\n)*`, test | 256 | .70 / .72 | .27 / .39 |
| | 350 to 400 | over 1 | |
| | 1,000 | 9 to 11 | 2.6 to 4 |

Three times main is first reached near 75 `switch`es, one second near 130; near 350 to 400 tests one second. A walk just under both numbers (47 `switch`es and 250 tests) takes .56 to .82 s, main's .5.

**What 111,000 rests on.** `cellbound.py`: main wrote at least 164 bytes of code and a table of k labels for a state of k classes, so its two limits bound the states for each k. The largest product over all k is 110,998 cells (230 classes, limit on source bytes); where the limit on code binds it is 108,900. The largest one found by asking main is 109,004. 500 common words, 117,350 cells, stay out. The floor of 36 a state: without it, machines of few classes and 3,000 and more states, which main refused, would come in, and one of them takes gcc 37 s.

**The home state as a `switch` among tables.** gcc takes no longer for it (.30, .86, 1.38 s against .33, .86, 1.43 for 40, 90, 130 words). By counts it gains almost nothing: fewer wrong guesses by 1 to 3 %, more instructions by up to 26 %. It is an arm of job 143 and not in the writer.

**The ladder's row `walker-tables`** now matters only for a small walk beside nearly 500,000 bytes of VM code. It has witnesses and stays. Main may want to drop it.

## What moved

Against before, 589 of the 126,804 cases: 549 from `switch`es or tests to tables, 23 that quote the new limit in a stamp, the rest inside walks that had tables. All compile with -Wall -Wextra -Werror under 10 s. Against main 106,342 texts differ, as they did before this lane: main has no such writer.

- **Answers**: 376 of the moved patterns (355 walks) under AddressSanitizer: 17.0 million calls on short texts and 1.4 million on long ones, 0 differ from main, 0 from libpcre2 where it was asked (13.3 million). Of six large lists, 0 differ, but those texts hold no match; matches of large lists are covered by job 143's build, where every arm gives main's answer on every text.
- **gcc's time** (`sweepcpu.py`, CPU seconds): 45,246 patterns asked, the 44,958 of job 130 and the shapes of step 3; 8,217 of them have more jumps than main's text. All together and the slowest:

| gcc | now | main | slowest now | over 1 s, now / main |
|---|---|---|---|---|
| 15.2 | 1,053 s | 1,062 s | 9.8 s | 43 / 44 |
| 14 | 1,054 s | 1,060 s | 11.9 s | 43 / 42 |
| 16 | 1,157 s | 1,163 s | 15.5 s | 43 / 46 |

  Three patterns take over 1 s and over three times main's time, the same three for every gcc. Main runs all three on the VM: F5's `^(?:x{2,15}\n|[^\n]{1,40}\b)*` (9 to 13 s), `(*UCP)^\p{L}{1,3}$` (2.5 to 2.9 s) and `(*UCP)(?m)^\w+:\s*\w+$` (1.5 to 2.4 s), the last two under utf8.
- **Engines against main**, made-up shapes: VM to DFA 66, refused to DFA 43, VM to VM with a prefilter 8, the other way 0.
- **Pins**: the identity pins name 25faaa8b5, the last commit that moves src; the corpus pins by `regen_pins.py`, 0 lost; the cloud's shards for the new rows. abi 125 unchanged.

## The timing job

`143-walkfin-lists-gcc`, queued behind 141 and 142, not before 2027-01-03T01:05, estimate 400 s, cap 1,200 s. Rule: `walkfin_evidence/LARGE_RULE.md`, committed before any cycle. 17 patterns; arms main and now (each twice), before, and now with the home as a `switch`. Programs: /var/tmp/pcrec-pcrec/scratch/walkfin/job143d, needed until it has run, as is this worktree.

Counts already taken (`large_counts.txt`; instructions and wrong guesses, no cycles) show where a loss against before is likely:

- Lines of up to 400 bytes on long text: 13,327 instructions before, 23,578 now, 26,186 main.
- `^(?:\p{L}\d;)*` under utf8: 1.2 wrong guesses a call more than before, the same as main.
- Lists in capitals on long prose: 20,850 instructions before, 23,420 now, 23,440 main.

Made of their own letters the lists execute 14 to 24 % fewer instructions than before.

## Checks and planted bugs

Green here on the final text: `make strict`; test-core, test-cli, test-codegen, test-fallback-table, test-bool-ops, test-registry, test-assertions, test-rxtsource, test-startset, test-doc-lint. test-recursion-identity (16 of 16); `run_axes.sh` with `AXES=--engine=dfa`.

Planted bugs: new S6169 (any number of `switch`es), S6170 (any number of tests), S6171 (the home is the first state), S6172 (a table drops a write), S6173 (the unroll ladder in vain). Mended S6131, S6135, S6137, S6155, S6159 to S6161 (their anchors were stale after the rewrite), S6164 to S6168; headers of S6140 and S6157. Thirteen of them ran here and all were detected; S6140, S6157, S6164 to S6166 and S6172 are judged by the cloud run only.

## STATE AT HANDOFF

- OWED: 143-walkfin-lists-gcc, queued. Read it by LARGE_RULE.md; only `THE HOME AS A SWITCH` or `THE VM` for 488 words asks for a ruling.
- OWED: the cloud runs below; their verdicts go to main.
- Steps 2 and 3 are one commit (64d8699a9) because one rule answers both; steps 4, 5 and 6 are one commit (25faaa8b5) because they change the same sentences.

Dispatched at 5c1cf3881, which has the final code and tests (only this report follows):

```
5c1cf388168ed48f2dcea02364b014559a3d7e8f	refs/heads/cloud/main/asan/walkfin-5c1cf38
5c1cf388168ed48f2dcea02364b014559a3d7e8f	refs/heads/cloud/main/axes/walkfin-5c1cf38
5c1cf388168ed48f2dcea02364b014559a3d7e8f	refs/heads/cloud/main/mechrows/walkfin-5c1cf38.rows.S6131_S6135_S6137_S6140_S6155_S6157_S6159_S6160_S6161_S6164_S6165_S6166_S6167_S6168_S6169_S6170_S6171_S6172_S6173
5c1cf388168ed48f2dcea02364b014559a3d7e8f	refs/heads/cloud/main/recidentity/walkfin-5c1cf38
5c1cf388168ed48f2dcea02364b014559a3d7e8f	refs/heads/cloud/main/test/walkfin-5c1cf38
5c1cf388168ed48f2dcea02364b014559a3d7e8f	refs/heads/cloud/main/ubsan/walkfin-5c1cf38
```

Doubts:
1. F5's pattern takes gcc 9 to 13 s where main's VM text takes .2 s. Its 1,761 states are far under the cells limit, and neither `switch`es nor tables mend it.
2. Walks over utf8 classes, such as `(*UCP)^\w+$`, pass 256 tests and are tables of about 300 states now, 10 to 56 KB more source. Job 143 has two such patterns.
