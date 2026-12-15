# spanspike report: precheck spike of the k = 1 find and the class-run skip (R-53 / R-54)

Lane spanspike (opus), 2026-12-15, branch lane/spanspike cut from lane/memfn-spans at d4bf8bb0a. A measurement spike, not
a design: no `src/`, `cli/`, `lib/` or `memfn/src` edits. Every arm is a mechanical text edit of pcrec's EMITTED C
(flipspike's method), answer-checked against today's artifact before any clock. **Every number below is MAC
(M1 Max, aarch64, gcc-16 -O2), directional only (D144 add. 1).** The Linux half is packaged, dry-run and handed to
main ("Linux job"). Evidence: `docs/dev/lanes/spanspike_evidence/` (`linux/` is the self-contained job the Mac also
ran; `mac/` holds the Mac outputs; `census_table.py`, `site_verdict.py` and `compare.py` read them).

## Summary

- **PREMISE TEST: PASSED.** At the tip, the stay and scan sites of the C1/C4 cells are still today's per-byte table
  or bitmap walks. Commands: `build/pcrec -p rx -o hb.c --pattern '[\x80-\xff]{2,4}'` and
  `build/pcrec -p rx --features all -o lar.c --pattern '^(?:(?:kern|...|cron)\.(?:emerg|...|debug)): (.*)$'`:
  - high-byte-run, the DFA byte-class start scan (hb.c line 171):
    `while (scan_position < subject_length && !rx_can_begin_match[subject[scan_position]]) scan_position++;`
  - logparse-atomic-removed, the VM span over `(.*)` (lar.c line 674):
    `while ((rx_span_cursor + 1 <= subject_length) && ((rx_class_bitmap3[(subject[rx_span_cursor + 0]) >> 3] >> ((subject[rx_span_cursor + 0]) & 7)) & 1)) {`
  - the same file's hybrid prefilter state `rx_s53` steps `[^\n]` one byte at a time, through a label dispatch, with
    no skip at all.
- **Answers:** every arm on every cell gives today's match count and span hash: 121 (cell, subject, arm) rows across
  two full runs, 0 mismatches. The kernel check covers 5.4M random cases, 0 mismatches.
- **The one form that carries the gains is a SWAR-then-memchr composite of the EXIT set (WM),** where |EXIT| <= 3
  or EXIT is one high-half range. This is the owner's negative-class view used as a FACT (look at the complement;
  if it is small, search for it).
  - Today/WM (Mac): logparse-atomic-removed x0.047 (21x), quoted-delim no-quote x0.187 (5.3x), high-byte-run x0.126
    (8x, sign-bit SWAR), quoted-delim on prose x0.557, pwd-strength-chain x0.749, json-constant x0.997 (tie).
  - One small loss: the `"[^"\n]*"` mid-run control, x1.045.
- **Plain memchr (M) alone loses on short gaps:** json x1.98, and the mid-run control x1.38. **The table-SWAR (WT) and the
  negative-class compare loop (N) lose everywhere they are not a tie.**
- **Skip-or-step by run length (R8/16/32): WEAK.** It is dominated by WM when |EXIT| <= 3. It loses x1.11-1.16 where
  its skip half is WT.
- **Crossover per run length (Mac, the kernel bench):**
  - Non-periodic runs: one-byte-exit SWAR pays from L = 1. The per-run exit mispredict, [OPT-3-RUNEND]'s hazard,
    costs the table step about 6 ns per run, which SWAR avoids. memchr pays from L = 32.
  - Periodic runs: SWAR pays from 12-24, memchr from 24-32.
  - In situ, the short-run cells do NOT reproduce SWAR's predicted win. json is predicted x0.74 at its site and measures
    x1.00 for the whole cell; the mid-run control is predicted x0.89 and measures x1.06. The kernel crossover is
    therefore an upper bound on the gain.
- **NEW finding (Tb):** replacing the VM span loop's bit-in-byte bitmap test with a 256-byte table, with no skip at all,
  gives x0.677 on logparse-atomic-removed, x0.862 on the doubled-word control and x0.913 on pwd. It is a form change
  in the VM's class test.
- **Today's skips earn their keep where they fire:** removing them (D) costs x1.16-x11.3. M2.1's 192 rule is an
  alphabet-size threshold set on one case in 2026-08 (§ Prior attempts). The census shows it admits the `\S+@\S+`
  stay site, whose median run is 3 bytes.

## Prior attempts

Searched: plan rows (`scripts/entry`), decisions.md, dev_journal.md, the lane reports, memfn/docs, docs/design/memfn,
opt3_dfa_scan_measurement.md, the classscan study (`$PCREC_TMPDIR/scratch/spanspike_cs.md`, the
lane/memfn-classscan note) and the source comment at `pick_skip_states` (src/gen/emit_dfa.c).

| prior | what was tried, outcome | why closed | does the reason apply here? |
|---|---|---|---|
| **M2.1 self-loop skip, the >= 192/256 rule** (dev_journal 2026-08-09 "M2.1 tail"; the `pick_skip_states` comment) | Up to 4 states per machine, forward and reverse, that stay on >= 192 of 256 bytes get a per-byte table skip loop ("SIMD-friendly", but scalar). Measured on ONE case, h (`.*=.*` over 1 MB of key=value): 128 -> 1423 MB/s, 11x | not closed; shipped | **The 192 rule's origin is an alphabet-size threshold, not a run-length measurement.** This spike measures the run lengths at its sites (`\S+@\S+`: median 3) |
| **M2.10, the live-byte fraction rule** (D13, journal 2026-08-09 "M2.10") | Eligibility as stay/live >= 75% (for `[01]*1[01]{8}`). Measured +40% on case f, then a REGRESSION: one reverse skip table, ~27% slower on that case (158.6 -> 118.7 MB/s) | reverted; the comment says do not retry without measuring the REVERSE machine | **Not re-run.** This spike touches FORWARD sites only. Reverse stay loops are left as emitted (xform.py header) |
| **[OPT-3] measurement** (docs/dev/opt3_dfa_scan_measurement.md §4, §7) | A shufti (SIMD) skip 7x faster per byte made the bench subjects 0.4-3.9% SLOWER: they skip ~0 bytes, and the setup is paid per entry. Its break-even sweep put the crossover at ~32-byte runs | "Not [OPT-SIMD]" for that loop | It applies: the same crossover reappears for memchr here (24-32 bytes). It differs in that this spike is scalar (D210) and includes SWAR, which has no per-call setup |
| **[OPT-3-RUNEND] (a)** (plan row; priced by lane parkmeas from opt3 §7) | The run-end skip from every self-looping state, priced at ~4 c/B minus one exit mispredict per run (runs of 2-6 bytes, ~19 c) = a net LOSS on non-periodic text | priced, never built (D77) | **Measured here for the first time.** The kernel bench shows the mispredict (table step: 1.55 ns/run periodic against 7.8 ns/run non-periodic at L = 1, about 6 ns, ~19 c at 3.2 GHz: it matches). In situ, short-run sites still lose with every skip form (at, dw, slp) |
| **flipspike (d), resumable scalar search** (docs/dev/lanes/flipspike_report.md on main) | An 8-byte SWAR mask kept across calls: x1.14-x1.5 slower on rare subjects | REFUTED; the closed walk-vs-V1 record | **Not re-run.** W and WM here are stateless per call: no mask is carried between calls, and they run only inside one run |
| **flipspike E, the skip from every seed state** | 100% recovery of K1's walk-stuck class | VALIDATED, carried by [FLIP-LOSSES] | Its cells are not re-measured here; they are R-54's first consumer (spans_arch.md) |
| **walk vs V1 / M64 / adatwin** (docs/design/memfn/walk_vs_v1_record.md) | 8-byte SWAR set search as the default for unknown subjects: refuted on real text (dense, predictable stops lose) | CLOSED, owner 2026-10-21; [MEMFN-SKIPSWITCH] BOONIES (no adaptive switching) | It applies to WT, a SWAR over an arbitrary table, which loses on every short-run cell here. R is a STATIC peel (step K bytes, then skip), not a mode carried across calls |
| **[OPT-NEG]** (plan row, Frank 2026-09-02) | Never built. Proposed `not-equal` (memchr for the unbounded `[^x]*`) and `not-in-small-set` (compare chains) bodies | not scheduled; its WITNESS is lossread C4 | **Measured here as arm N** (the compare-chain bodies), and its `not-equal` -> memchr half as M |
| **[OPT-A] memchr2/3 and the rare-byte pick**; flipspike (c) | flipspike (c): WEAK. It applies to 3 of 25 K1 patterns and recovers 45-61% on rare subjects; a scalar SWAR could not reach glibc memchr | not scheduled | **Here the memchr2/3 composition is a chunked, bounded glibc/libc memchr per exit byte.** It wins on long gaps (quoted-delim) and loses on json's dense `t f n` (gaps median 4), the same density cause as lossread C2 |
| **classscan study** (lane/memfn-classscan, Mac only, 2026-12-10) | A K-run window find (`\d{K}`, `\w{40}`): the scalar jump B was ~30x on text, but "hitdense" (runs that pass) lost for B0 x1.15-1.24 | a study, non-binding | A different site (a run of K, probed at its last byte). Its lesson, that the jump loses where runs pass, is the short-run result here |
| **K88 / [START-DENSE] first-position peel** (known_issues) | A seek whose expected skip is ~0 still pays its call. Candidate fix: check the first position before seeking. Not designed | D77 | **R's step phase is that peel, generalised to K bytes.** It helps json and qs only at K >= 16-32 |

## Cells and arms

**Cells** (`linux/cells.tsv`; compiled at the tip with `build/pcrec -p rx --features all`, sources committed in
`linux/src/`). **pcrec-bench is not present on this Mac** (`/Users/claude/pcrec-bench` does not exist). So the Mac
runs deterministic SYNTHETIC stand-ins (`linux/gen_subjects.c`, sha256-pinned in `linux/subjects.sha256`):

- `t-1m.syn`: 1 MiB of English-like prose with paired quotes, `(word)`, `k=v` and `a@b` tokens;
- `t-tail-txt-1m.syn`: the same prose with no quote byte;
- `t-hyb-logline-16k.syn`: one 16 KiB `kern.info: ...` line;
- `t-evil-match-60k.syn`: 61,440 random lowercase letters, the bench file's stated content.

The Linux job times the same synthetic bytes AND the real bench files.

| cell | role | pattern | site(s) reached (census) |
|---|---|---|---|
| hb | C1 loss (high-byte-run, vs x11.1) | `[\x80-\xff]{2,4}` | F1 byte-class start scan, EXIT = [0x80,0xff] |
| qd | C1 loss (quoted-delim-match, jit x4.0); on t-1m also the DEFAULT WIN of the skip over its deny | `(["'])(?:(?!\1)[^\\]\|\\.)*\1` | F1 VM first-class scan, EXIT = {", '} |
| js | C2 scan share (json-constant, vs x25.1) | `\b(?:true\|false\|null)\b` | F1 first-class-bounded scan, EXIT = {f, n, t} |
| slp | C2 scan share (sleep-benchmark, vs x3.2) | `(?i:sleep\s*?\(.*?\)\|benchmark\s*?\(.*?\,.*?\))` | F1 start scan, EXIT = {s S b B}; its six F2 stays are not reached |
| lar | C4 loss (logparse-atomic-removed, vs x18.7) | lossread's pattern, `...: (.*)$` | F3 VM span `[^\n]` and F4 hybrid label state `rx_s53` `[^\n]` |
| pwd | C4 loss (pwd-strength-chain, jit x3.3) | `^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s]).{8,}$` | F3 VM spans `[^\n]` (2 of 5 reached) |
| eq | NULL control (no site fires: layout and noise floor) | `.*=.*` (M2.1's case h) | its anchored stay is never reached on this subject |
| at | short-run control (an M2.1 site admitted by the 192 rule) | `\S+@\S+` | F1 start (`\S`), F2 forward stay `\S` (7 exit bytes) |
| dw | short-run control, VM | `\b(\w+)\s+\1\b` | F1 x2 start `\w`, F3 spans `\w` and `\s` |
| qs | mid-run control (an M2.1 forward stay) | `"[^"\n]*"` | F2 stay `[^"\n]`, runs 4-16 |

logparse-atomic (jit x1.97) has the same route stamps and subject as logparse-atomic-removed (lossread §3), so it is
not a separate cell. The json/dbnames choice: json, as its scan is a plain first-class site.

**Arms** (`linux/xform.py`). Each FORWARD site becomes `CUR = ss_K(subject, CUR, END)`, which returns the first
position whose byte is not in STAY (in EXIT), or END:

| arm | what |
|---|---|
| T | today: the emitted file, untouched |
| D | the skip's deny: the F1/F2 skip loop deleted, so the walker steps (F3/F4 have no skip today: D = T there) |
| Tb | today's loop as a 256-byte table through ss_K: separates the bitmap-to-table FORM change from any skip |
| N | the owner's negative-class approach as [OPT-NEG] bodies: a `!=` chain when |EXIT| <= 4, one range compare when STAY or EXIT is one range, else the table |
| M | memchr of EXIT: |EXIT| = 1 is plain memchr; for 2-3, a bounded composition (one memchr per exit byte per 256-byte chunk, each bounded by the best hit so far) |
| W | 8-byte SWAR: haszero per exit byte (|EXIT| <= 3), or the sign bit (EXIT = [0x80,0xff]); else WT |
| WT | 8-way unrolled table test, one branch per 8 bytes (any set) |
| WM | SWAR over the first 64 bytes, then memchr (|EXIT| <= 3); else = W. Added after the crossover showed W wins short and M wins long |
| R8, R16, R32 | skip-or-step by run length: step K bytes with the table, then the best skip (M, else W, else WT) |

The same arm is applied to every forward site of a cell. Reverse stay loops stay as emitted, since M2.10's regression
was on a reverse machine.

## Run-length census

The instrumented table arm (`-DSS_CENSUS`), one pass per subject. The full table is in `mac/census_table_mac.md`
and the raw histograms in `mac/census_mac.txt`. The run is the gap to the next EXIT byte (a start scan) or the stay
run (a stay/span site).

| cell | site | calls | median run | calls < 8 | calls < 16 | bytes in runs >= 64 |
|---|---|---|---|---|---|---|
| hb | 1 F1 | 1 | whole subject | 0% | 0% | 100% |
| qd (t-1m) | 1 F1 | 4,068 | 128-255 | 3% | 6% | 97% |
| qd (tail) | 1 F1 | 1 | whole subject | 0% | 0% | 100% |
| js | 1 F1 | 108,908 | 4 | 72% | 92% | 0% |
| slp | 1 F1 | 51,227 | 13 | 32% | 57% | 13% |
| lar | 1 F3, 2 F4 | 1 each | 16,372 | 0% | 0% | 100% |
| pwd | 1-2 F3 | 1 each | 61,439 | 0% | 0% | 100% |
| at | 1 F1 / 2 F2 | 203,459 each | 0 / 3 | 100% / 100% | 100% | 0% |
| dw | 1-4 | 631 / 805,413 / 204,103 / 204,102 | 1 / 0 / 4 / 1 | 100% | 100% | 0% |
| qs | 1 F2 | 2,862 | 9 | 18% | 100% | 0% |

**The crossover per run length** (`linux/xover.c`, the arms' own kernels from `xform.body`). A 1 MiB walk of runs of
L stay bytes plus one exit byte. `fix` = every run exactly L (periodic); `geo` = geometric runs of mean L
(non-periodic). Cost per run against the table step Tt, Mac: `mac/xover_mac.tsv`, `mac/xover_crossover_mac.txt`.
The crossover is the smallest L from which the arm stays cheaper.

| exit set | law | W | M | WM | WT | N | R8 / R16 / R32 |
|---|---|---|---|---|---|---|---|
| 1 byte (`[^\n]`) | fix | 12 | 24 | 16 | 16 | 128 | 48 / 48 / 64 |
| 1 byte | geo | **1** | 32 | **1** | 64 | 1 (-15%) | 32 / 32 / 32 |
| 2 bytes (`[^"']`) | fix | 24 | 32 | 24 | 16 | never | 48 / 48 / 64 |
| 2 bytes | geo | **1** | 32 | **1** | 64 | never | 32 / 32 / 32 |
| 7 bytes (`\S`-like; W = WT) | fix | 16 | n/a | 16 | 16 | n/a | 24 / 32 / 48 |
| 7 bytes | geo | 64 | n/a | 64 | 64 | n/a | 64 / 64 / 64 |

- At L = 1 the table step costs 1.55 ns/run periodic and 7.77 ns/run non-periodic. That difference is the exit
  mispredict [OPT-3-RUNEND] priced (~6 ns, about 19 c at 3.2 GHz).
- SWAR's one branch per 8 bytes avoids most of it, hence its crossover of 1 on `geo`.
- memchr's fixed call cost is 8.1-8.5 ns per run on the Mac.

**Per stay site (R1: the grain the kit's row decides at).** `site_verdict.py` prices each site's census histogram
with the `geo` kernel costs of its exit-set class (`mac/site_verdict_mac.md`). The in-situ cell result is beside it,
and it is the verdict where they disagree:

| cell / site | median run | predicted best (ratio to step) | measured cell, best arm | per-site verdict (Mac) |
|---|---|---|---|---|
| hb 1 | whole | W 0.22 | W 0.125 | SKIP (sign SWAR) |
| qd 1 (t-1m) | 128-255 | WM 0.30 | M 0.548, WM 0.557 | SKIP |
| qd 1 (tail) | whole | WM 0.19 | M/WM 0.187 | SKIP |
| js 1 | 4 | W 0.74 | W 0.995, WM 0.997, M 1.98 | STEP (the predicted win does not show in situ) |
| slp 1 | 13 | R32 1.07 | M 0.991 (M n/a at site 1; table) | STEP |
| lar 1, 2 | 16,372 | M 0.07 | M/WM 0.047 | SKIP |
| pwd 1, 2 | 61,439 | WM 0.07 | M/WM 0.749 (the backtracking dominates) | SKIP |
| at 1, 2 | 0, 3 | R 1.02-1.05 | table (no skip form) 1.01; W 1.36 | STEP |
| dw 1-4 | 0-4 | R 1.02-1.05 | Tb 0.862 (form, not skip); W 1.26 | STEP (take Tb) |
| qs 1 | 9 | W 0.89 | N 0.971, R16 0.975; WM 1.045, M 1.38 | STEP |

**Reading:**
- The crossover that holds in situ is about **a median run of 16-32 bytes**. Below a median of ~10, no skip form wins
  in situ on the Mac. W/WM tie at best (js) or lose (qs +4.5%, at +36% through WT).
- The kernel's "SWAR from L = 1" is an upper bound. A real site adds the call-in and call-out and the DFA's own
  dependency chain around it.
- The 192 rule admits short-run sites (at site 2, median 3). There a skip form other than today's table loop would
  lose. Today's own table loop still beats its deny there (at: D x1.44), because the loop is cheaper than the full
  DFA step.

## Mac results

**Regime** (D144 add. 1, directional only):
- Machine and build: Apple M1 Max, macOS, gcc-16 (Homebrew 16.2.0) `-O2`, not pinned (no taskset on the Mac), no
  perf counters. Load average 1.8-2.7, the box's idle floor.
- Method: run under `/Users/claude/pcrec/worktrees/.mac-suite.lock` (owner spanspike). Find-all with the bench's
  advance rule (`linux/drv.c`). Each arm: 3 rounds, round-robin over the arms, of 3 repetitions each >= 50 ms;
  the median of the round medians; one warm-up pass of T per cell.
- Noise floor: the NULL control `eq` (no site fires) has every arm at x0.995-1.005. Run 1 against run 2
  (`mac/cells_mac_run1.tsv`, without WM) moved by <= 2.1% on every cell except pwd (3.9%).

Ratio to today's arm T (lower is faster). T is in ns/B. File `mac/cells_mac.tsv`.

| cell (subject) | T ns/B | D | Tb | N | M | W | WT | WM | R8 | R16 | R32 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hb (t-1m) | 0.315 | 7.04 | 1.01 | 1.00 | 0.99 | **0.125** | 0.68 | **0.126** | 0.123 | 0.123 | 0.124 |
| qd (t-1m) | 0.563 | 6.50 | 1.00 | 1.20 | **0.548** | 0.597 | 0.85 | 0.557 | 0.567 | 0.579 | 0.603 |
| qd (tail) | 0.311 | 11.32 | 1.00 | 1.50 | **0.187** | 0.318 | 0.69 | **0.187** | 0.195 | 0.188 | 0.187 |
| js (t-1m) | 2.242 | 1.33 | 0.98 | 1.87 | 1.98 | 0.995 | 1.17 | 0.997 | 1.34 | 1.12 | 1.02 |
| slp (t-1m) | 0.823 | 3.25 | 0.98 | 3.41 | 0.99 | 1.42 | 1.41 | 1.42 | 1.34 | 1.22 | 1.11 |
| lar (logline) | 0.925 | 1.00 | 0.677 | 0.676 | **0.047** | 0.152 | 0.455 | **0.047** | 0.048 | 0.048 | 0.048 |
| pwd (evil-60k) | 3.464 | 1.00 | 0.913 | 0.918 | **0.749** | 0.777 | 0.864 | **0.749** | 0.756 | 0.755 | 0.761 |
| eq (t-1m) NULL | 0.084 | 1.00 | 1.00 | 1.00 | 1.01 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| at (t-1m) | 1.953 | 1.44 | 1.02 | 1.01 | 1.01 | 1.37 | 1.36 | 1.36 | 1.16 | 1.16 | 1.16 |
| dw (t-1m) | 4.193 | 1.16 | **0.862** | 0.862 | 0.862 | 1.26 | 1.26 | 1.27 | 1.02 | 1.02 | 1.02 |
| qs (t-1m) | 0.140 | 1.36 | 0.976 | 0.971 | 1.38 | 1.06 | 1.04 | 1.045 | 1.32 | 0.975 | 0.990 |

- Where an arm's form does not apply to a site, the site runs the table. So N/M are the Tb table at at/dw, and M is
  the table at hb.
- `forms` in the TSV names each site's actual form.

**Regimes:**
- **Long runs / rare exits** (hb, qd tail, lar, pwd, qd t-1m): WM or M wins x1.3-x21. The C1/C4 losses move most.
  Scaled (an inference across machines and subjects, not a measurement): lar's x18.7 against vectorscan would become
  about x2.1 (the bench's pcrec 12,805 ns x 0.047 ≈ 600 ns, against vs's 286 ns), and high-byte-run's x11.1 about
  x1.4.
- **Short gaps / dense exits** (js, slp's start, at, dw): no skip form wins. Plain memchr is a large loss (x1.98).
- **Mid runs** (qs, median 9): the per-byte forms tie, and WM is +4.5% (a loss beyond the 1% floor: see Verdicts).

## Linux job

**Where:** `docs/dev/lanes/spanspike_evidence/linux/`, self-contained (`150-kit-spanspike-timing`'s header):
- `src/` holds the emitted C of the 10 cells at d4bf8bb0a. `xform.py` builds the arms, and every generated arm source
  is checked against `arms.sha256`, the Mac's manifest, so both boxes compile byte-identical C.
- `gen_subjects.c` builds the synthetic subjects, checked against `subjects.sha256`.
- Also in the directory: `drv.c`, `gen_xover.py` + `xover.c` (the crossover kernels with their own 5.4M-case kernel
  check) and `job.py`, the runner.
- It also times the bench's real files from `/home/pcrec/projects/pcrec-bench/bench/capability/throughput/`
  (`t-1m.bin`, `t-tail-txt-1m.bin`, `t-hyb-logline-16k.bin`, `t-evil-match-60k.bin`; rows `:bench`) when present.
- Linux-only behaviour: it pins with `taskset -c 7`, adds `perf stat -e cycles:u,instructions:u` per (cell, arm) over
  the calibrated pass count, and checks every arm's answer against T BEFORE any clock (a mismatch is RED).
- It writes `build/spanspike/out/{cells_linux.tsv, census_linux.txt, xover_linux.tsv, arms_linux.sha256}` in the
  checkout (gitignored). The TSV columns are the Mac's, plus `cyc_per_pass` and `ins_per_pass`.

**Queue command** (from `/home/pcrec/projects/pcrec`, once lane/spanspike's evidence directory is in that checkout,
i.e. after the merge):

    scripts/boxqueue add --name 150-kit-spanspike-timing docs/dev/lanes/spanspike_evidence/linux/150-kit-spanspike-timing

- Declarations: TIMING; `idle-ok`; `cap 3600`; `est 900`; `patience none`; `expect done=1 lines=^job: DONE rows=`.
- `--ready`: the s3 timing job's quiet gate (no running queue job, no box-lock holder, load1 < 2.0 on two samples
  >= 55 s apart).
- To run from another checkout, edit the queued copy's `TREE=`, or export `SPANSPIKE_TREE` /
  `SPANSPIKE_BENCH` / `SPANSPIKE_CC` where the queue passes the environment.

**Expected wall: about 10-15 min.**
- The Mac took 6 min: cells 2 min including builds, the kernel bench 3 min, 11 (cell, subject) pairs x 11 arms.
- Linux adds about 10 bench pairs and one `perf stat` run per (cell, arm).
- The cap (60 min) leaves room for 4x.

**Dry run on the Mac** (the brief's check that the first Linux run cannot fail on a path):

    SPANSPIKE_TREE=/Users/claude/pcrec/worktrees/spanspike SPANSPIKE_CC=gcc-16 PCREC_TMPDIR=/var/tmp/pcrec-claude \
      bash docs/dev/lanes/spanspike_evidence/linux/150-kit-spanspike-timing --dry-run

It printed:
- `dry: job: machine=linux cc=gcc-16 ... pin=False perf=False`
- `dry: job: DONE rows=2 problems=0`
- the NOTE that no bench subjects exist on the Mac
- the declarations; rc 0.

That pass built and answer-checked cell `lar`, arms T and M, at one repetition, including the arm-manifest and
subject-sha checks. The full job (every cell and arm, plus the kernels) is the same `job.py` that produced the Mac
numbers above.

**Compare script** (reads both TSVs; prints per cell each box's ratio to its own T and the Linux/Mac quotient, the
architecture difference; bench rows are matched to their synthetic Mac twin, marked `~`):

    python3 -I docs/dev/lanes/spanspike_evidence/compare.py docs/dev/lanes/spanspike_evidence/mac/cells_mac.tsv build/spanspike/out/cells_linux.tsv
    python3 -I docs/dev/lanes/spanspike_evidence/compare.py --xover docs/dev/lanes/spanspike_evidence/mac/xover_mac.tsv build/spanspike/out/xover_linux.tsv

**What to look for across the architectures:**
- glibc's AVX2 memchr against macOS's libc memchr: M's fixed cost and its 24-32 byte crossover.
- Zen 4's mispredict penalty against the M1's: the `geo` table-step cost at L = 1.
- The SWAR ctz path.
- The bitmap-to-table change (Tb), which may be a Mac-only gain (load-use and shift costs differ).

## Verdicts

Mac only, directional (D144 add. 1). The Linux job is owed to main, not to this lane. Regimes: LONG = runs or gaps
>= ~32 bytes (hb, qd, lar, pwd); SHORT = a median < ~10 (js, slp start, at, dw); MID = qs (median 9, runs 4-16).

- **memchr / memchr2 / memchr3 of the EXIT set (M): VALIDATED for LONG, REFUTED for SHORT.**
  - LONG: lar x0.047, qd-tail x0.187, qd-t-1m x0.548, pwd x0.749.
  - SHORT: js x1.98.
  - MID: qs x1.38.
  - Kernel crossover: 24-32 bytes; a ~8 ns call per run on the Mac. It must not be the form on its own.
- **8-byte SWAR (W): VALIDATED for exit-byte (|EXIT| <= 3) and sign-bit sets; the table SWAR (WT) is REFUTED.**
  - W: hb x0.125, lar x0.152, qd-tail x0.318. It ties SHORT (js x0.995) and MID x1.06.
  - WT (any set): loses every SHORT cell (at x1.36, dw x1.26, slp x1.41). It wins LONG only where W and M win far
    more.
  - WT is the closed walk-vs-V1 shape: dense, predictable stops.
- **The owner's negative-class approach: VALIDATED as the FACT, REFUTED as the loop body.**
  - As a loop body ([OPT-NEG]'s `!=` chains, arm N), it is slower on every start scan: qd x1.20/x1.50, js x1.87,
    slp x3.41. It ties as a range compare (hb x1.00). On the spans (lar x0.676, pwd x0.918) it gains exactly what
    Tb gains, i.e. leaving the bitmap test, not the negation.
  - As the fact ("the complement is <= 3 bytes, or one range"), it is exactly what selects the M/W/WM forms that
    carry every large gain here (lar's `.` = `[^\n]` is the owner's example).
- **Skip-or-step by a run-length condition (R8/R16/R32, a static peel): WEAK.**
  - It follows the skip on LONG cells (lar x0.048, qd-tail x0.19).
  - It cuts the SHORT loss of plain memchr (js: R32 x1.02 against M x1.98) and nears even on MID (qs R16 x0.975).
  - It loses x1.11-1.16 where its skip half is WT (at, slp). R8 loses js x1.34 and qs x1.32.
  - Where |EXIT| <= 3 it is dominated by WM, which needs no step phase.
  - **The measured crossover for the row's condition:** in situ about a median run of 16-32 bytes; in kernels, SWAR
    from L = 1 (non-periodic) or 12-24 (periodic), memchr from 24-32. The per-site table above is the R1 grain.
- **NEW, WM (SWAR for 64 bytes, then memchr; |EXIT| <= 3): VALIDATED for LONG and SHORT, one MID loss.**
  - Best or within 1% of best on hb, qd x2, lar, pwd and js.
  - qs x1.045 (+4.5%, above the 1% floor) is a regime that LOSES. Under `flip-recovery-bar` this is brought to the
    owner BEFORE any condition narrows the row: discuss whether a MID-run M2.1 stay keeps the table loop.
- **NEW, Tb (the VM span loop's bitmap test as a 256-byte table, no skip): VALIDATED (Mac).** lar x0.677, dw x0.862,
  pwd x0.913. It does not regress any cell (hb, qd, js, slp x0.98-1.01). A VM class-test form change, worth its own
  look; Linux will say whether it is architectural.
- **Today's skips against their deny: CONFIRMED.** Every reached skip beats stepping: x1.16 (dw) to x11.3 (qd-tail).
  So R-54's delegation of M2.1 must keep a per-byte table loop as its SHORT-regime form.
- **STOP-rule check:** no arm needed forcing to be answer-identical; the premise held.
  - The C1/C4 cells still walk byte by byte at the tip; their absolute Mac ns/B (hb 0.315, lar 0.925) is the scale
    of the losing bench ratios.
  - No competitor was re-run here, so "still losing" rests on lossread's 12-13 window and the unchanged emitted loops.

## STATE AT HANDOFF

- STATE: done.
OWED: none (the Linux job is handed to the manager below; it is not a queue key this lane owes).
- Last ruling applied: **R1** (manager, 2026-12-15: crossover reported per stay site; DIS-2 C / DIS-3 / DIS-6 A FYI).
- Branch: lane/spanspike. Evidence: `docs/dev/lanes/spanspike_evidence/` (`linux/` the job, `mac/` the Mac outputs).
  The scratch build trees `$PCREC_TMPDIR/scratch/spanspike/` and `build/spanspike/` (gitignored) are disposable.
- OWED to main, not to this lane: queue `150-kit-spanspike-timing` on the Linux box (command above), then run
  `compare.py` on the two TSVs for the per-cell Mac/Linux architecture table. Verdicts become Linux verdicts only then.
- Not done, by scope:
  - reverse stay sites (M2.10's regime);
  - SIMD forms (D210: optional, not measured);
  - the DIS-1..6 seam (spans_arch.md);
  - the other 12 of the 22 capability start-scan patterns;
  - per-site timing inside multi-site cells. Every multi-site cell reached only short-run sites, all STEP; the per-site
    verdict there comes from the census priced by the kernels.
- Caveat: the Mac subjects are synthetic stand-ins (pcrec-bench is absent on this Mac). The Linux job's `:bench` rows
  are the real files.
