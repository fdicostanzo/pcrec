# Lane shown3 (2026-12-27): tests for the patterns shown to the owner on 12-26 and 12-27

## Summary

- `lane/loopmend` is merged (tests and docs only: `tests/shown/search_loops.*`). Its pin conflicts were resolved
  to main's side and then regenerated.
- `tests/shown/repeats.gen.py` -> `repeats.rxt`: the 22 patterns of the brief, each in a byte and a utf8 block, with a
  matching fragment, a near miss and, where one was shown, the repeating text (2000 characters).
- pcrec and libpcre2 agree on every case. No bug found.
- Two rows cannot have the pair asked for, and say so in their comment: `(?>^|/)([^,]*+)@(?!\w)` never matches
  (the possessive `[^,]*+` eats every `@`), and `x|\s*$` has no near miss (it matches empty at the end of any text).
- One check changed: `tests/startset/dfahat_checks.py` `normalize` now ignores the digits of
  `RX_VM_PREFILTER_LANG_WHY "size cap retry, exact N > ..."`. `[dfa-deny]` went red on the long syslog pattern of
  loopmend's `search_loops.rxt` (:257 and :513). With the cross-row classes denied, the only difference between the
  arms was that number (1457687 against 1457860), which counts the artifact's own bytes, the hat's included. The
  answers were already identical (`[dfa-diff]` passed). No file under `src/`, `cli/`, `lib/` or `memfn/` changed.
- Pins: `regen_pins.py`, lost=0, problems=0 (d3 census +31 members, the four d3 floor cells, rxtsource counts, two
  startset manifests). The four d3 floor cells keep their hand notes, marked `[RE-READ]`.

## Checks run

- Premise: none of the 22 was a whole `pattern` line in any `tests/**/*.rxt` after the merge.
- Harness on `repeats.rxt` and `search_loops.rxt`: 953 passed, 0 failed. `repeats.rxt` under `--engine=vm`: 279
  passed, 0 failed.
- `verify_rxt.py` on `repeats.rxt`: PASS=70, FAIL=0.
- `run_axes.sh`, `--engine=dfa` on both files: mismatches=0, 0 `UNDOCUMENTED refusal`; the two AXIS FAIL lines are
  the refused-documented floors, expected on a two-file subset.
- After the check edit: `make -k test-startset test-rxtsource test-memfn-d3floor test-claudemd-size`, rc=0.
- `scripts/m6read_check_sab_anchors.py`: all runner plants apply.

## State at handoff

- Branch `lane/shown3`, committed. No rulings were added to `shown3_rulings.md`.
- OWED: the cloud `make test`, `scripts/cloudrun --owner main --kind test --name shown3 --ref <tip of lane/shown3>`,
  dispatched after this commit. Its verdict has not been read.
