# Lane sumfresh (2026-12-22): four drifted summary pages refreshed

## Summary
captures_tdfa, checkers_lookaround, pred_mapping and search_kit re-read against their sources at bbe2319ef,
corrected, and re-stamped `verified:`. `summary_lint.py` and `--drift` are clean. No build, no source edit.

## Page by page
- captures_tdfa.md: U7 has its build go (D222), still not started. Nothing else moved.
- checkers_lookaround.md: U7 rewritten (D222, D214, D217, D218, D219, census figures; U7a waits on lane
  subsetwide). Corrected a wrong sentence: it said `--memfn=no-pres-ctx` restores both flip losses; that is unit 4's
  off switch, and the [FLIP-LOSSES] row gives `-fno-long-lookaround-dfa` for the two losses. The settled "Landed
  2026-12-22" paragraph is removed; the search-choice state moved to search_kit.md.
- pred_mapping.md: U7 has the build go; its first writer is the optional package (D214), no longer "the predicate
  front end and [POSTFACT]"; D217 and the unanswered M-23 point 1, M-24, M-26.
- search_kit.md: unit 4 landed (LC-2); D221 build go with its order and stop rule, R-58, KEEP waiting on the K195
  fix, D220 / D186 add. 4 accepted losses, language tables (D215, D223). Trimmed to fit the 4 KB cap (jitloss
  counts, landed K187 delivery, R-56, R-57).

## Checks run
- `scripts/summary_lint.py`: 222 passed, 0 failed; `--drift`: 0 drifted, 0 expired, 0 red.
- `make -s` test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, side by side: all rc=0.

Seen outside this lane's scope, not edited:
- docs/design/checkers/CLAUDE.md still says of span_row.md "census run, STOP: U7a waits for [DFA-WIDE-STATES]";
  span_row.md itself says the study reported and the go is D222.
- docs/summary/FRESH.md, entry 2026-12-20 20:30, still says unit 4's merge waits for a timing verdict; it landed
  (c4a8b0d5d). It expires by the 21-day rule, not before.

## STATE AT HANDOFF
Complete; nothing owed. Branch lane/sumfresh1222 (the brief named lane/sumfresh). Rulings file
sumfresh1222_rulings.md: no entry applied (empty). The older docs/dev/lanes/sumfresh_report.md is an earlier lane's
and is untouched.
