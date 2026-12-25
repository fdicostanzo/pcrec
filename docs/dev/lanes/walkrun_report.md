# walkrun: the landmark walk and the needed run (K249's third open item; 2026-12-25, opus)

STATE: stopped, for a ruling. Branch `lane/walkrun`. Evidence: `docs/dev/lanes/walkrun_evidence/`. All prices are instructions of one find-all against main, on 65,536-byte texts unless another size is named; no timing.

## Summary

- **Done:** the growth check in `run_landmark_walk.sh` section 3 counts blocks instead of time (e446dd3cc).
- **Not done: the run test. No source file is changed.** The one-place fix works, and breaks the brief's 5 % line on dense matches (worst 1.11) and on prose (1.13). Curing that needs a change in the kit, which is main's to file.
- The one place is `req_walk_set`'s use in `req_pres_spans` (src/gen/emit_dfa.c), not `req_proving_scan`: the run is left out of what the walk's test may look for. That was a decision of lane needbyte2 (tuning.md §2.54¶1), and sabotage S5360 plants exactly this fix.
- With the run stated there, 97 of 11,882 corpus compiles move, all of them walks: 89 change what they test, 6 go from `dominated` to `emitted`, 2 from `untestable` to `emitted`. `a+xyz` on `a`+landmark texts without the run: 1,661,275 to 885,114.

### The forms priced (97 movers and 5 patterns of the feature's kind; `prices.txt`)

v1 is a real build (`run_stated.patch`); the others are its text and main's joined by `splice.py`, and no compiler emits them yet.

| form | dense matches: median, worst | prose: worst | worst of all, from 1 KiB up | losses above 1.5, of 24,486 cells | gains above 1.5 |
|---|---|---|---|---|---|
| v1: the run in place of the byte | 1.03, 1.11 | 1.13 | 363 | 2,120 | 1,596 |
| v3: the byte, then the run | 1.03, 1.10 | 1.10 | 71 | 321 | 1,549 |
| **v12: v3, the run search stops after a set number of false candidates, and is out of line** | **0.98, 1.07** | 1.14 | **1.80** | 37 | 1,370 |

### Each loss and its cause (D233)

1. **The byte's test is gone (v1; up to 363).** `[a-z]+@x` on `@` repeated has no `x`; one `memchr` said so at 0.1 a byte. The kit does not lead with a byte that the run already holds. Changing one thing, the byte asked first (v3), ends it.
2. **The run search is dear where its scan byte is dense and is not the landmark (v3; up to 71).** `(?<=q)@(?:a|b)*z`: the walk looks for `z`, the run's search for `@`. On `b` for a 32nd of the text, a landmark, then `@` repeated: 33,405 to 2,378,597, 36 a byte. Stopping the search after as many false candidates as the walk has paid for ends it: that text's worst over all patterns is 1.36 (v10). **The same loss is on main today without the walk**: the ordinary search asks the run first, at 2,351,555 on this text. Where the scan byte IS the landmark, each false candidate is a landmark the walk would pay for, and no stop is needed.
3. **Dense matches and words (v1, v3; 21 of 92 movers over 5 %).** The test is not reached there. The loss is its presence: the run search is `static inline`, and inside the search body it costs each call. The same text with it out of line (v11, one thing changed): median 0.97, worst 1.02, below main.
4. **Prose, 1.10 to 1.15:** `[ab]{2,}(?:\B|)-`, a `dominated` pattern that gains a test its text then passes; the stop does not change it. At 1 KiB of prose the same pattern reads 1.55 (1,763 to 2,734). In v3 also `[^@]+@x` (1.09), which is cause 3 (1.02 out of line).
5. **Left in v12:** `[a-z]+@[^;]*xyz`, 1.80 on one landmark and `z` repeated, where the search spends its allowance; a run that stands only at the end, up to 1.61. Of the 97, 0 are over 5 % on words, and at most 4 on dense matches.

### What main has to rule

**My recommendation: file two kit requests, then build v12.** (a) A presence search that takes an allowance of false candidates and answers "not known" when it is spent; (b) the run search out of line where the site says it is rarely reached. The byte asked ahead of the run it is part of needs either a kit answer too, or a second presence site on pcrec's side; I did not settle which.
(b) alone may also give back what K249's first step cost on dense matches; not measured.
The other choice is v3 as it stands, with the ordinary search's own worst case (71 times on such a text) and up to 1.10 on dense matches. It still needs the byte ahead of the run. v1 needs nothing else and I advise against it.
The allowance tried is (bytes walked + 8 for each landmark) / 8: a first guess, to be derived or measured, not adopted.

## Decisions

- Source put back to main's; `run_stated.patch` keeps the fix. S5461 to S5463 are unused; abi, FILEPIN, the spec, the changelog and the search_kit summary are untouched.
- Section 3 counts the basic blocks entered (gcc's own coverage callback, as `needed_level.py` does), at 2,000 and 8,000 landmarks, with the x8 line as before. Guarded 28,052 to 112,052; guard cut out 12,056,005 to 192,224,005 (x16). Two runs gave the same digits. A build without the instrumentation is a failure, never a pass. `memchr`'s own bytes are not in the count, and the comment says so.
- Tried and dropped: a run search that resumes each time the walk has paid twice as much (v6, v7). Bounded too, but it costs ordinary text (prose up to 2.07).

## Checks run

- `run_landmark_walk.sh`: 87 passed, 0 failed, twice. S1827: DETECTED (2 fail, 85 pass). S4909: OWED, still running after 12 minutes (its suite, sizeterm, reads nothing this lane changed); verdict in /var/tmp/pcrec-pcrec/scratch/walkrun/mech.log, last line `== mech run COMPLETE`.
- Every priced form gives main's match counts on every text (102 patterns). Answers against libpcre2: not run, since nothing is built.
- Not run, for the same reason: strict, the test-* sections, the identity gate, asan and ubsan, `emit_sweep.py` (movers are from needbyte2's `moved.py`), n against 4n on the movers.

## State at handoff

- Rulings file: empty at the last reading. K249 records the finding; its item stays open.
- The section 3 change stands alone and can land now. It is one test file and one sabotage comment.
- The `^` design's interim rule (review r368 F4) has to stay until this is ruled.
