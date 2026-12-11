# classscan — lane report (NON-BINDING study)

Lane classscan (opus), 2026-12-10, branch lane/classscan from f7a55c08c. Study only: no kit form, no
`options.def` row, nothing under memfn/src, src/, cli/, lib/ or tests/. The note is
`docs/design/memfn/classscan.md`, and its sources and raw outputs are in `docs/design/memfn/classscan/` (own CLAUDE.md).
STATE: delivered.

## Summary

The owner asked (R-1/R-2) whether a scan for a K-run of one class could jump instead of stepping one byte, and by
how much. Three versions plus references were spliced into pcrec's own rendered cover artifact, changing only the scan
statement:
- A: today's text.
- B: the scalar jump, which probes the window's last byte and on a hit walks back to the rightmost miss and remembers
  the bytes it has checked.
- C: NEON blocks tested every K-15 bytes.
- C2: a lane-mask variant.
- B0: D-hors as the kit emits it.
- REFERENCE: neon_v's `neon2`.

Every version and every timed binary agrees with python3 `re`: 390,195 cases, 0 mismatches, guard pages on both
ends, ASan clean.

The headline at `\d{32}` (gcc-16, Mac, ratio to A):

| | random | English | dlog | hit-dense | near-miss |
|---|---|---|---|---|---|
| B | 0.034 | 0.032 | 0.067 | 0.29 | 0.004 |
| C | 0.050 | 0.044 | 0.013 | 0.34 | 0.033 |
| REFERENCE | 1.12 | 1.12 | 0.87 | 0.41 | 0.29 |
| B0 | 0.17 | 0.15 | 0.13 | 1.15 | 0.024 |

- **B alone closes the +13 % scan-site gap** by 33x, with no SIMD.
- **C beats B only by regime.** It wins dlog and nmi_short by 5-7x, and loses random, English and hit-dense
  by 1.2-1.5x and near-miss by 8x. So C as specified fails D147's bar against B.
- **The jump does not pay:**
  - at hit-dense against today's DFA run counter for a multi-range class (`\w{40}`: B 3.7x slower with pcrec's range
    predicate, 1.5x faster with a table);
  - for D-hors (B0) at every hit-dense cell (1.05-1.24x slower than A);
  - for C at short K (its stride is K-15).
- **No pcrec request.** B, C and C2 are kit row changes on the cover site.

## Premise

- `git rev-parse HEAD` = f7a55c08c044f8fb7068cb53e8e1b691991051c2 at start.
- neon_v's harness builds with gcc-16 (`classscan/render.sh` copies `dig_on.c`/`dig_neon.c` and runs neon_v's own
  `splice.py`; `build.sh` builds them).
- The `on` vs `neon2` scan-site loss reproduces with neon_v's own `drv.c`. Command: `classscan/time.sh $S/r g16 1
  premise`, output `classscan/out/premise1.txt`.
  - rand: 0.6431 vs 0.7255, **1.128** (neon_v 1.127).
  - eng: 0.7356 vs 0.8274, **1.125** (neon_v 1.126).
  - dlog: 0.865. nmi_short: 0.925.
- The STOP RULE was not met.
- R-4 (b): the default render of `\d{32}` has the same scan statement and `__body` as neon_v's `on` (diff: equal). The
  study's driver times the rendered A at 0.6435 against `on`'s 0.6429.

## Versions

Classscan.md §1-§2 has the full detail. Today's site:
- `\d{16,20,32}` are cover sites with the byte skip and verify.
- `\d{64}`, `\d{1000}` and `\w{40}` are NOT cover sites at the default width. The C15 `width-limit` is 32; they become
  cover sites at `--window-search-width=4095`. At the default width the incumbent is the DFA run counter.
- `[0-9a-f]{32}` is D-hors.
- **D-hors declines every `\d` site by HORS_MIN**, not by site kind. The digits' mass is 74,760 ppm, under the
  threshold of 145,822 (`tests/findings/default_ppm.tsv`). Hex is 284,434 and `\w` is 807,006, so both fire.
  Evidence: `--memfn=no-window-skip` removes the `sh[]` reads.

B0 is the kit's D-hors text transplanted to each cell. It is byte-identical to the native text at h32 and w40, and
both forms are timed there.

B differs from B0 in four ways:
- It verifies back to front.
- It resumes past the RIGHTMOST failure rather than at +1.
- It remembers the verified suffix.
- Its miss jump is the constant K rather than `sh[b]`. This last difference matters most (Findings).

C at K < 16 runs B, because its stride K-15 would be at most 0.

## Correctness

Classscan.md §3 has the proofs, covering:
- the leftmost result, through an invariant that no start in [pos, p) is good, plus an exclusion lemma;
- no over-read, including C's `r > last` guard;
- the back walk never going below p >= pos.

The differential test:
- **Oracle**: python3 `re`, over 6 classes (`\d`, `[0-9a-f]`, `\w`, 1-member, 255-member, empty) and K 1..70, 100,
  256, 1000. Inputs are random, run-boundary adversarial and near-miss, with pos placed inside runs. Commands:
  `oracle_gen.py`, then `oracle_test.c`, built with gcc-16 and with Apple clang. Output `classscan/oracle_run.txt`.
  - 390,195 cases × 5 versions × 2 guard-page layouts = 3,901,950 runs, 0 mismatches.
  - Apple clang ASan with exact-size heap copies: 0 mismatches, no report.
- **Mutants** (`mutants.sh`, output `mutants_run.txt`): 10 mutants, 9 killed and 1 equivalent, with the reason given.
  One harness defect was found and fixed: a quoted include had made every mutant survive.
- **Timed binaries** (`artcheck_all.sh`, outputs `artcheck_g16.txt` and `artcheck_clang.txt`): all 62 per compiler,
  0 failing.

## Timings

Classscan.md §4 has the method, all commands and the full grid (7 cells × 5-6 regimes × 7-11 arms). The runs:
- gcc-16 twice and Apple clang once, under the Mac suite lock (owner classscan, 22:16-22:23).
- Load 2.43-2.82; no batch was LOAD-SUSPECT.
- Between the two gcc-16 rounds, the median change in a ratio to A was 0.3 %.
- Raw outputs: `classscan/out/`. Tables: `classscan/out/tables.txt`.
- Under Apple clang the REFERENCE loss is 3 %, not 13 %. The loss is gcc-16's.

## Findings

Classscan.md §5-§6 has the full findings; this is the summary.

- **F-1.** The jump pays by 1-3 orders of magnitude where windows mostly miss. At K ≥ 64 it also beats the DFA run
  counter in every regime.
- **F-2. Where it does not pay:**
  - Hit-dense `\w{40}` against the DFA run counter when the multi-range predicate is used: B 3.7x slower, C 1.7x
    slower. With a table (BT/CT) both are 1.5x faster.
  - D-hors (B0) at hit-dense: 1.05-1.24x slower than A, because a hit steps one byte.
  - C at K 16-20, where the stride is 1-5.
  - Gains shrink at hit-dense in general: the best arm reaches 0.20 of A.
- **F-3.** B alone closes the scan-site gap, beating REFERENCE in every `\d{32}` regime.
- **F-4.** C beats B by regime only, so it fails D147 against B at real-site cells. The asm explains the gap: B and
  B0 run the same 10 instructions per 32 skipped bytes and differ 5x. B's next address is `p+K` and does not depend
  on a load. B0's next address goes through `sh[s[..]]`, a load feeding a load. C2's restart goes through `clz` of
  the loaded mask, about 28 cycles per window.
- **F-5.** C2 is the fastest arm at hit-dense and the slowest jumping arm elsewhere.
- **F-6.** B is 2-6.5x faster than D-hors where D-hors fires today. B does not need HORS_MIN: a rare set is B's best
  case.
- **F-7.** Delegation: B, C and C2 replace only the kit's cover scan statement. They read only K, the window's
  (uniform) set, pos, n and the leftmost contract. These are kit row changes, and **no pcrec request** is needed.
  Two facts are noted:
  - The kit relies on every window position holding the same set.
  - The width-limit keeps K > 32 off the cover site. That is main's decision.
- **F-8.** Multi-range classes want a table membership in the jumping forms.

## Open questions

Classscan.md §8 has these in full.
- **Q-1 (kit).** A B+C hybrid: B's probe, then C's block test on a probe hit. Measure it before any C row.
- **Q-2 (kit).** Does B's win hold for windows whose positions hold different sets?
- **Q-3 (main).** Should the cover width-limit be widened?
- **Q-4.** The Linux verdict.
- **Q-5 (kit).** A C2 whose restart is taken off the critical path.

## STATE AT HANDOFF

OWED: none

- Delivered and committed on lane/classscan. Validation is complete:
  - correctness: 0 mismatches;
  - timings: premise plus 3 grid rounds.
- Nothing is owed.
- The last ruling applied is **R-4** ((a) site, (b) A rendered, (c) D-hors fires/declines, B0 arm, B as reverse +
  remember). The rulings file was re-read before each commit and before this report.
- The Mac suite lock was released at the end of the timing (22:23).
- Two small out-of-scope edits went into this delivery's commit, both needed by the size check and the history-index
  rule:
  - `docs/design/memfn/CLAUDE.md` was already 12,345 bytes at the base, over its 12,288 limit. This lane moved the
    `plan_frame.md` entry to that directory's NOTES.md to fit its own line.
  - A one-line entry was added to `docs/dev/history/claude_md/docs__dev__lanes.md`.
