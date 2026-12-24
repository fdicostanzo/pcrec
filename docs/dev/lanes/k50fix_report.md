# k50fix: review r319's fixes to the hot-loop encoding check (2026-12-23)

Lane k50fix (opus), branch `lane/k50harvest`, main merged in at c45a35f5a. Review:
`docs/dev/reviews/2026-12-23-r319-k50-code.md`. No compiler change.

## Summary

- Every plant of the review's table is red, with the count it moves (table below). The unplanted compiler is green over the
  whole corpus: 4,988 patterns, 4,381 of them compared, every bar 0.
- **F5: the start gate does NOT need utf8 to give up memchr on `$|a` and `$|\n`.** It is a small speed fault in the
  compiler, for main to file. The two patterns are exempt by name, the PASS line says so, and the check fails when either
  stops showing exactly those stamps.
- F12: a full §8.5 sweep read 73 blocks "cc-skipped", not 0. All 73 ask the caller for a callout function or a variable, so
  this driver cannot link them. They are now recognised by the artifact's own `CALLOUTS`/`NVARS` define and counted; any
  other refusal by gcc fails, with gcc's error line.
- F14: the plant tried is NOT seen by the compound suite's checks (below).
- Size: `run_encoding_checks.sh` 757 lines to 692; `enc_hot_loop.py` 691 to 742; `manifests/k51_giveup_divergers.txt`
  deleted. The section takes 50 s at 3 workers, slice included.

## What was fixed

| finding | change |
|---|---|
| F1 | a failed extraction raises, and the pool is an executor: an unbalanced artifact ends with rc 1 and its EXTRACT-FAIL text, a killed worker with rc 1. The caller also sets a limit of 1,800 s |
| F2 | the round-up is removed only right after a move of the same variable |
| F3 | the no-handoff retry excuses only byte `none` with utf8 not `none`, and only lines some byte artifact emits |
| F4 | gate pairs are judged both ways: a line only byte has must be one some utf8 artifact emits, and the stamps must agree |
| F5 | `GATE_LOSES_MEMCHR`: two patterns by name, for one exact set of stamps |
| F6 | the retry region is the advance's own statements; the rest of the block is compared |
| F7 | a guard is exactly the boundary test; the dropped wrapper and bind check may hold listed lines only |
| F8 | wider alphabet: `emitted` under byte with `dominated` under utf8 is a fault unless the scan differs. PASS names the 607 patterns and 34 compounds as NOT compared |
| F9 | without libpcre2 a SKIP line counts the unjudged pairs; with it, an unjudged pair fails |
| F10 | class ranges with an escaped end are read; two witnesses are in the check's own list |
| F11 | rows S5269-S5276; S5230 now moves only a number the machine does not own |
| F12 | above |
| F13 | CHK3 deleted |
| F15 | K51 and K52 entries corrected; the K51 manifest and its excuse code deleted; `ENC_PROCS` defaults to `PROCS` and refuses 0; the floors' "Measured" line is this branch's |

In F8 the review expected one exempt pattern, `[^@]+@x`. It needs no name: its utf8 scan is the landmark walk, which
answers presence itself, so the rule says "by the same scan".

### F5, the evidence

Under utf8 the prefilter wants one state to be both the start and the loop state. The gate splits them, and the two differ
only in the `$` view's target on a next byte of the continuation class. That view is entered only at the end of the subject
or before `\n`, so the cell is never read. `\z|a` has no such view and keeps memchr under utf8; `$|b`, `(?:$|a)`, `$|ab` and
`a|$` lose it as `$|a` does.

- Run: the shipped utf8 artifact against the same text with byte's memchr skip put in. All subjects up to 6 bytes over
  {a, b, \n, C3, A9, 80, FF}, every start: 937,924 calls for each pattern, **0 differences**.
- Against libpcre2 on the 256,138 well-formed calls: 0 differences. On ill-formed subjects libpcre2 was run in its
  MATCH_INVALID_UTF mode, which is not the contract pcrec's default follows and differs from the shipped artifact too, so
  it says nothing about the skip there.
- Cost, one unpinned run on a busy box: 16 MB of `b`, `$|a`: about 3.4 ms shipped, 0.4 ms with memchr.
- Defect class: a state distinction that no input can observe defeats a selection that asks for one state.

### F14

Plant: on patterns that can match empty, utf8 gets an extra never-true test (the review's rule plant 10). I confirmed that
the planted harness build emits it under utf8 and not under byte on `^\s+|\s+$`; I did not count how many compounds carry it.
The compound suite's shell checks (32 passed), G2 (`check_split_diff.py`) and `check_admitted.py` all
end with rc 0. G2 compares answers, so a decision that costs time and changes no answer is not its to see. `check_entries.py`
was stopped after 11 minutes without a result, so nothing is said about it. The 34 compounds therefore have no check on
encoding decisions in their text.

## Checks run

The check over the whole corpus, one planted compiler at a time. Unplanted: STRICT_BAD 0, GATE_BAD 0, FAULT 0.

| plant of the review's table | STRICT_BAD | GATE_BAD | FAULT |
|---|---:|---:|---:|
| round-up on every VM attempt | 2130 | 241 | 0 |
| utf8 declines the handoff where it has no rates | 467 | 0 | 0 |
| utf8 drops scan edges on patterns that can match empty | 0 | 121 | 0 |
| utf8 drops its pre-check on patterns with a dot | 0 | 0 | 36 |
| utf8 drops the retry's start-set skip | 401 | 0 | 0 |
| a whole-subject loop in the search wrapper | 2283 | 569 | 0 |

The critics' other plants: 3 (706 strict), 4 (28 gate), 7 (49 gate) and 12 (189 gate) are red. **Plant 5 still PASSES**: it
changes the text of wider-alphabet patterns, which by F8's ruling is not compared.

| row | what is red |
|---|---|
| S5221, S5222, S5223 | 3289 strict, 591 gate; 258 faults (the end-window stamp); 889 strict, 4 gate, 31 faults |
| S5224, S5225, S5226 | 1436 strict, 14 gate, 58 faults; 955 strict, 22 gate; 568 gate (vocabulary) |
| S5227, S5228, S5229 | 3271 gate (libpcre2: cannot match empty); 0 patterns compared (the floor); 4988 faults (digest), 810 strict, 30 gate |
| S5230 | 94 gate, every one by the number rule and by no other |
| S5269 (F2), S5270 (F3) | 2130 strict, 241 gate; 467 strict |
| S5271 (F4, lines), S5272 (F4, stamps) | 567 gate, "no utf8 artifact emits"; 121 gate, "the stamps differ" |
| S5273 (F6), S5274 (F7, guard) | 401 strict; 49 gate, and the region reads vacant |
| S5275 (F7, wrapper), S5276 (F8) | 2283 strict, 569 gate; 18 faults |

These are direct runs of the comparison on each row's compiler or edited script, not runs of the mech driver. The plants and
the compiler rows ran on the script as it stood before the last F10 edit, which changes only how a class range with an
escaped end is read; S5228, S5229 and the green section run used the final script.

- F10: with the range rule switched off, both witnesses turn the check red.
- F9: with the library's name broken, the script prints ORACLE=0 and one unjudged pair. The shell's SKIP line was not run.
- `ENC_PROCS=0`: FAIL, at once. An unbalanced artifact and a killed worker: rc 1 each.
- The section with its default slice: 13 passed, 0 failed. The full §8.5 sweep (6,165 blocks, 0 divergences, 14 passed) ran
  BEFORE the F12 edit: the new refusal rule has run on the 250-block slice only, where nothing is refused.
- `make strict`, test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, test-cloud-population, the sabotage
  anchor check and the reach-arm lint: rc 0.
- Not run here: `make test-codegen`. It fell in the owner's hours; the cloud `test` run covers it.

## STATE AT HANDOFF

- Built and committed on `lane/k50harvest`; not landed. `k50fix_rulings.md` is empty, so no ruling was applied from it.
- Cloud `test` and `mechrows` (S5221-S5230, S5269-S5276) are dispatched as the last act and NOT read.
- Owed by main: read both cloud runs; file the `$|a` speed fault; run the full §8.5 sweep once with the F12 rule (the
  battery's `test` stage does it); regenerate the shard table at landing if main's rows moved; close the plan row
  [K50-DD12AI-MANIFEST].
- When the compiler fault is fixed, the check turns red on the two names: delete `GATE_LOSES_MEMCHR` and `MEMCHR_LOST` then.
- The box: for some minutes the sweep and the plant runs together used about 5 busy processes, over the brief's limit of 3.
