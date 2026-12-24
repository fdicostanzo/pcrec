# tests/anchored — [ENG-ABS]'s anchored match-here form, as ANSWERS

The pcrec-vs-pcrec differential for `docs/design/dfa_engine/anchored_match_unwrapped.md`:
the same pattern compiled with the unwrapped anchored machine and with
`--harness=no-anchored-dfa`, linked into ONE translation unit under two prefixes and
compared on every anchored entry, every capture slot and every position.

## Why the directory exists at all

**MEASURED before it was written (2026-08-29, lane engabs): nothing else in
this tree asks what `<prefix>_match` ANSWERS.**

- `tests/harness/driver.c` drives `<prefix>_search` for every `m`/`n` cell.
  It touches the anchored entries only as an `_in`-vs-un-suffixed cross-check
  ([DD-14.FB]), and both sides of that are the same code path.
- `make test-axes` compares the corpus's SEARCH answers under each deny flag,
  so `--harness=no-anchored-dfa` rides that sweep without asking about `_match`.
- `tests/codegen/run_anchored_match.sh` reads the ARTIFACT — which form was
  selected, which tables are present, what the entry bodies are shaped like —
  and says nothing about what they compute.

So before this directory, an anchored form that reported the WRONG LENGTH left
every check in the tree green. Sabotage **S189** is that made real and
measured: `prune=false` on the third machine makes `a|ab` at `ctx->pos` 0 over
`"ab"` return 2 where it must return 1, and on the planted tree
`tests/base/alternation.rxt` — the file that CONTAINS that pattern and that
cell — is 26 passed / 0 failed, `run_anchored_match.sh` is 14 passed / 0
failed, and this script is the only thing that is red.

## The ground truth is the DENIED build, and that is not circular

Under `--harness=no-anchored-dfa` the entry is the pre-row code, which derives its
answer from `<prefix>_search` — the entry every `.rxt` cell, both oracles and
every differential in this tree already verify. A disagreement is therefore a
bug by construction, with no question about which side is right and no
external oracle needed. It is the same argument `tests/possessify/`'s
differential makes for its own denied build, one row over.

## Two sections, and §2 exists because §1 is blind to the capture array

**§1** is the corpus sweep, captures OFF — every selecting pattern, every
subject, every position. **§2** is eight NAMED captures-on witnesses with
`RX_NCAPS >= 2`, added at the r41 close (finding S4) because §1 compiles both
arms `--no-captures`, so `RX_NCAPS` is 1 on all of its cells and
`_match_caps`'s DEAD-GROUP FILL loop is EMPTY there. The r41 critic planted one
token (`rx_g < 1`) and measured the result: all four of
`run_anchored_match.sh` §3's `grep` predicates still pass, §1's cells stay
green, and `(?(DEFINE)(?<g>a))(?&g)b` hands the caller back its own
uninitialised slot — spec §3.3 broken with every check in the tree green.
Sabotage **S190** is that plant, adopted rather than rewritten; its canonical
run is `anchdiff:9fail/5pass, anchoredmatch:1fail/15pass, corpus:0fail/26pass`,
DETECTED by §2 alone.

`RX_NCAPS >= 2` is READ OFF EACH WITNESS'S ARTIFACT and required, because a
witness at 1 has an empty fill loop and would pass whatever the emitter did —
the arm asserting its own non-vacuity rather than assuming it.

## Files

- **`anchdiff_driver.c`** — the two-artifact driver. Both builds are linked
  into one TU under the prefixes `on`/`off` (`tests/possessify/
  possdiff_driver.c`'s shape: one gcc link per pattern rather than two
  programs and a diff of their stdout). Per (pattern, subject, position) it
  compares `_match`, `_match_caps` and its every capture pair, both `_in`
  spellings, the two spellings against each other WITHIN each build, and
  `<prefix>_search` — the last being the arm that says a divergence is about
  the anchored ENTRY rather than about the compiler having moved under both.
  Capture slots are seeded with a **known sentinel, not zero**: `caps_out` is
  UNTOUCHED on every negative return (spec §3.3), and a zero fill would make
  an untouched slot indistinguishable from a written `[0,0)`.

  **EVERY POSITION FROM 0 TO n+1**, and the two ends are the cells the design's
  argument turns on: `pos == n` is where the END view is selected and where a
  zero-length match is reported, and `pos > n` is the range guard, whose two
  forms return different values from different functions.

- **`run_anchored_diff.sh`** — the sweep. Population is every `pattern` line in
  every `.rxt` under `tests/` that compiles under `--no-captures --features
  all` AND selects the form; patterns that do not select it are COUNTED and
  skipped, because comparing a build against itself is this project's
  most-recorded check-design failure. The selected population is FLOORED (1150;
  **1210** measured 2026-08-29 — it was 1,213 before [ENG-ABS]'s own 4,096
  anchored-machine ceiling took three `counterk` 4000-count shapes into the
  search-filter form, and **that three-pattern move is what caught the
  ceiling's first derivation being over the captures-on population**) for the
  reason `run_anchored_match.sh` §5 pins its
  census: a compiler that stopped selecting the form would make every
  comparison trivially equal and this file would report a large green number
  while measuring nothing.

  The SUBJECT GRID is written in the script rather than harvested from the
  corpus's own `m`/`n` lines, and that is deliberate: a corpus subject is
  chosen to make ITS pattern match, which biases the grid toward the matching
  case, and half of this row's claim is about the FAILING probe.

- **`run_anchored_dead_entry.sh`** + **`dead_entry_driver.c`** — the entry
  ENTERED AT THE DEAD STATE (lane ucpu3, 2026-09-29; triu2_report.md §4). A
  one-character lookbehind makes the anchored machine's no-context start or a
  seed cell dead, and before the fix the scan's accept probe read
  `is_accepting[-1]` there (57 SIGSEGVs in `run_anchored_diff.sh`). Three
  named witnesses (`(?<=a)b`, `(?<*a)b`, `(?<!a)b`), each asserted to REACH a
  dead start off its own emitted seed table; `_match`/`_match_caps` answers
  against python3 `re` cells; and an `-fsanitize=address` arm, skipped loudly
  where the compiler cannot build one. Red in both arms on the unfixed
  compiler (measured). `a{1,3}[^a]` and `a{0,3}[^a]`
  reach the dead state inside the loop instead (K224: a counted run that fills).

- **`run_match_here.sh`** + **`match_here.py`** + **`match_here_drv.c`** (K243)
  — match-here (`_match`, `_match_caps`, `_match_in`) at EVERY position of
  short texts, on every form, against libpcre2 anchored there and against the
  artifact's own search. Two populations, both encodings: 1,126 generated patterns
  (a start anchor beside end-pinned arms, and a hand list), with a floor per
  split form, and every 10th corpus pattern (`EVERY=1`: all, by hand).
  `ONLY=splits` is the mech arm `matchhere` (S5290-S5293) and what the
  sanitizer runs take. A corpus pattern libpcre2 itself
  answers wrongly goes in `KNOWN` with its U number.

## Where it runs

`make test-anchored-match`, part of `make test` (`run_match_here.sh` is about
25 seconds at 3 jobs), in a `run_group` beside
`tests/codegen/run_anchored_match.sh` — the two halves of the row, the shape
`tests/possessify/` established (a corpus, a differential, structural checks;
none substitutes for another). It is in `tests/lib/san_scripts.txt`, since it
compiles and runs generated C.

Maintenance: update this file when files are added/removed or change roles.
