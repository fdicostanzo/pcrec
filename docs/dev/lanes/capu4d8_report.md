# capu4d8: the FIX-NOW findings of review r443
Branch lane/capu4d4, on 042413813. The fixes are b91beb222; this report follows it. Comments, spec words and tests only.

## Summary
- F1, F3, F4, F5, F6, F7, F8, F9 and F11 are applied. No emitted byte moves, and no listing either.
- F1 is the one to tell the owner: the sentences now say what the window search does there and claim no speed.

## Fixes
| finding | change |
|---|---|
| F1 | tuning.md 2.63 paragraph 2a and `cc_narrow`'s comment: the search has no byte to look for, so it tests positions one by one or skips by a table; the forward scan is kept in both cases |
| F3 | facts_listing.md 4.5 paragraph 2: the landmark walk may ask, where its own earlier conditions hold |
| F4 | the `narrow-place` row description in lmwalk.c, and the comments in internal.h, known.h and known.c (`pcrec_wide_groups`): "where the window search would take the pattern" (the row description says "did not decline at its row") |
| F5 | match_api.md 6.3.4 paragraph 2 and tuning.md 2.43 paragraph 3d: the next search that applies, which may be the landmark walk |
| F6 | tuning.md 2.63 paragraph 4: a never-matching pattern is no split, so past a byte limit its refusal carries its own figure |
| F7 | split_check.py `text_of`: a refused twin with both searches denied is a FAIL |
| F8 | split_cases.tsv: the two rows that are on neither side of the edge are now the arms `end-at-k` and `width-limit`, with one comment line |
| F9 | run_split.sh: the SKIP line says the edge of the kept scan is not checked |
| F11 | S6024 reach probes `[abc][cde]` for `"cover"` too |

## Checked
At b91beb222 on the box.

| check | result |
|---|---|
| premise: `run_split.sh` before the first edit | 7 passed, 0 failed |
| `make`, `make strict` | clean |
| sweep, `capu4d7_evidence/movers.py` with 042413813 as the old build | 8,066 distinct patterns, 8 option sets (`--emit-facts` among them): 0 movers in text, message and exit code |
| `run_split.sh` | 7 passed, 0 failed; 64 cases in 25 arms |
| `run_landmark_walk.sh`, test-registry, test-doc-lint, test-spec-history, test-plan-lint, test-claudemd-size, sabotage anchors | green |
| S6020, S6021, S6022, S6023, S6024 | each DETECTED |
| S6024 reach (`REACH_ONLY=1`) | reached, 2 of 2 |
| F11: the new probe by hand | clean build `"cover"`; with S6024 applied `"unanchored"`, so the probe fails there |
| F7: plant (an unknown option added to the twin's deny list) | run_split.sh rc=1, 16 FAIL lines, "the twin with both searches denied is refused" |

The F9 line was not run without libpcre2 (`bash -n` only). F6's figures are the review's; they need the critic's lowered-limit link and were not run again.
`summary_lint.py --drift` names search_kit.md, drifted by main's own change to the kit's requests, as capu4d7 reported.

## STATE AT HANDOFF
- Rulings applied: none; capu4d8_rulings.md is empty.
- OWED: none
- Nothing merged, no cloud run dispatched.
