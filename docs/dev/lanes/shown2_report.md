# Lane shown2 -- the patterns shown to the owner become permanent tests

## Summary

20 patterns were absent and are now in `tests/shown/anchored_starts.gen.py` -> `.rxt` (39 blocks; byte and utf8, one
pattern byte only). 24 were already held. Every expectation is libpcre2 10.46's. pcrec refused none and answered none
wrong: 562 harness cases green in default and in `--engine=vm`.

| pattern | where |
|---|---|
| 19 of the 20 new: `(?>abc)d`, `^a\|(?:b\|c)*+$`, `((?<=\W)x)`, `(?:^\|x)[a-z]*;`, `(?:^\|,)[a-c]+\d`, `\G(?!(b+)+#)a(?=(@))`, `^a\|(?!)b`, `(?!)a`, `x(\w+)@[a-z]+[a-z]{3}(?=([.!]))`, `^([a-z]+\s)+(?=(\d\d))`, `(?:^a)?^b`, `(a\|b\|c)+d`, `(?:(b\|c)\|^\b)*ba{1,3}.*+$`, `(?:^\|\s)#(\w+)$`, `(?s)(?:^\|\n)BEGIN(.*)$`, `(?:^\|,).*?\d\b`, `(?:^\|\b)"[^é]*=`, `[A-Za-z0-9]`, `x(ab)c{2,5}y` | tests/shown/anchored_starts.rxt |
| `(?:^\|,)a.*zz` | tests/shown/long_text.rxt |
| `(?:^\|b)[a-c]+\d`, `\b(\d{4})\b` | tests/shown/words.rxt |
| `(\p{L}{4})x` | tests/shown/unicode_props.rxt |
| `(?<=(?>ab))c` | tests/lookaround/lookbehind.rxt |
| `((?=abc)z)` | tests/lookaround/d27/matrix.rxt |
| `^(?!([a-z]+)+#)a(?=(@))`, `^(?=([a-z]+)+@)a(?=(@))`, `([a-z]+)+@$(?=(\n))`, `Z(\w+)(?<=(s))`, `"(\w+)[a-z]{3}(?=([.!]))` | tests/lookaround/k262_needed_proof.rxt |
| `(a\|bc\|de)[a-z]{8}` | tests/litscan/d27/partd_decline.rxt |
| `^x\|\n(?m:^)a$` | tests/compound/split.rxt |
| `(?m).$` | tests/assertions/multiline.rxt |
| `(a\|ab)(c\|bcd)` | tests/base/leftmost_semantics.rxt |
| `\n{1,4}?$` | tests/endmark/b3_rows.rxt |
| `(?:a(?:c\A)?+)+` | tests/assertions/never_item.rxt |
| `\b\w` | tests/ucp/ctxnode.rxt, tests/utf8/axis13_ctx_illformed.rxt |
| `\p{Diacritic}` | tests/uprops/d27/byte.rxt, misc.rxt |
| `(\A\|\s)@(\w+)\z`, `^#x\|\n(?m:^)#\w+$` | gate: tests/codegen/one_pass_caret_cells.tsv (libpcre2 answers) |
| `([a-z]+@{3})$` | the new file, added by main at review: its gate in run_prechecks.sh holds no span and no captures |

The `search_loops.rxt` patterns on lane/loopmend were not copied.

## Decisions

- "Present" is a whole-pattern corpus block or a gate case with an expected answer; a gate that only compiles or prices
  a pattern does not count.
- `^a|(?:b|c)*+$` is byte only: it matches empty at the end of every text, and p2gen.py counts no empty match under utf8.

## Checks run

- tests/harness/run.sh on the new file: 562 passed, 0 failed, default and `--engine=vm`.
- verify_rxt.py (python re) on the new file: 252 passed, 0 failed, 310 skipped as not python-verifiable.
- run_axes.sh `--engine=dfa`, new file: 0 mismatches, 0 undocumented refusals (the floor lines are the subset's).
- regen_pins.py: lost=0, problems=0; rxtsource, start-set and d3 floor pins committed, the d3 hand notes re-read.
- test-doc-lint, test-claudemd-size: green. summary_lint --drift: 5 drifts, none from this lane.

## State at handoff

- make test-rxtsource test-startset (under the box lock): exit 0; rxtsource 348 passed, 0 failed.
Complete, committed, not merged. Nothing owed.
