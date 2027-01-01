# emitted

## Findings

### EMITTED-1 (CONFIRMED, doc, trivial, NEW) changelog says "as every other search body does"; the `bot` and `all` attempt loops do not
docs/dev/history/abi_changelog.md, the 123 entry: the `gstart` loop "now tests `search_from > subject_length` and answers 0 before the loop, as every
other search body does". Input `(?m)(?:\G|^)a|\G\bfoo` (BOUND row `all`, subject tree): no such line is emitted; its loop goes straight to
`start_max = subject_length; for (start = search_from; start <= start_max; ...)`. The answer is right (the loop's own test), the sentence is not.
Fix: "as the scan engine's bodies do; the other two bounds get it from the loop's own test".

### EMITTED-2 (CONFIRMED, ANSWER + out-of-bounds read, small fix, OLD, not fixed by the subject; the new comment states the opposite) a start past the end still returns a MATCH on the `all` row
src/gen/emit_dfa.c `attempt_entry` (pre-check ahead of every range test) and `emit_attempt`'s new comment ("The loop's own test sees to that where the bound is
the subject's end or offset 0").
- Input: `pcrec -p rx --features all --pattern '(?m)^foobar'`, `rx_search("foobar", 6, SIZE_MAX, caps)`. Observed (subject tree and base tree): returns 1, caps
  [0,6]. Expected by match_api.md 3.1 paragraph 6: 0. Same for SIZE_MAX-4..SIZE_MAX, and for `rx_search_in` (asked at SIZE_MAX-3). `rx_match` gives -1, `rx_next` 0.
- Mechanism, read in the artifact: the first statement is `handoff_position = rx_reqrun(subject, subject_length, search_from)`, whose loop test `pos + 5 < n`
  WRAPS for a start within L-1 of SIZE_MAX; the memchr then begins at the front of the buffer, a hit at offset 0 is kept, and the loop is
  `for (start = handoff_position; start <= start_max; ...)`. The loop tests the kept candidate, never `search_from`.
- Also wrong: `(?m)^foobar\d*`, `(?m)(?:\G|^)foobar`, `(?:\G|x)foobar` (on "xfoobar1": 1, [0,7]), each also under `-e utf8`.
- ASan heap-buffer-overflow (read before the buffer, answer still 0): `(?m)^[a-z]*foobar`, `(?m)^\w*foobar\d?`, `(?m)^\d*abc`, and on the SCAN engine, whose
  range guard is also written after the pre-check (emit_unanchored): `[a-z]*foobar`, `.*foobar`, `(?:^|,)[a-z]*foobar`.
- Changing one thing: the same artifact with `if (search_from > subject_length) return 0;` put above the pre-check answers 0 for both entries.
- Ordinary starts n+1..n+8 are right on all 25 patterns tried; only the last L-1 values of size_t (L = run length) fail. VM artifacts tried were clean.
- Class: a range test written after a reader of the position. Fix shape: one range test at the caller-facing DFA front, ahead of the clamp, width check and
  pre-check, in `attempt_entry` and `emit_unanchored`. It reaches all three BOUND rows, so the row test on `CAND_ONE_FROM` may be unnecessary.
  Otherwise narrow the comment and record this as its own bug. Blast radius: every DFA artifact with a pre-check.
- Scripts: R/emitted/wrap.py, R/emitted/w6/m.c, R/emitted/w6/fix/.

### EMITTED-3 (CONFIRMED, maintenance/test, trivial, NEW) the `(?<=b)\G` block does not see the defect in `make test`
tests/base/startpos.rxt:202-209. Built as the harness builds (driver.c, -O1, no sanitizer), 0 of its rows are red on S6120 or on the base compiler; its `ns 3 "ab"`
is red only under ASan (heap-buffer-overflow). Unsanitized, the row's answer depends on the byte after a 2-byte malloc: it goes red only if that is `b`.
S6121 does turn it red (line 205). Fix: add `(?<!b)\G` with `ns 3 "ab"` and `ns 1 ""`: on S6120 these gave `match 3 3` and `match 1 1`, subject `nomatch`
(run). That too depends on slack, but it fails for every byte except `b`.

### EMITTED-4 (CONFIRMED, test, trivial, NEW) the `\G(a)*` block never reaches the changed line
tests/base/startpos.rxt:186-191. The pattern compiles to the VM with `RX_VM_PREFILTER "none"`; there is no attempt loop in the artifact, and its rows are green on the
base compiler, S6120 and S6121 alike. The file's comment ("these returned an empty match beyond `n`") is false for it. It is a VM control, or should be
replaced by a captures pattern that is on the row: `--no-captures` is not available per block, so a fixed-group nullable pattern would have to be found.

### EMITTED-5 (CONFIRMED, test, small, NEW) entries, encoding and starts with no witness
The harness's default route asks `_search` only (driver.c `use_in` is 0), so no row asks `_search_in`, `_match`, `_match_caps`, their `_in` forms or `rx_next`
past n. No block is utf8 (there `rx_next` calls `<p>__find` without the wrapper) and no start above n+7 is asked. `ns` takes any digit string, so a
`(?m)^foobar` block with `ns 18446744073709551615 "foobar"` would be red today (driver run: `match 0 6`) and is the witness for EMITTED-2.

### EMITTED-6 (CONFIRMED, speed/size, trivial, NEW, information) the line is redundant in a compound's part and in a hybrid's prefilter
For a part (`^a|b$`, `rx__f_search`) the controller's `_search` and its `_match` pair both test the caller's position before the call (emit_compound.c). The VM entry tests
it before `rx_prefilter`. One compare per call, never wrong there. A range test at the caller-facing front (EMITTED-2) would not write it in either.

## PROBED-AND-HELD
- Parts ahead of the new line ON THE `gstart` ROW: 87 artifacts of the survey plus 75 compiles of front.py. No run pre-check and no handoff was seen (PRESENCE row
  `one-attempt`, which reads this same bound); WIDTH is `none`. The end-window clamp appears only in a compound part without `\G` (`^a.{3}$|b.{2}$`), as a
  `return 0` verdict that moves nothing and whose subtraction is guarded. The utf8 start guard sits in the wrapper.
- `bot` row: `^foobar`, `^[a-z]*foobar`, `^a*`, `^` held at SIZE_MAX-15..SIZE_MAX and n+1..n+8 (also `one-attempt`, so no kept first start). The comment is
  right for `bot`, and for `all` only without a handoff.
- Beyond-the-end kit, subject, 12 patterns x 4 flag sets: 16 of 16 `gstart` artifacts clean, compounds, `-futf-check` and `-fno-startpos-guard` included;
  the 2 failures are EMITTED-2's scan-engine case.
- Base against subject: 199 compiles each over 67 patterns (default, utf8, vm, no-captures), 6 refused by both. All 193 others differ in the abi number on lines
  naming the abi plus exactly one guard line per `start_max = search_from` (87 artifacts), else nothing. "Only those artifacts gain the line" is true.
- The 33 expected answers of the 8 blocks: all right on the subject, default, utf8 and `--engine=vm` (the `&` block is refused there), plain and ASan.
- Per block (plain build). S6120 red: `\G`, `\Ga*`, `(?:\G|^)a*`, `\G(?!b)`, `\G(?:a*&(?:aa)*)`. S6121 red: those five and `(?<=b)\G`. Neither: `\G(a)*` and
  the control `\Ga|b`. Starts at exactly n: 6 blocks hold them.
- S6120 and S6121 declare `harness` aimed at tests/base/startpos.rxt, the detecting file. Read, and the detection replayed with driver.c; mech was not run.
- Census pins: 8 blocks and 33 lines, equal to every move (+8 blocks, +33 lines, +33 skips, +33 pcre2-only).
- d3: d3_census.tsv moves its provenance line only. d3_floor.tsv moves compiles +6 in four cells: `\G` and `\Ga|b` were already corpus patterns, the other 6 are new.
- abi number: no live reader of 122 found by grep. What remains is history, S693's planted value and a dated plan line. FILEPIN 16cf6b55c is an ancestor and
  src/cli/lib are identical to the subject's.

## End
CRITIC COMPLETE
