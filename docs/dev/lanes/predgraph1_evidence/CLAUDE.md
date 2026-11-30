# docs/dev/lanes/predgraph1_evidence/ — lane predgraph1's evidence (graph-form spike)

Evidence for docs/dev/lanes/predgraph1_report.md: a SPIKE of the predicate graph form the owner asked for
(record "2026-11-30 OWNER RULING — case-flag-by-spelling: ... and a REQUEST: a spike of the graph form").
PROTOTYPE, NOT PRODUCT: nothing here rules, nothing under `make` reads it, the final design may differ.

## Files

- `pgraph.py` — the prototype and its tests, one standalone python3 file.
  - The form: regions (`Ch` character edges with a case mark own/file/open, `Seq`, `Alt`, `Rep`, `Grp`, `Asrt`,
    and the boxes `Look`, `Bref`, `Hole`, `Box`), plus `Auto`, an evaluated region (a priority NFA).
  - The predicate level: `parse_expr` (literals `/../`, holes `${..}`, `&`, `~`, `!`, names, strings, arrays,
    `<n`, label tests `(h: X)` / `(h ?: X)`, `any_case(..)` by its body), `resolve` (evaluate `&`/`~` where
    written, place with `apply_flag`).
  - `product` is the ONE construction (cond_family.md C3): A's priority NFA × deterministic checkers (lookahead
    obligations, lookbehind checkers, the `&` checker, a complement by inverted accept).
  - Forward: `compile_region` (Thompson), `go`/`m_whole`/`m_search`/`m_findall` (a backtracking matcher, PCRE
    leftmost-first, captures, empty-iteration rule, lookarounds, backrefs, unevaluated `&` boxes judged on the
    stretch), `determinize` (subset construction) and `DFA.minimize`.
  - Back: `expr_text` (the predicate spelling) and `Printer`/`elim_text` (PCRE text, ordered state elimination).
  - Tests: PREMISE, RULED (32 programs: the printed lines, three modes), ROUND TRIP 1 and 2, DIFFERENTIAL 1-3,
    LIMIT sections, SABOTAGE (`PGRAPH_SABOTAGE=<name>`: 14 plants, each run in a subprocess in mode `nosab`;
    every check family must be turned red by some plant). `PGRAPH_MARK=left|either` picks the rule for the case
    mark of an edge made by `&` (not ruled; `left` is the default).
  - Oracles: libpcre2 through `studies/andspike/p2cb.py` and `spanoracle.py` (imported read-only; the system
    `libpcre2-8.so.0` unless `ANDSPIKE_PCRE2` is set), python3 `re` (ASCII), brute force over re-casings.
  - Verdict: the last line, `RESULT: PASS` or `RESULT: FAIL (...)`; exit status non-zero iff FAIL.
  - Run: `timeout 2400 python3 -I docs/dev/lanes/predgraph1_evidence/pgraph.py all` (about 35 s on the Linux
    dev box; `quick` skips limits and sabotage, `nosab` skips sabotage).
- `pgraph_tests.out` — the committed output of `pgraph.py all`.
- `pgraph_tests_markeither.out` — the committed output of `PGRAPH_MARK=either pgraph.py nosab`.
