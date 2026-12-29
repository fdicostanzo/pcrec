# r66xcheck: R-66 census (lane/memfn-r66 61713c02e, commit 2e33bb774) vs caretua4 (40911847b)

## Verdict
DISAGREE on ONE site class, EXPLAINED from the data; all counts reconcile exactly.
- The pf_memchr_back row (the (?m)^ / one-byte-lookbehind attempt-loop jump, 48 sites per encoding): R-66 gives it the own-byte test (with a `lo < n &&` guard); caretua4 leaves it out ("they look already"). Cause: the attempt loop already has a look, but at a DIFFERENT byte (see Writer table). This is a rule difference, not a census difference. The rule ("until the difference is explained") is met, but a ruling is needed: is the test at `start` worth adding when the guard at `start - 1` exists?
- Everything else agrees: the pf_memchr / pf_memchr_bounded sites and the same out-of-scope writers. Counts differ only by the 48 back sites and by the definition of "with a caret".
- Not checked: caretua4's movers.tsv and census.py were read, not re-run. I built BASE (git archive 6a337a2e9, scratch/base) only to read emitted text.

## Writer table
| caretua4 writer | in R-66's census? |
|---|---|
| `pf_memchr_use` (pffind.c): start-state hop, start filter, landmark walk | YES: rows pf_memchr and pf_memchr_bounded (lo = scan_position: PF in DFA scan; lo = landmark_position: LMHIT). Same writer, same function |
| `pf_memchr_back` ((?m)^ jump) | R-66 CONTAINS it (MLINE callers, lo = start, 35 + 13 sites) and CHANGES it. caretua4 EXCLUDES it ("look already"). Emitted base text, `((?m)^a+b)`: `if (start > 0 && subject[start - 1] != 10) { const void *q = memchr(subject + start, 10, n - start); ...`. The look is at start-1 (skip the memchr when the predecessor already is the byte). The memchr's own byte is subject[start], a different byte. So both statements are true; they describe different bytes. caretua4's trial does `if (!k && ...)`, and k = 1 is the back row |
| `memchr_body` (ofsskip.c): offset-skip and run functions | OUT of R-66's scope. R-66 names it: ofsskip.c fn-memchr bodies (counted 205/26/298/39 lines) and the `rx_reqrun__body` twin searches (ha/hb). Base text seen: `const void *q = memchr(subject + pos + 1, 98, n - pos - 1);` in `rx_reqrun__body` |
| `wf_b_memchr` (window_find.c): window search | OUT of scope: R-66's "window_find.c B-memchr (E-find's loop head)" |
| `landmark()` under PC1 (precheck.c) | OUT of scope: R-66's "precheck.c gate statement expressions". caretua4: not in its trial either |
| `landmark()` under PC2, `gate`, `set_rest` | OUT of scope, and caretua4 says leave (one call per search) |
| `ofs_pair_text` | not a memchr writer in either census |

## Mover counts
Unit in both: distinct corpus patterns (6,879), default options (captures on), default engine route, one encoding at a time.

| | caretua4 `pf_memchr_use` (trial: k == 0 rows only) | R-66 patterns moved | R-66 minus back sites |
|---|---|---|---|
| byte | 931 | 979 | 979 - 48 = 931 |
| utf8 | 1,051 | 1,099 | 1,099 - 48 = 1,051 |

- The difference is exactly the 48 back sites per encoding (R-66: 819 / 138 / 48 byte sites; 897 / 153 / 48 utf8). It is the back-row scope difference above and nothing else. Same base in effect: caretua4's merge-base with main is a75ea4387, which is also R-66's merge-base with 6a337a2e9, and `git log 6a337a2e9..40911847b -- memfn/src` is empty.
- "with a start anchor": caretua4 0 (pf_memchr_use), R-66 59 byte / 64 utf8 "with ^". Different definitions: caretua4 uses the scan-choice table's anchor verdict (the SCANCHOICE line), R-66 greps `^` in the pattern text. A `^` inside an alternation (`(?:^|x)`) is a `^` in the text but no start anchor in the scan table. Conclusion is the same: the pf movers are about 900-1,000 without a start anchor. Not re-run per pattern.
- caretua4's no-captures / one-pass-lever arms (892 / 10 and 1,011 / 10) are other option sets; R-66 has no such arm (it counted the default and the c-vm stream, 0). Not comparable, not a disagreement.
- The "about 2,400 patterns" (any: 2,446 byte, 2,638 utf8, no anchor) are the union over three writers pf, fn, win. By construction of caretua4's census.py each writer is switched separately (env LOOK = pf / fn / win, three different source functions: pffind.c, ofsskip.c, window_find.c), and a pattern is credited to a writer only if its output changes under that switch. So the other writers are not pf_memchr_use. Emitted lines confirm the three shapes are distinct: pf = `const void *q = memchr(subject + scan_position, ...)` in a DFA scan loop; fn = `const void *q = memchr(subject + pos + k, ...)` in `rx_reqrun__body` style bodies (R-66 lists both as not pf); window = `p < N ? memchr(...) : 0`. R-66's census counts the fn/reqrun lines separately and does not move them.

## Patch comparison
Same test on the same sites, with two differences.
- Text: caretua4 `S[lo] == B ? S + lo : memchr(S + lo, B, n[-1] - lo)`; R-66 identical (via `own_byte_test`, after `const void *q = `). Both cover the unbounded and bounded rows (end_back 0 and 1), both put it in pf_memchr_use only.
- Guard: caretua4 adds none, and skips k != 0 (the back row). R-66 adds `lo < n && ` for `site.empty == MF_EMPTY_AT_N` (the back row only, where lo == n can happen) and tests every row. For the k == 0 rows the in-range proof is the same in both: the existing `if (lo >= n) on_miss` (MISS), `if (lo + 1 < n)` (NOP bounded) or pcrec's guard (EXCLUDED) comes first. So the AT_N `lo < n` is the only guard and it belongs only to the back row that caretua4 excludes. No other substantive difference (caretua4's patch is an env-var trial, not a method; R-66 has the deny `--memfn=no-pf-own-byte`).
- The patches also touch ofsskip.c and window_find.c (switches fn, win); R-66 does not. Out of scope by its brief.

## Cost note
- The "3 to 4 % more instructions" applies to the table "only `pf_memchr_use` changed" (look_cost.py, 64 KiB, k == 0 rows): the rows `t[a-z]+\d` (1.03, 1.03 times) and `e[a-z]*@[a-z@]*;` (1.04 times), the cases where the call does move on. So it covers pf_memchr_use (PF/LMHIT), YES. It does not cover pf_memchr_back, memchr_body or the window writer: no cost row for them. The R-66 back row (the extra `lo < n &&` and the byte read) is unpriced by caretua4. The first rows of that table (patterns that mostly look) show the gain (67.1 to 40.1, 71.1 to 59.1, 42.6 to 31.1 instructions) and 1.00-1.01 times on two texts. Nothing timed here.

## At-risk shapes
Source: movers_none.tsv, caret 0 rows. Sought bytes read from the emitted `memchr(` line at BASE (6a337a2e9, `pcrec -p rx --features all --emit-main`). All ten are in the byte cell; all but the rows marked (byte only) are also in the utf8 cell's caret-0 list; the sought byte of an ASCII pattern is the same there (I did not emit utf8 separately: `-e` is not accepted with `--pattern`). Cost is highest where the test is FALSE and the call is frequent. T = text shape; "never at lo" means the sought byte is never at the position the call restarts from.

| # | pattern | kind / lo | sought byte | T: text shape (false tests per byte) |
|---|---|---|---|---|
| 1 | ` \w?+\b` | bounded, scan_position | 32 (space) | words of 3 letters then a space: `abc abc abc ...`; the scan lands on the byte after each space, so lo is a letter and the space is 3 bytes on. 64 KiB |
| 2 | `"(?:[a-z]b?)+(?<=(a))` | unbounded, scan_position | 34 (`"`) | `"` every 4 bytes, restart one byte after the quote: `"xyz"xyz...` has the quote at lo only after a miss; use `"a"a...`-free filler `x"xxx"xxx` so each restart is a non-quote |
| 3 | `"(\w+)(?<=(a))` | unbounded, scan_position | 34 | `"b` followed by 5 word bytes not ending in `a`, repeated: each candidate fails, the scan resumes 1-2 bytes after, never on a quote |
| 4 | `$\|a` | bounded, scan_position | 97 (a) | `xaxxaxxx`: an `a` every 2-3 bytes; every restart (one past the previous `a`) is a non-`a` |
| 5 | `((?!a)z)` | bounded, scan_position | 122 (z) | `zazazaza`: every `z` is vetoed by the lookahead, the scan moves on by 2 and lo is always the `a` |
| 6 | `(?:a+)+b` | unbounded, landmark_position | 98 (b) as the landmark; the PF row is 97 (a) | `aaaab` fails nowhere: use `aaaaaaac` blocks with a lone `b` every 8 bytes mid-block, so the landmark walk restarts at a non-`b` after each |
| 7 | `(?:\p{L}+[ ,.]*){3,8}\?` | unbounded, landmark_position | 63 (`?`) | prose, a `?` every 6-10 bytes inside words (`ab?cd ef?gh`), never first after a restart. Also the utf8 cell, where `\p{L}` is multi-byte: add a 2-byte letter before each `?` |
| 8 | `(?:ab\|cd)+@x` | unbounded, landmark_position | 64 (@) | `ab@ab@ab@...` with no `x`: every landmark hit fails at `x`, the walk restarts one past the `@`, a non-`@` |
| 9 | `(?<=a)(?:c\G)?+b` | back, start | 97 (a), the lookbehind term (the `memchr(subject + start, 97, ...)` line; a second `memchr(... 98 ...)` is the one-shot `handoff_position`, not in a loop) | `xaxxxaxxxa`: an `a` every 4 bytes; the attempt loop restarts one past the hit, never ON an `a`, and the existing guard `subject[start-1] != 97` is false so the memchr runs |
| 10 | `(?:\A\|(?<=\n)(?!\z))x` | back, start | 10 (newline) | lines of 3-6 bytes, no `x`: `abc\nabcd\nab\n...`; every restart lands on a line's first byte, not on a `\n` |
| C | `(?:a+\|\b)+x` (or `(?:a+)+b` row 6's PF byte 97) | unbounded, landmark_position (x = 120) | 120 (x) | CONTROL, mostly TRUE: all `x` (`xxxx...`), or `xxxxxxxxy` runs; lo is the sought byte at every restart, the own-byte test is TRUE, the call is skipped. For a no-caret scan-position control use `((?!a)z)` on `zzzz...`: every restart is a `z`. |

Notes for the timing:
- Row 6 emits TWO pf memchr lines (landmark 98 and scan 97), both moved; choose the text per line you want to stress and say which. Row 9 emits the loop memchr (97) plus the non-loop handoff memchr (98), which R-66 does not touch (it is not a pf_memchr_use line).
- Cases 1, 4, 5 are `bounded` rows (`n - 1 - lo`): the same test, with the `lo + 1 < n` guard in front at base.
- Cases 9 and 10 are the back row, where R-66's added test is on `subject[start]` and caretua4's trial has no test; time them separately from 1-8 (caretua4's 3-4 % never covered them).
- Text sizes: 64 KiB as in caretua4's look_cost.py, for comparability with its 1.03 / 1.04 rows.

### At-risk shapes, back-row supplement (after the ruling: the back row STAYS in R-66)
The section above is complete (ten shapes, one control; rows 9 and 10 are back rows, caret 0). Two more MLINE shapes, from the caret-1 rows of the same tsv, since the `(?m)^` jump is the back row's main user. Emitted at BASE: `((?m)^a+b)` has `if (start > 0 && subject[start - 1] != 10) { const void *q = memchr(subject + start, 10, n - start); ...`, sought byte 10, lo = start.
| # | pattern | kind / lo | sought byte | text |
|---|---|---|---|---|
| 11 | `((?m)^a+b)` | back, start | 10 | FALSE-heavy: many short lines with no match, `xy\nxy\nxy\n`, `x\nx\nx\n` (lines of 1-3 bytes): the call is made at every line start and `subject[start]` is a letter, almost never `\n` |
| 12 | `(?:(?m:^a)\|^b)` | back, start | 10 | FALSE-heavy: lines of 2-8 bytes starting with a non-a, non-b byte (`cdef\ncdef\n`) |
| C2 | either of 11 / 12 | back, start | 10 | CONTROL, mostly TRUE: runs of empty lines (`\n\n\n\n...`), so `subject[start]` is `\n` at every restart and the memchr is skipped. Note the base guard `subject[start-1] != 10` is FALSE there, so at base the memchr is not reached either; R-66's test is only reached when the predecessor is not `\n`: on empty lines the real mix is `\n\n` after a non-newline byte, i.e. text `x\n\n\n\n...`, one entry only. For a TRUE-heavy back control use rows 9 / 10: `(?<=a)(?:c\G)?+b` on `aaaa...` (guard false at start-1 = a is true, memchr skipped: no cost either side) and `aXaXaX` style `xa` pairs where start lands on `a` after a non-`a` predecessor |
Note: a back-row call is only reached when the predecessor is NOT the sought byte, so a text of pure repeats of the byte skips the call at base and at tip; the tip's added test costs only where the predecessor is not the byte. That is why 11 and 12 use short lines with a non-newline predecessor.
