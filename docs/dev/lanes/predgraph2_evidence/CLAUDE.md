# docs/dev/lanes/predgraph2_evidence/ — lane predgraph2's evidence (tags through the graph form's operations)

Evidence for docs/dev/lanes/predgraph2_report.md: a SPIKE answering the owner's question "can capture tags be
carried through the graph form's operations and still compile to a DFA, PCRE2-exact?" (his ruling
"graph-form-order: proceed with steps 1&2"). PROTOTYPE, NOT PRODUCT: nothing here rules, nothing under `make`
reads it, the final design may differ.

## Files

- `ptags.py` — the prototype and its tests, one standalone python3 file.
  - Machines: `RxM` (one rx operand: a tagged priority NFA; a written lookahead is a tagged OBLIGATION the
    thread carries), `AndM` (`A & B`: a thread is (A thread, B's ordered tagged thread list); `A & ~B` builds
    B untagged), `Top` (leftmost-first search driver; WHOLE mode), `TDFA` (subset construction over the
    driver's state, values replaced by register classes). One code path serves the concrete reference run and
    the TDFA.
  - `bt*`: the documents' definition run directly (a CPS backtracker; shares only the parser).
  - Oracles: libpcre2 through `studies/andspike/p2cb.py` (read-only import; the system `libpcre2-8.so.0`
    unless `ANDSPIKE_PCRE2` is set): WHOLE by the spelling `^(?:(?=(?:B)\z)(?:A))\z`, SEARCHED by a callout
    enumerating A's ends and a PCRE2 run of `(?:B)\z` on each stretch.
  - Tests: PREMISE (predgraph1 `pgraph.py quick`, capspike `cases.py 3` with its VM witness skipped), HAND,
    RX, AND / AND-LOOK / AND-ANCH, NOLEAK, GROWTH (a measurement), SABOTAGE (`PTAGS_SABOTAGE=<name>`, 15
    plants, each a `nosab` subprocess; every check family must be turned red by some plant).
  - Verdict: the last line, `RESULT: PASS` or `RESULT: FAIL (...)`; exit status non-zero iff FAIL.
  - Run: `timeout 900 python3 -I docs/dev/lanes/predgraph2_evidence/ptags.py all` (about 135 s on the Linux
    dev box; `quick` skips premise, growth and sabotage; `nosab` skips sabotage).
- `ptags_tests.out` — the committed output of `ptags.py all`.
