# lossplan: capture of the lossread findings in the tracker (2026-12-13)

Lane lossplan (sonnet). Docs only; nothing scheduled, no STATE changed, no trigger declared fired. Source:
docs/dev/lanes/lossread_report.md. PREMISE TEST: the report exists on the base with "Loss classes" and "Suggestions": yes.

## Finding to row map

Witness lines are dated 2026-12-13 and cite lossread_report.md, window 12-13, pin 8ebbb8813.

| report item | carried by |
|---|---|
| Regime fact (find-all; block-som now counts spans) and the "vectorscan block-som cells are now real losses" reading rule | dated note in docs/dev/optloop/targets_2026-10-26.md "How to read the numbers" (where the exclusion rule lived); docs/design/plan_row_bodies/LOSSREAD-LOSSES.md |
| Loss table, 31 cells / 62 engine-cells, 4 excluded engine-cells, stability (R-1), no WRONG answer, 10 oracle-gap rows, 15 give-ups | LOSSREAD-LOSSES.md (named by [DENSE-NOTES] refs); give-ups point at K136 |
| C1 (high-byte-run vs x11.1, quoted-delim-match jit x4.0; scalar start scan in 22 of 70) | [OPT-SIMD] witness; suggestion-1 rows below; [SIMD-DEFAULT] |
| C2 (11 cells, json-constant x25.1 ... slack-webhook) and diagnoses 2, 5, 8, 9, 12, 13, 15 | [OPT-A], [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD], [CAND-SPAN] (the fact side), [OPT-SIMD]; kit request R-53 cited in the first four |
| C3 (iso8601 re2 x35.7, email-owasp vs x16.1) and diagnoses 1, 4 | K181 witness paragraph in known_issues.md (ratios, subjects, mass, score); [OPT-REVEND] (end-reject half) |
| C4 (logparse-atomic-removed vs x18.7, logparse-atomic, pwd-strength-chain) and diagnoses 3, 14 | [PRIME-SPAN] (witness + hybrid early-stop half), [SPAN-ISEL] (witness only), [OPT-NEG], [OPT-SIMD-REVWALK] |
| C5 (datefinder) and diagnosis 7 | [FIT-RUNG-ORDER] (option a), [ENG-ISL-S2] (option b; trigger observation), [OPT-ALTHASH] |
| C6 (concat-sqli) and diagnosis 10 | [ENG-ABS-CARET], [MATCH-SPLIT] (trigger observation) |
| C7 (8 cells, not diagnosed) | [DENSE-NOTES] note (cell list and ratios) |
| Suggestion 1 (one multi-position filter) | the C1/C2 rows above, R-53 |
| Suggestion 1 policy risk (-fmemfn-simd off by default) | new row [SIMD-DEFAULT] |
| Suggestion 2 (K181) | K181 witness; [OPT-REVEND] |
| Suggestion 3 (class-run spans) | [PRIME-SPAN], [SPAN-ISEL], [OPT-NEG], [OPT-SIMD-REVWALK]; both span rows stay UNSCHEDULED |
| Suggestion 4 (datefinder cliff) | [FIT-RUNG-ORDER], [ENG-ISL-S2], [OPT-ALTHASH] |
| Suggestion 5 (caret) | [ENG-ABS-CARET], [MATCH-SPLIT] |
| Suggestion 6 (C7 one line; re-read utf8-lead-no-cont after a k = 1 kernel) | [DENSE-NOTES], [OPT-SIMD] |
| "Not read" (pcre2-interp, Onig, TRE, cycles, valgrind AVX-512) | LOSSREAD-LOSSES.md |
| "Also" note: tailcomp agreement and what is new | LOSSREAD-LOSSES.md and the witness lines |

## Rows edited

plan.md, one dated WITNESS or OBSERVATION charter line each: [OPT-A], [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD], [CAND-SPAN],
[OPT-SIMD], [OPT-SIMD-REVWALK], [OPT-NEG], [PRIME-SPAN], [SPAN-ISEL], [ENG-ISL-S2], [FIT-RUNG-ORDER], [OPT-ALTHASH],
[ENG-ABS-CARET], [MATCH-SPLIT], [OPT-REVEND], [DENSE-NOTES] (note plus refs to the body file). known_issues.md: K181
witness paragraph. docs/dev/optloop/targets_2026-10-26.md: dated reading-rule note.

## Rows added

[SIMD-DEFAULT] (plan.md, head of Backlog, STATE:not-started, a decision row; trigger: R-53's design or any SIMD row
measuring a default-relevant gain; no `waits:`, so it is not listed as an owner wait). New body file
docs/design/plan_row_bodies/LOSSREAD-LOSSES.md (class map plus facts that fit no row). decisions.md untouched.

## Not captured

- The email-nested-plus oracle gap (10 "no expectation exists" rows) is on the pcrec-bench side, which this lane may not
  write; it is recorded in LOSSREAD-LOSSES.md only.
- Per-subject numbers and cachegrind counts stay in the report and lossread_evidence/ (witness lines cite the headline
  figures only).
- Flag for the manager (STOP RULE, recorded not resolved): [ENG-ISL-S2] says its trigger is "(unmet)"; the report says it is
  met as written. Both are on the row; the `(unmet)` stands. Same for [MATCH-SPLIT]. The owner file docs/dev/owner.md is not
  in this worktree, so the `simd-default` question itself is only named in [SIMD-DEFAULT], not entered there.

## STATE AT HANDOFF

Rulings applied through: none beyond the brief (lossplan_rulings.md empty, no R-n). `make -s test-plan-lint`: 497 rows,
0 violations, selftest pass; `make -s test-doc-lint`: all PASS, doc_census 0 problems. Committed on lane/lossplan.

OWED: none
