# Lane u7rev: revision 1 of the exact-span row design (`A & B`, `A & ~B`, [CHECKERS] U7)

2026-12-21, opus. Input: `docs/dev/reviews/2026-12-21-r266-u7span.md`. Design and model only; nothing under src, cli, lib, memfn or tests changed.

## Summary

- `docs/design/checkers/span_row.md` is rewritten as rev 1. All 39 findings are carried out as ruled; every finding I re-checked held. "Fixes by finding" says which were re-run, which re-read, and which rest on the critic.
- The model is fixed and extended: six families, 887,568 cases, 0 differences in either comparison; every plant red where it should be. The old loop rule is red only against libpcre2.
- Two choices of mine need the re-check's eye: (1) under D213, a compile that holds an `&` is simply not "budgeted lookaround product" any more, one rule in place of READY-8's split of six readers; (2) the first build refuses EVERY lookaround and `\b` in either operand, also those that stay inside the stretch, because telling them apart needs a reach computation.
- The census is frozen, not run. Its reach half is not blind: r266's trial already points at "GO, with a condition".

## Fixes by finding

"Re-run" = I ran it; "read" = I read the code or record; "critic" = carried on the critic's evidence.

| finding | what was done | check |
|---|---|---|
| F1 | `$`/`\Z` keep PCRE2's meaning; refused where one newline can follow (row 7); model has newline subjects | re-run (nl family) |
| F2 | key = (owning node, operand index); both wrong keys are plants | re-run: 3,540 and 292 |
| F3 | memo bypass must stay; U7c checks for no `memo=hit` | read |
| F4 | `prod_open` named as the site to change; `prime_walk_body` and kset.c left | read |
| F5 | sentence deleted; `(?>a+)${a & a}b` is the plant | read; `(?>a+)b` dfa and `(?>a+)(?:a)b` vm re-run |
| F6 | refused in either operand, one message; meaning open (M-23) | read |
| F7 | `\G` refused by name (row 4); a condition on B | re-run (`\Ga`, `a\Gb` compile to the DFA) |
| F8 | refused inside a filter (row 2), complement-only chains (row 1); model judges nested `&` | re-run (nest family, both named programs) |
| F9 | `(?i)` around `&` refused (row 3); meaning open (M-23) | read |
| F10 | one sentence in "Facts" | critic |
| F11 | Size rewritten to D213; `\p{L}+` not used; stacks re-measured with a second instrument | re-run; same cells as the critic's for the programs both ran |
| F12 | the ladder table; one accessor rule; wrong advices tested | read |
| F13 | end-of-subject row; both counts | re-run on the critic's prototype: 15/4 against 10/8 |
| F14 | one START and one TEST per node | critic (k² argument read, not measured) |
| F15 | bounds table | read |
| F16 | fixed in both arms; loop family | re-run: old rule 616 wrong by libpcre2, 0 by the machine |
| F17 | pins replaced; ACCEPT assertion in U7c | re-run (pins.txt) |
| F18 | three options off, with a control row | re-run (`r266/opt.py`) |
| F19 | definition arm kept for anchors in the left operand | re-run: 6,835 and 16,626 |
| F20 | machine table; outside-anchor families in U7c | read |
| F21 | witnesses reachable: the key plant moved to U7b, the discharge plant compares the refusal, the erased checker enters below the refusals | read |
| F22 | `span_check` | read (product_check runs twice) |
| F23 | goal 3; the test entry in U7b, taking program text | read |
| F24 | resolver's slot; dropped bindings given a unit | read |
| F25 | U7b owns arms and non-size refusals, U7d size; altnf family in U7c | - |
| F26 | sites listed without sabotage ids; gate reads counts | read |
| F27 | compiler for switches, a review list for equality tests | re-counted: 165 lines in 28 files by my grep (critic: 163 in 27) |
| F28 | sentence in "Facts" | read |
| F29 | unit, denominator, mode, floor, one verdict per outcome | trial re-run, identical |
| F30 | `cells.py`, grown from the critic's | re-run: 8 of 8 plain patterns equal pcrec's trace |
| F31 | before U7a | - |
| F32 | his 2026-12-15 words; order marked as awaiting his answer | read |
| F33 | operand-world cited; the two situations told apart | read |
| F34 | marked revision note in checkers_arch.md; register verdicts | read |
| F35 | checkers.md: 1.3, 2.1, 3.4, 7.5, U7, U9, register rows 4, 5, 23 | read |
| F36 | tuning.md hunk in U7d; U7e's pages listed | read |
| F37 | [POSTFACT] reuses the builder on `any B any` | read (D193 addendum 3) |
| F38 | who benefits; record's text named as such; full 2026-12-05 remark; "intersected"; one pass | read |
| F39 | "The partial-anchor unit" | part re-run: 8,681 programs, 0 differences |

Beyond the findings: `limits.md §3.3.4¶1`'s automatic-route limit also falls back to the VM today, so it is in the limits table; the emitted-source limit's message advises `--unroll=1`, which cannot help an `&`.

## Model and evidence

`docs/design/checkers/checkers_model/span/run_all.sh` writes `out/rev1/` and exits 1 on any mismatch or silent plant.

- **Families** (machine wrong / libpcre2 differs, all 0 / 0): core 289,304 cases, ctx 82,560, anch 169,592, loop 167,184, nest 86,000, nl 92,928.
- **Plants**: 10 of 11 red. The eleventh, "TEST keeps its member" on core, is expected to be 0 and shows why that family cannot test it. A twelfth (key by body and polarity on the nest family) also gave 0 and was removed; the same plant is red on ctx.
- **A bug of mine, found on the way**: the nl family's workers used the wrong subjects, because the pool starts fresh processes; its plant stayed at 0 until each worker was set up. The family's count rose from 33,024 cases to 92,928.
- **`cells.py`**: my first version mis-split UTF-8's three-byte leads (one class too many) and skipped filters when computing classes; the calibration caught the first, a named program the second. Both fixed before any number was written down.
- **r266's scripts** are in `span/r266/`, whose they are is said in checkers_model/CLAUDE.md. Re-run: 41,662 programs against libpcre2, 0 differences; its three loop mutants red.

## Census rule

Frozen in span_row.md, "The fail-fast census"; the 20 stacks are in `span/census_family.txt`. NOT run; only checked to parse. Runs before U7a. The bounds (10 programs, a quarter, a half, 3 and 7 of 20) are my judgment, for the manager to accept or change before the run. Known in advance: 14 of 24 label-free worked programs resolve, 20 of 37 with the prose ones; the largest refusal is `(?i)` around `&` (9).

## Open questions

- `first-writer` (owner): when the pattern syntax arrives, its spelling. The unit order assumes test-only entry early, syntax last.
- M-23 (predicate manager): lookarounds in the left operand; `(?i)` around `&`. The second matters more: it decides the census's likely condition.
- `span-size-limit` (owner, D213): the lasting number, after the study.

## Checks

- `run_all.sh` rc 0; `cells.py calib` 0 of 8 differ; `cells.py stacks` repeats its saved output.
- `make -s test-plan-lint`, `make -s test-spec-history`, `make test-doc-lint`: green.
- `summary_lint --drift`: `checkers_lookaround.md` drifted by this lane, updated. `pred_mapping.md` drifts on `docs/dev/pred/from_main.md`, not this lane's.
- No timing. Not measured: state counts of the partial-anchor form; any emitted code for `&` (none exists).

## STATE AT HANDOFF

Complete. Branch lane/u7rev, not pushed. Rulings file: empty at every check, so no entry was applied. Next: the re-check (rules and readiness), then the census on a go. Owed runs: none.
