# docs/design/kit_notes/kit_proof/x0/ — step X0 of `../../kit_proof.md` §7 (spec §6.4)

X0 checks `../conj.py`'s reading (the prototype of `MkEnd` + the span slice's record, the slice deleted by [COVER-CAP] stage 1) against an
INDEPENDENT libpcre2 oracle, before Z2. Nothing here is built or run by `make`, nothing
reads a clock, nothing under `src/` is touched. Lane `x0oracle`, 2026-10-21, on revision
2.1 (NOT passed: R1, R2); lane `x0fix`, 2026-10-21, re-run on revision 2.2's fixed
reading, read by lane `x0read`: **PASSES** (0 differences beyond U1, every plant red).
Results: `results.md` (revision 2.2 section on top, the x0oracle record below it).

- `x0pcre.c` — the libpcre2-8 side: a line-protocol server (`V`, `K`, `P`, `N`, `Q`,
  `T`, `F`; protocol in its header) that knows no reading. `Q` is the per-byte next
  set every check reads: a byte is in it only with a WITNESS, a complete PCRE2 match
  anchored at the origin whose span covers the prefix (a byte that opens or continues
  a UTF-8 character is completed exhaustively over the code points it can begin). The
  plain hard-partial set (`N`) is kept for the record: it OVER-approximates (below).
  Build: `gcc -O2 -std=gnu11 -o build/x0/x0pcre docs/design/kit_notes/kit_proof/x0/x0pcre.c -lpcre2-8`.
- `x0.py` — the driver. `pop` builds the population; `run` runs X0 over it (part 1,
  the per-position per-byte set equality, and part 2, the differential; `--plant`
  sets one of conj.py's `CONJ_PLANT`s, `--self` one of X0's own plants on the plan);
  `plantpop` writes each plant's mover population; `stated` checks STATED sets
  (S1150, S1149) against libpcre2, a row's optional WMAX column its witness horizon
  ([COVER-CAP] stage 1, FI-5; `part1_site` takes `wmax` the same way); `summary`
  folds a result file. Docstring = usage.
- `exposure.py` — lane x0fix (rev 2.2): over every census pattern (and every DFA one
  under `-fno-rev-end`), the machines whose EMITTED entry is not row 0 or is dead (R1's
  reach) and the anchored machines whose language gains a byte through the eol view
  (R2's reach). Compiles only; run under `scripts/boxlock`.
- `u20_probe.c` — lane x0fix: `docs/dev/upstream_issues.md` U20's probe (libpcre2-8,
  `MATCH_INVALID_UTF`, a startoffset at an invalid sequence, with and without
  `ANCHORED`, plus controls); its transcript is `out/u20_probe.txt`.
- `stated.tsv` — the stated-set rows `stated` reads: S1150's union-narrowing plant and
  S1149's pass-through plant (must read RED), and the correct per-thread / in-span
  slice statements of `ctx_span.md` §3.8 and kit_proof §5.2 (must read green).
- `results.md` — the measured X0 run: population, counts, every red cell classified,
  the plants and X0's self-plants, the oracle defects found and fixed, the regime.
- `out/` — the committed transcripts `results.md` cites (`summary_admitted.txt` the final
  admitted-roles run, `summary_sites.txt` the sites run, the plant /
  stated / witness outputs; the per-item JSONL stays in `build/x0/`, regenerable).

Oracle hazards found while building it (each would have produced confident wrong
cells; each is fixed in `x0pcre.c` and recorded in `results.md`):
- hard partial matching reports PARTIAL whenever the subject ends with an assertion
  pending (`(?:a*\b)*b` reads `a` as a prefix of a match no string has);
- under `PCRE2_MATCH_INVALID_UTF` it reports PARTIAL at the end of every valid
  FRAGMENT (`@é`: `"@\xC3@"` reads as a prefix);
- libpcre2 10.46 under `MATCH_INVALID_UTF` answers an `ANCHORED` match that starts
  PAST a leading invalid sequence (`a` on `"\x80a"` from 0 gives (1,2)); every
  anchored probe now requires the match to start at the origin (`K` counts them). It is
  the DOCUMENTED invalid-sequence skip applied before the anchor:
  `docs/dev/upstream_issues.md` U20.

Reproduce from the worktree / repo root with `build/pcrec` and `build/x0/x0pcre` built
(the population and runs compile thousands of patterns: run them under
`scripts/boxlock run`):
`PCREC=build/pcrec python3 -I docs/design/kit_notes/kit_proof/x0/x0.py pop build/x0/pop.jsonl`, then
`... x0.py run build/x0/pop.jsonl build/x0/res.jsonl -j 8`.
