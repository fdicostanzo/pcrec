# Lane shown5: the shown patterns that still had no test (D203 addendum 2)

## Summary

`tests/shown/small_shapes.gen.py` and `.rxt` hold 23 patterns as byte and utf8 blocks, plus the `\1` refusal row
(48 `pattern` lines). Expectations are libpcre2 10.46's through `tests/lib/p2gen.py`; none is by hand. pcrec answers
all of them rightly (default and `--engine=vm`); nothing goes to `tests/known_fail/`; `src/` is untouched.

Skipped because another file already holds the whole pattern:
`(\w)\1` (tests/backrefs/numeric.rxt), `(?:b(?:|())k){2}\1` (tests/shown/k266_empty_ways.rxt, possessify/twoways),
`b+(k*+)\1` (possessify/refempty), `([a-z]+)` (captures/classes_trie_bounded), `[a-z]+` (base/caseless),
`(?:^|\W).*=\d(?:$|\s)` (tests/shown/repeats.rxt). `a+` is held too but is added, because the brief asked for its
near and far texts.

## Decisions

- **U1, not a new bug.** libpcre2 loses matches on `(|^){0}b`, `(?:a|^){0}b` and `(|.*?k){0}b` (U1 and its recorded
  sibling). (An interim message to main called the third one new; a second message corrected it.) For `(|.*?k){0}b`
  the oracle is asked with `(*NO_DOTSTAR_ANCHOR)`. No option helps the `^` forms, so `tests/lib/p2gen.py` gained
  `orc['ask']`: another pattern with the same answers and groups (`(|x){0}b`, `b`), named on the `oracle none` line.
  The other `tests/shown/*.gen.py` regenerate byte for byte. `(^){0}b` libpcre2 answers rightly.
- U30 for `1*(?:a)?+1`; U31 for `((?:a|\1*)b)` and `(a|\1?)x`.
- The `\1` row is a bare `perr`: pcrec reports pattern offset 0, not the offset 2 first written for libpcre2's error
  115 (D26: diagnostic tier).
- No texts are recorded for most of these patterns; `key=ad` is the one found (the short form of the lookbehind
  pattern).
- Pins: `regen_pins.py --accept-loss --note shown5`. The only "losses" are the D3 floor's failed compiles, one more in
  each of its four cells (582->583, 582->583, 508->509, 538->539), taken to be the new `\1` refusal (the only new
  block that does not compile). Census members gained 4, lost 0; rxtsource and startset lost nothing. The `[RE-READ]`
  marks in `d3_floor.tsv` were there before this lane and are left.

## Checks run

- harness on small_shapes.rxt, default: 602 passed, 0 failed; `--engine=vm`: 602 passed, 0 failed.
- `--no-captures`: 96 failures, every one "group slot 1 claimed with 'g'" (that switch delivers no group); no other kind.
- `run_axes.sh` `--engine=dfa`: 0 mismatches, 0 undocumented refusals (227 documented); its K35 floor FAIL lines are
  the file-subset noise.
- `check_admitted.py`: PASS, 0 failures. `make test-rxtsource`: PASS. `make test-plan-lint`: 2 passed, 0 failed.
- libpcre2 default against NO_AUTO_POSSESS / NO_START_OPT over every block: differences only in the U1, U30 and U31
  rows above.
- `make test-compound`: PASS (a first run was stopped by the 1200 s limit I had set; the rerun finished within its longer limit).

## State at handoff

Committed on `lane/shown5` (off `lane/stackd27`). Nothing owed. Rulings file: no entries. Logs:
`/var/tmp/pcrec-pcrec/scratch/shown5/`.
