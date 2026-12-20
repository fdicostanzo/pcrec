# CRITIC HARNESS: flipcand-unit4 (r258)

## Findings

### HARNESS-1 — no COMPARISON VERDICT (V1-V4) is computed; V1 INVALID is never checked (CONFIRMED, design)
- timing.py main() (lines 206-241) writes per-regime population lines and one per-layer representative line, then
  `TIMING DONE`. Nothing maps them to the design's V1..V4 ("COMPARISON VERDICT, first match"): the reader must combine
  five population regimes + a pooled representative line by hand. V1 (arm B's emit diff moves bytes OUTSIDE the axis)
  has no check at all: the only emit comparison is `ba == bb` (line 126/166, rx.c only) deciding same-bytes. Drill (F)
  "B1's emit diff also moves the landmark entry" would be timed and printed as PASS/LOSE, never INVALID.
- Repro: read lines 120-139 and 206-241; constructed run in `vsim/vsim.py` (verdict block exec'd on built pop.tsv rows)
  prints regimes + `TIMING DONE`, no V-line.
- Fix shape: a V-line computed from the recorded rows (V2 if any scalar regime LOSE/UNDECIDED, V3 if >=1 PASS, V4 if
  all NEUTRAL), plus a V1 pre-check per mover: diff A vs B and assert every hunk is the PRE-site context clause (e.g. the
  hunk lines all contain the `&& (cand >= w && subject[cand - k] ...` shape; on the 5 rep movers I checked, the diff is
  exactly 2-4 lines, one PRE line, rx.h identical). Effort S. Blast: the unit's landing decision.

### HARNESS-2 — a regime with ZERO timed cells reads NEUTRAL, and a run where perf/gcc fails everywhere ends `TIMING DONE` all-NEUTRAL (= V4 STOP by the design's table) (CONFIRMED, maintenance/design)
- `regime_verdict([])` returns 'NEUTRAL' (line 77-81). PERF-FAIL/BUILD-FAIL rows are 4 fields: population writes a
  `POP-INCOMPLETE` line but drops the cell from its regime (line 214-215); REPRESENTATIVE failures are skipped with no
  line at all (line 232: `len(t) < 9 ... continue`). Exit is rc 0, last line `TIMING DONE`.
- Repro: `python3 -I harness/vsim/vsim.py TREE OUT` (scenario perf-unavailable: every timed cell PERF-FAIL) prints all
  five regimes `NEUTRAL (0 cells ...)`, `representative scalar: NEUTRAL (0 cells)`, `TIMING DONE`. Expected: the run
  is INCOMPLETE/invalid, never a decidable regime. `--dry-run` (lines 187-193) probes neither perf (paranoid level,
  `<not supported>`), gcc, nor one compile, so a box misconfiguration is first seen as this all-NEUTRAL file.
- Fix: a regime/layer with 0 cells or any FAIL row -> `INCOMPLETE` (outranks every verdict), nonzero exit; dry-run
  runs one perf + one compile. Effort S.

### HARNESS-3 — the REPRESENTATIVE set is not the design's: the spike's K3 representatives are absent, `lkb-pos` runs on subjects with no `item done`, and representative cells have no regimes (CONFIRMED, design)
- Design "THE METRIC PER CELL KIND": REPRESENTATIVE = "the spike's representatives and the bench cells", cycles:u.
  timing.py representatives() (lines 142-150) = every lookflip pattern + `(?<=item )done`; the K3 representatives of
  flipspike_report.md ("Representatives: K3 `(?<=abc)z`, `(?<=aaaa)x`, `(?<=ab)c+`, `(?<=a[bc])x`, `x(?<=ax)`,
  `(?<=ab)(?<=b)c`") — the ones G2's "48% on 5 of 6 representatives" target reads — get NO cycles cell.
- lkb-pos is a pcrec-bench SYNTAX cell (bench/syntax; the spike ran it on syntax `t-256k.bin` and
  `t-lka-dense-256k.bin`); timing.py feeds it the 14 LOOKFLIP throughput subjects: `grep -ao 'item done'` count is 0 in
  all 14. Its only mover effect measured is a PRE filter that never sees a full context, not the jitloss cell.
- Representative subjects are the bench's fixed throughput files; the design's five regimes (rare/dense/lit/random,
  512-byte chunks) are not applied (no chunk argument on line 169-171), and rep_all's verdict pools every pattern x
  subject into ONE line per layer (line 236-240), so no per-regime representative verdict exists.
- Of the 21 representatives, only 5 move (my compile check, below): grow-lb-a300, grow-lb-alnum36, reach-dense,
  run-lb-ab-c, lkb-pos; `run-nlb-ab-cd4` (named by the design) is same-bytes (expected: a negative lookbehind).
- Effort S (add the spike's six + lkb-pos on syntax subjects; regime the rep cells). Blast: the G2/representative reading.

### HARNESS-4 — the answer check is A-vs-B only, does not gate the verdict, and is vacuous in most generated regimes (CONFIRMED, answer-check weakness)
- `ans = 'same' if oa == ob` (line 137, 182) compares the driver's `count checksum` between arm A run 1 and arm B; no
  libpcre2. An ANSWER-DIFF cell still enters its regime's verdict (vsim scenario 2: a RECOVERED cell with ANSWER-DIFF
  makes regime dense PASS); `answer diffs` is only a count line.
- The generated subjects rarely contain matches: replica run (`harness/pipe/pipe.py`, no perf, the code's own
  compile_arm/subjects) on two population movers: `(?<=item )done` 0 matches in all 8 regime cells; `(?<=abc)z` matches
  only in lit (329 / 325 chunked), 0 in rare, dense, random. An OVER-checking filter (the answer-level risk) cannot
  show as ANSWER-DIFF where there is nothing to lose.
- Fix: an ANSWER-DIFF makes the comparison INVALID (or a STOP line); answers are not this instrument's main job, but the
  line should not count a wrong artifact as a recovery. Effort XS.

### HARNESS-5 — a worker exception is late and loses the run: the pool waits for all remaining keys, then dies with no rep phase and no verdict (CONFIRMED by code, maintenance)
- `run()` has `timeout=600` (line 35): a TimeoutExpired (or any exception) in pop_one surfaces at `fu.result()`
  (line 200) inside `with ThreadPoolExecutor(6)`; `__exit__` = shutdown(wait=True, cancel_futures=False) runs EVERY
  queued key to completion first, then the traceback ends the script: pop.tsv holds only keys before the failing one
  (later results are computed and discarded), rep.tsv/verdict.txt never written. The traceback names the command (it
  carries the key's path), so the unit is nameable, but hours are spent first.
- rep_all's re-run path: a None from perf in the re-run lists reaches `sorted()` in cell() (line 64) -> TypeError, the
  whole rep phase dies (the None guard on line 173 covers only the first round).
- The compiler runs without scripts/watchdog (no memory cap) — the census patterns are corpus patterns, so low risk.
- Fix: catch per key -> a `key ERROR <exc>` row; guard the re-run like the first round. Effort XS.

### HARNESS-6 — rule 1's first round is not reported; representative instructions:u is not reported; "every ratio above 1.000 is listed" is only counted (CONFIRMED, doc/design)
- Design rule 1: "the first round is reported, never pooled". rep_all overwrites a1/a2/bl with the re-run (lines
  177-180); the first round's numbers and spread are lost (only a `(rerun)` tag survives, and the verdict block strips
  it, line 236).
- Design "REPRESENTATIVE cells ... their instructions:u is reported, never judged": the instructions:u perf on line 172
  keeps only stdout (`[1]`); the count is discarded.
- Design "Every instructions:u ratio above 1.000 is listed in the report": verdict.txt prints a count and "(listed in
  pop.tsv)", i.e. the reader must filter pop.tsv. Population cells also never get rule 1's re-run (lines 131-136) —
  harmless while instructions:u is deterministic, but an A/A > x1.044 there is final UNDECIDED without the re-run.
- Effort XS each.

### HARNESS-7 — what is timed is the whole process (ld.so, fopen/fread of the subject, printf), and B always runs after A1, A2 (SUSPECTED, speed-fidelity)
- perf stat wraps the driver process (line 55): instructions:u/cycles:u include dynamic loading and the 200 KB..1 MB
  fread. Shared by both arms, it adds a constant to numerator and denominator and pulls every B/A toward 1.000, i.e.
  toward NEUTRAL against the x1.044 floor (reps=1 for the population, 3 for representatives; on the 1.5 KiB
  `tp-abrun-*` subjects the constant dominates). The census used the same driver, so it is CONSISTENT with the census
  reading, but whether a real per-scan x1.05 survives depends on the constant. Confirm: `perf stat -e instructions:u`
  of the driver on an empty subject file vs a 200 KB one (a timing run: not done by me).
- Representative order is A1 x5, A2 x5, B x5 serially (lines 169-171): a monotonic drift (thermal, a neighbour) hits B
  hardest; A/A sees only the A1->A2 half. Interleaving (A,A',B per round) removes it. Effort XS.

### HARNESS-8 — no per-arm provenance in the records: an arm-flag swap or a changed rep count is invisible in the output (CONFIRMED by code, maintenance)
- pop.tsv/rep.tsv record numbers and the verdict string only; neither the arm flags, the artifact hash, nor reps. Plant
  "swap ARMS A/B" inverts every ratio (LOSE<->RECOVERED) with no trace in the output; plant "halve B's reps" turns every
  cell into ~0.5 RECOVERED, again with nothing recorded. The verdict reads the recorded t[7] (line 220), never
  recomputes it from A1/A2/B, so a corrupted verdict column is also unchecked. Fix: record sha256(rx.c) per arm and
  assert arm A's equals a `--harness=no-landmark-ctx` compile (the identity the design claims); recompute verdicts from
  the numbers. Effort S.

### HARNESS-9 — "6 workers each pinned to its own core" is not what the code does (CONFIRMED by code, nit)
- The core is fixed at SUBMISSION (`1 + i % 6`, line 198), not per worker; with ~80% of keys same-bytes (finish in a
  compile's time) a free thread picks up key i+6 while key i is still timing, so two perf'd processes share a core.
  instructions:u per process is unaffected by sharing, so this is a doc/claim mismatch, not a number risk. Compiles are
  unpinned; the rep phase (core 7) starts only after the pool ends, so no core-7 collision. Fix: pin per thread
  (threading.local / a core queue). Effort XS.

## PROBED-AND-HELD

- ARM A IDENTITY on the representative set: 21 patterns (20 lookflip .rx + `(?<=item )done`) x {scalar, `-fmemfn-simd`}
  = 42 cells: SUBJECT `--memfn=no-pres-ctx` == BASE default (rx.c + rx.h, abi digits normalized on abi lines) 42/42,
  rc 0/0/0 everywhere (126 pcrec invocations, timing.py's exact flags `--features all -p rx`). So arm A = "main at
  unit 4" holds on the SIMD layer too (the coordinator's sweep did not cover `-fmemfn-simd`). ONE axis: B vs A diffs
  on the 5 movers are 2-4 lines, the one PRE `return cand` line, rx.h identical (axis-local on this set).
- POPULATION key set: census.tsv filter `dfa`/`vm` gives exactly 555 rows (also 364 dfa/dfa, 649 vm/vm, 150 ERR);
  flags only `i` (11 rows, prepended `(?i)` to the pattern-esc form) and enc empty / byte / utf8 (492 / 28 / 35 incl. the 11 `i` rows).
  Mapping to the coordinator's movers.tsv: 529 of 555 are corpus patterns, 111 of those move -> ~80% same-bytes
  (NEUTRAL by construction, excluded from regime counts, as the header says).
- PIPELINE replica (no perf; timing.py's own compile_arm/subjects/population exec'd from a copy, 8 pcrec invocations):
  4 keys compile both arms, gcc builds, `--pattern-esc` decodes `\\d` / `\\xc3` correctly; two same-bytes, two movers;
  driver answers A == B in all 16 regime cells. Subjects: generated once per key from census t[6] seeded by the key and
  SHARED by both arms (one file per regime); the generator equals hand_cells.py's (diffed by eye: identical regexes,
  N=200000, ASCII-only alphabets, so `.encode()` vs text write gives equal bytes).
- VERDICT CODE vs FROZEN RULE (drill/drill.py; my rule written from the design text first): 13 constructed cells,
  code == design 13/13: (G) A/A 1.05 -> re-run 1.03, B 0.94 -> RECOVERED; outlier in B / in A1 -> NEUTRAL; bimodal
  B 3-low/2-high NEUTRAL, 2-low/3-high LOSE; A/A exactly 1.044 (1044/1000 and 2088/2000) is NOT above -> proceeds;
  B exactly x1.044 -> NEUTRAL; re-run still 1.05 -> UNDECIDED; LOSE inside IQR -> NEUTRAL; one-run instructions LOSE/
  RECOVERED; ref = first A set only. MED = x[2], IQR = x[3]-x[1], one run IQR 0: as frozen. Regime order LOSE >
  UNDECIDED > PASS > NEUTRAL: (A) one RECOVERED + one LOSE -> LOSE; UNDECIDED+RECOVERED -> UNDECIDED. Re-run reads
  ONLY the re-run (A/A pair AND B re-run together), never pooled: holds (reporting gap is HARNESS-6).
  Drills (C)/(E) are other comparisons (E, end-of-go), out of this script; (D)/(F) depend on the missing V-line
  (HARNESS-1); (B) holds by construction (rep cells judged on cycles only).
- REGIME SET (population): exactly rare, dense, lit, random, chunk512 (chunk512 = the four subjects cut at 512, four
  cells per key), every verdict line prints all five. D210: `-fmemfn-simd` verdict is printed `[report only, D210]`
  and is a separate line; nothing reads it into a decision.
- `--dry-run` reads census + bench dirs only (no compile, no perf): "555 population keys x 8 regime cells ... 21
  representative patterns x 14 subjects x 2 layers". Verdict reads the RECORDED pop.tsv/rep.tsv rows, not a live
  recomputation (ratios and verdict strings as written).
- Witness lengths: patterns 1 (`#`) .. 36+ bytes (grow-lb-alnum36); subjects 1,536 B .. 1 MiB (bench), 200,000 B
  (generated); constructed drill lists of 1 and 5 runs.

## End

CRITIC COMPLETE
