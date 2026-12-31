# The one-pass search for `^` on some branches
verified: e96125c90ea0b97aad67b6c34177e620cdd842f3 2026-12-31

**State.** ON BY DEFAULT since 2026-12-29 (D229, D243; D246 dropped the "look first" repair): a pattern with `^` or
`\A` on only some branches, as `(?:^|,)[a-c]+\d`, is read forward to the match's end then back to its start,
not tried at each position. Off: `-fno-one-pass-caret` (docs/spec/tuning.md §2.64). Accepted slower texts: blank
lines with `(?:^|\n)\s*(?:\n|$)` (about 9x), `((c\A)?+)a` (up to 1.65x); inside-match texts can be several
times slower; a match-here that usually says no walks a table.

**Where it does not apply** (§2.64¶2): no start anchor; `\G`; only one start possible; exactly one byte before every
other start (`(?m)^abc`); the one-pass machines pass a limit (docs/spec/limits.md §3.3.3¶2a). It also hosts a longer
lookbehind beside such a `^` on the DFA. K271 (FIXED): a second compile after a capped attempt could cost 42x.

**Also landed: compounds** (docs/spec/match_api.md §3.7, D163): anchored branches beside end-pinned ones
(`(?:^a|b$)`) ship as one artifact with two parts; `<PREFIX>_COMPOUND`.

**Open.** Scan memory parked under [OPTLOOP] ([SCAN-MEMORY], D228); [JUMP-TABLE] (dfa_code.md).
Design: docs/design/caret_scan_design.md, docs/design/caret_scan_arch.md.
