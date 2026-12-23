# tests/bool_ops_d27/ — module `bool-ops`, the spec-first cases (D27)

`make test-bool-ops-d27`. Written from `docs/spec/pattern_language.md` §7.13 by an author who read neither `src/` nor `tests/` (lane andd27,
2026-12-23; its report: `docs/dev/reviews/2026-12-23-r309-bool7d-code/andd27_REPORT.md`). `tests/bool_ops/` is the module's own suite.

## Files

- `cases.tsv` — pattern, options, mode, subject, expected, the sentence that decides it: 302 patterns, 1,594 cases. Written by `make_cases.py`.
- `run_bool_ops_d27.sh` — compiles each pattern once, asks its subjects, one PASS or FAIL line per pattern; pins the two counts (`PINNED`).
- `make_cases.py` — the two judges and the case list: `python3 -I make_cases.py OUT.tsv` rewrites `cases.tsv` byte for byte (needs libpcre2-8).

## Editing here

- Never change an expected answer to fit the compiler: a failing case is a finding about the compiler or the page.
- What changed since the author, all ruled in review r309: an `&` inside a lookaround is refused (four patterns); `a~&` is told about its `~`;
  `a&(?:~b)` compiles, where either outcome was allowed; the words of the state limit.
- Change `make_cases.py` and write `cases.tsv` from it; never edit `cases.tsv` by hand.
