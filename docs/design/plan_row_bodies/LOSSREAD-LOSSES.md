# LOSSREAD-LOSSES: where the 2026-12-13 competitor-loss findings live in the tracker

Source: docs/dev/lanes/lossread_report.md (lane lossread, 2026-12-13; bench window 12-13, pcrec pin 8ebbb8813,
capability@0.4, ratio = pcrec / engine, so x2.0 means pcrec takes twice as long). This file is the tracker side of
that report: a map from each loss class and suggestion to the rows that now carry it, plus the facts that fit no
single row. CAPTURE ONLY (owner 2026-12-13: "let's stay focused on our plan. I just want to make sure it's all
captured"): nothing here schedules work or declares a trigger fired. The row that names this file is [DENSE-NOTES].

## Facts that fit no single row

- Regime: the large regime is FIND-ALL (all non-overlapping matches, match_api section 3.1). Since [B92] vectorscan
  `block-som` counts non-overlapping leftmost spans too, so its ratios are real find-all speed contrasts (two
  caveats: no captures, leftmost-longest semantics). Cells earlier set aside as "vectorscan boolean grain"
  (tailcomp class A; docs/dev/optloop/targets_2026-10-26.md "How to read the numbers") are now real losses against
  the block-som arm, high-byte-run x11.1 being one. The reading rule's dated note is in targets_2026-10-26.md.
- Size: 31 of 140 pattern x regime cells lose to at least one engine (62 engine-cells). Four more engine-cells exceed
  1 but are excluded because the engine gave up or answered WRONG (trim-nested-star large: re2 wrong, jit gave up;
  evil-alt-nested large: jit gave up; datefinder large: vectorscan wrong).
- Stability: pcrec's own median on each of the 31 cells moved at most +-3% across the 11-24, 12-09 and 12-13
  records (exceptions base10num-near-miss x1.122 and phone-list-nested-plus x1.134, both near-noise): standing
  losses, not noise.
- No pcrec WRONG answer. The record's 10 `did-not-match-as-expected` rows are all `email-nested-plus` with "no
  expectation exists" (an oracle gap, on the pcrec-bench side, which pcrec does not write). The 15 give-ups are the
  known `PCREC_ERR_FRAMES` cells (`dup-param-detect`, `date-nested-plus`; K136 and its siblings).
- Not read / not measured: capability x pcre2-interp (deadline-skipped 12-13; only a 10-19 record), Oniguruma and
  TRE (10-19 records only); every winner mechanism is inferred from timing shape (no competitor source read);
  cycles and branch misses not taken (cachegrind counts instructions only, so restart-bound cells understate wall
  time); valgrind does not run AVX-512, so libc memchr ran its AVX2 variant.
- Loss mass (sum of log2 of each cell's worst ratio): C2 23.37, C3 9.17, C4 7.89, C1 5.49, C5 5.22, C7 4.20, C6 2.88;
  total 58.2. Suggestion ranking by mass/size: multi-position filter 9.6, K181 6.1, spans 3.9, datefinder
  3.5 / 2.6, caret 1.0.

## Class and suggestion map

| class (cells; worst) | cause | row(s) carrying it |
|---|---|---|
| C2 (11; vs x25.1 json-constant) literal / literal-set search, one-byte filter | candidate found by one byte, restart at every hit | [OPT-A], [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD], [CAND-SPAN], [OPT-SIMD] (suggestion 1; kit design: memfn/docs/requests.md R-53), policy question [SIMD-DEFAULT] |
| C1 (2; vs x11.1 high-byte-run, jit x4.0 quoted-delim-match) | scalar class-table start scan, 22 of 70 capability patterns | the same rows (k = 1 case of suggestion 1); [OPT-SIMD]; [SIMD-DEFAULT] |
| C3 (2; re2 x35.7 iso8601, vs x16.1 email-owasp) | `one-attempt` decline before a leading unbounded loop | K181 (suggestion 2), [OPT-REVEND] (end-reject half) |
| C4 (4; vs x18.7 logparse-atomic-removed) | class run walked one byte at a time; the hybrid prefilter and the VM walk the line twice | [PRIME-SPAN], [SPAN-ISEL] (both UNSCHEDULED), [OPT-NEG], [OPT-SIMD-REVWALK] (suggestion 3) |
| C5 (2; rust x9.96 datefinder-alternation) | hybrid 1,094,976 B over the 1,000,000 cap, VM tries ~990 branches serially | [FIT-RUNG-ORDER] (option a), [ENG-ISL-S2] (option b), [OPT-ALTHASH] (suggestion 4) |
| C6 (2; vs x5.7 concat-sqli) | one `^` arm forces the attempt route | [ENG-ABS-CARET], [MATCH-SPLIT] (suggestion 5) |
| C7 (8 cells, x1.2-x2.0, not diagnosed) | residual constant factors | [DENSE-NOTES] note; re-read utf8-lead-no-cont after a k = 1 kernel (suggestion 6) |

Per-loss diagnoses 1-15 map by class above; each row's witness line names its pattern, ratio and engine. Cells
and ratios per pattern are in lossread_report.md "Loss table" and "Per-loss diagnosis" (instruction counts by
cachegrind per cell in docs/dev/lanes/lossread_evidence/).
