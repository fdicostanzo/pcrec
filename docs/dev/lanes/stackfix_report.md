# stackfix: the fixes of reviews r302, r303 and r304 on lane/landstack3

(The 2026-11-07 lane of the same name: `stackfix_1107_report.md`.)

## Summary

All FIX-NOW and DOC items of the three reviews are done, and `cfgfrom` (K213) has its sabotage row. No emitted artifact moved and no wrong answer was found. One new defect is filed and not fixed, K222: an allocation that fails inside the search-code kit reads as an internal error (the kit owns the file).

## What was built

**r302 (possessify.c).** F2: three witnesses, answers from libpcre2, in tests/possessify/k206.rxt, and three rows (S5059 to S5061). F3, F4 and the first two of F5: an item with no position costs four words (`bs_empty`), the survey prints its own work record, the check of `--emit-ir` and the gate limit are held by cells of tests/resource 1i (S5062 to S5064; S5033 re-anchored). One helper, `ps_end`, presets every all-bytes summary. F6 and F7 are comments and the limits.def text.

**r304 (compile.c).**
- UNROLL-1, at the class: an arrival that carries an allocation failure or an internal error ends the compile at the top of the FAIL landing (`FIT_L_BROKEN`), before the late ladder, the probe or any rung reads it. `internal` is a new label. alloc_check now holds the TEXT for every witness, and W9 reaches the probe; W9 internal plants 60 internal errors on each of two routes.
- That stricter check found two more texts: the compile's own first allocation said "invalid arguments" (fixed, S5072), and the kit's heap (K222).
- UNROLL-2: the word nest, the six-nest advice and a five-nest advice cell in run_size_term.sh 3d; S5067 (the restore) and S5071 (the node-limit advice).
- UNROLL-3: run_compile_stack.sh against `vm_unroll_would_help` always true: 102 of 102 pass. It sees nothing, as the review's reading said (attempts only).
- limits.md 8.4, sentence by sentence: the attempt bound (79), the eleven degrading rungs, the switch, and the `{7}` and `{41}` examples hold. Two corrections: rung 1's cell pointed at paragraph 1c for 1d's rule, and the first fallback row carries internal errors too. match_api.md 8.1 states the rule for the advice attempt and the K222 gap. Speed figures quoted there were not measured again.

**r303.** FOLD-1 words in K211's entry, altnf.c and limits.def. FOLD-2 and FOLD-3: both witnesses in altnf_rules.rxt, answers from python `re` and libpcre2 (S5068, S5069). FOLD-4: the branch count has one line in the island suite's MEMB list (planted: 0 islands for 1); `sameptr` has no witness pattern in the review and stays PLAN. FOLD-5: comment and floor (N).

**K213.** S5070: without the memo the witness is not finished and prints no record.

## Checks run

- **Coverage the review did not reach.** Nests over UTF-8 bodies and over bodies with calls (named groups and DEFINE), refused by the base compiler and shipped by this one, against libpcre2-32 10.46, spans and all captures: 450 patterns compared, 4,974 subject comparisons (2,427 matches), 0 differences. By kind: 91 UTF-8 without calls, 133 UTF-8 with calls, 226 byte with calls. K = 1 for 872 of the 894 shipped, 2 for 20, 3 for 2.
  Not compared: 444 more shipped patterns where every subject gave up, hit libpcre2's match limit, or the run passed 10 s. In all 4,344 give-ups and 342 libpcre2 stops. So a rescued nest often does not answer inside the default limits, as limits.md 8.4 says.
- **Identity**, distinct corpus patterns and compositions, byte and utf8, default and VM streams, and `--engine=dfa`: r302's build against e633675ce, and the final build against r302's: 0 movers, 0 asymmetric in every artifact stream. The sweep exits 1 in all eight runs: two list texts moved on purpose (`--list-limits`, `--list-axes`), and the dfa arms have no pinned floors.
- **Sabotage.** S5059 to S5072, S5033, S3603: each run once, DETECTED. The failing assertion was read on a planted build for each, except S3603 (its count only). S5067 as first written failed for another reason than it stated; it was corrected and run again. Anchor check, reach-arm selftest and cloud population: rc=0.
- **Pins.** 33 new patterns, 0 lost; the d3 notes name the members gained. FILEPIN and ABASEPIN: 188fa2382.
- **Suites**, direct exit codes, all 0: `make strict`, test-core, test-alloc, test-resource (132 checks), test-possessify, run_size_term.sh (118), run_vm_identity.sh, tests/bool_ops, test-registry, test-cpset-structure, test-gentimeout, test-codegen (TT-9 in it), test-doc-lint, test-spec-history, test-rxtsource, the island suite. The dfa axis over the two edited .rxt files: 0 mismatches, 0 undocumented refusals, 76 documented; the script exits 1 there because its population floors are for the whole corpus. `make test` and the identity gate were not run here (cloud).

## STATE AT HANDOFF

Not merged. Both identity pins are self-pins: the landing re-pins them to its merge. Owed: the verdicts of the cloud runs dispatched as the last act (test, recidentity, growth, mechrows).

For main: K222 is a request to the kit; `sameptr` (FOLD-4) needs a plan row or a drop. `PCREC_BOXLOCK=0` was used beyond the two uses the brief names: for the allocation check, the emit sweeps and the suites of the check list, all under `nice` with three processes, while the queued census held the lock. An open point for the pcre2 comparison: patterns past libpcre2-8's 64 KB program limit are why the 32-bit library was the oracle.
