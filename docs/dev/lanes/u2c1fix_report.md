# u2c1fix — review r158's FIX-NOW items on [GRAPH-FORM] U2c-1 (lane u2c1fix, opus, 2026-12-03)

Branch lane/u2c1fix, cut from lane/u2c1 e3668ad05. Review: docs/dev/reviews/2026-12-03-r158-u2c1.md and its Manager rulings. BASE for every comparison: c221eec49, built from `git archive` in the lane's scratch.

## Summary

Every FIX-NOW item of r158 is closed, and the two PLAN rows are filed. U2c-1 is now byte-identical by construction again.

- The open-loop contexts' `IdTab` is UNCHARGED. `IdTab` gained `Memo`'s `charged` flag, and `lctx` opens with it false.
- A PAIR fast path inside the one table (`idtab_slot2`/`idtab_intern2`) takes the nested-loop family from +9..+20% `instructions:u` to 0.6..1.4% FEWER than BASE. Every heavy row stays within 0.52%.
- Premise reproduced on the tip before any edit (e3668ad05, built as scratch `pcrec.tip0`): `pcrec -p rx --features all -o prem.c --pattern '(?:(?:a*b*)*c?){1825}d'` printed `pcrec: note: auto route's DFA attempt exceeded the work budget (--max-auto-dfa-elems); falling back to the VM ...` and emitted `#define RX_ENGINE "vm"`. BASE emitted `#define RX_ENGINE "dfa"`. After the fix the tip emits `"dfa"`, and its output is byte-identical to BASE's (the only difference was the `#include` line naming the output file).
- New checks:
  - tests/codegen/run_n1_budget.sh §7, the CTX-CHARGE pin. It is green on the tip and on BASE, and red on a plant that charges `lctx`.
  - Sabotage rows S3825-S3827, each drilled by hand and REACH-proved: the IdTab generic compare+hash, the pair compare+hash, and the Memo compare+hash.
  - The S3821 REACH is now sensitive to the plant.
  - S3797 builds again.
- R-1 (the manager's ruling on lane/u2c1's red mech2): the only non-DETECTED row was S3797 (BUILD-FAILED ANOMALY), which is S3797-UNBUILT, fixed here. The other 21 rows were all DETECTED.

## Fixes by id

- **CTX-CHARGE** (src/ir/dfa.c): `IdTab.charged`. `idtab_intern` charges `len + hdr` only on a charged table. `lctx_intern` opens its table uncharged (hdr 0). The payload and `gchk` tables stay charged exactly as before (hdr 2 and 0). The comments at `IdTab` and at `lctx` say why.
  - Witness: `(?:(?:a*b*)*c?){1825}d` now gives the same engine and the same bytes as BASE.
  - Check: tests/codegen/run_n1_budget.sh §7 (it runs in `make test-codegen`). The witness is 32 nested `(?:...)*` around `a*` then `b`, compiled by that script's existing lowered-budget reference (PCREC_MAX_AUTO_DFA_ELEMS=2000).
    - Uncharged, the build trace shows 3+2+2 charged and the engine is dfa. With `lctx` charged, search alone is 1,689 and the engine is vm.
    - Drilled: tip 14/14 pass; BASE c221eec49 14/14 pass; plant (lctx charged, hdr 1) 13 pass, 1 FAIL ("32 nested loops fell back to "vm" ... (r158 CTX-CHARGE)").
- **CTX-COST** (src/ir/dfa.c): the cause was the generic hash and compare plus three call frames on every context push (callgrind at N=30: `idtab_slot2` + `idtab_intern` + `lctx_intern` at 9.99M Ir, against BASE's `lctx_slot` + `lctx_intern` at 7.19M). Two changes:
  - `idtab_slot2` hashes a pair as one packed 64-bit key with `hash_slot` and compares the two cells with no loop. `idtab_slot` routes `len == 2` to it, so every pair tuple in any table uses one probe sequence.
  - `idtab_intern2` does the hit lookup inline at its caller, and falls back to `idtab_intern` for the insert.
  - It is still one table: no second context table, and ids stay in insertion order. Numbers are under Cost.
- **S3797-UNBUILT** (tests/mech/sabotages/S3797_charge_untested.sh): SAB_BEFORE2/AFTER2 now anchor on `subset_charge`'s PROTOTYPE (the `;` line), which comes before every planted use. Verification:
  - The plant built in scratch (rc 0).
  - tests/core/run_core_tests.sh on the plant: product_check 308 passed, 1 FAIL ("no K7 refusal (child exit 1)" on the k-optional-lookaheads decline row), which is the row's detector.
  - REACH_ONLY: REACHED. mech2 in the queued batch runs it.
  - SAB_COUNT stays 3 (the charged-table hook, `memo_grow`, `clo_emit`); the header says so.
- **S3821-REACH** (S3821_limit_value_ignores_raise.sh): REACH now compiles the witness `(?:[a-z]{0,8192})\z` twice. It requires `RX_ENGINE "vm"` at the built-in budget and `"dfa"` under `--max-auto-dfa-elems=100000000`, so it prints only when the accessor's raise branch decides the engine. Drilled: it prints REACH-RAISED-WITNESS on the tip and nothing on the S3821 plant (rc 1).
- **IDTAB-CMP-UNPLANTED**: three rows, each planting BOTH the compare and the hash (TWO EDITS, r155 ACCEPT-1). Each was drilled on a scratch plant tree, and each is REACHED under REACH_ONLY.
  - S3825 (the generic `idtab_slot` ignores the last cell; core): product_check 142 passed / 167 FAIL, first `a(?=bc)b? search`. REACH_POP is on product_check.c.
  - S3826 (the pair `idtab_slot2` ignores the second cell; harness): tests/base/k18_deep_nesting.rxt:75-77 refuse with the closure's stack-top invariant, 3 cases failed; `(?:a*(?:b*)*)*c` refuses too. The REACH compiles that pattern to dfa, and REACH_POP is on k18_deep_nesting.rxt.
  - S3827 (`memo_slot` ignores the payload; core): product_check 296 passed / 20 FAIL, first `a+?(?=a?b) search`. REACH_POP is on product_check.c.
- **RESOLVE-DEFAULT** (src/ir/dfa.c `resolve_into`): the trailing `return -1` is now `pcrec_ctx_fail(pr->cx, 0, "internal error: a checker resolution cell outside RS_KEEP/RS_DISCHARGE/RS_DIE")`. That function is noreturn, so no value is invented.
- **LIMIT-READER-DOMAIN** (src/core/limits.c):
  - The header now states the accessor's DOMAIN: a row with no lever, or a row whose lever is a raise-only `uint64_t` `pcrec_options` field where 0 means the built-in. FLAG rows of other shapes are outside it.
  - `raisable` is renamed `has_lever`, which is what limits.def's column means.
  - The reader table is spelled `READ_FIXED(name)` / `READ_RAISE(name, field)`. `READ_RAISE` takes the offset through `_Generic(field, uint64_t: offsetof(...))`, so declaring a field of another type is a compile error, and the 8-byte read can never land on an `int`.
  - The check against limits.def is unchanged: a lever row declared FIXED, a RAISE row without a lever, and an undeclared row are all internal errors.
  - S3822 is re-anchored to the new spelling with the same plant (the auto budget declared FIXED). REACH_ONLY: REACHED; mech1 runs it.
  - Not covered: the wrong-field case (RAISE-ONLY-FAMILY).
- **NAMED-WALKER-RESIDUE** (src/gen/emit_dfa.c): the forward declaration's "Asked by NAME" comment is replaced, `dfa_edge_taken` drops its vestigial `cx` (both callers updated), and the definition's comment now says two call sites. Form W's two homes are NOTED, as ruled. No emitted byte moves.
- **RAISE-ONLY-FAMILY, PAYLOADS-COLUMN** (PLAN): filed as rows in docs/design/graph_form.md's carried table with their triggers. Text only.
- **R-1**: classified above (S3797 only; the 21 other rows were DETECTED in failed/...mech2/job.log).
- graph_form.md's U2c-1 As-built paragraph is corrected: lctx is uncharged, the pair fast path, the accessor's domain, and the new cost figures.

## Cost

Method: `taskset -c 7 perf stat -x, -e instructions:u <compiler> -p rx --features all [flags] -o o.c --pattern P`, median of 5. BASE c221eec49 (scratch build) against the tip's code (`pcrec.tip`, = 37eee2a7e's src). The heavy-row list is u2c1's 14 rows plus the nested-loop family as its context-heavy rows: scratch `u2c1fix/allrows.tsv`, measured by `u2c1fix/cost.sh`.

| row | base | tip | delta |
|---|---|---|---|
| `-e utf8 --ucp (?m)^\w` | 412,329,185 | 412,760,058 | +0.10% |
| `-e utf8 --ucp \b\w{2,6}\b` | 264,222,854 | 264,230,314 | +0.00% |
| `--engine=dfa (?s).*a.{3}b` | 43,693,969 | 43,701,634 | +0.02% |
| `--engine=dfa --no-captures (a\|b)*abb(a\|b){3}` | 106,961,218 | 106,968,719 | +0.01% |
| `[ab]*a[ab]{7}` | 130,736,440 | 130,760,539 | +0.02% |
| `\d{1,3}(?:\.\d{1,3}){3}` | 101,996,950 | 102,006,396 | +0.01% |
| `(?:[^c]{0,4}?)$` | 15,913,862 | 15,925,081 | +0.07% |
| `[\s\w]*$` | 8,755,728 | 8,764,636 | +0.10% |
| `(?:foo\|foobar\|fo{2,4})+baz` | 52,693,534 | 52,705,606 | +0.02% |
| `-e utf8 --ucp (?:\w+\s){2,3}\w+` | 13,268,325,661 | 13,337,886,850 | +0.52% |
| `-e utf8 --ucp (?:\w+\s){2}\w+` | 10,290,397,514 | 10,342,836,834 | +0.51% |
| `(a\|b)*a(a\|b){11}` | 319,491,665 | 319,706,221 | +0.07% |
| `-e utf8 (?:\p{L}?)+` | 5,442,084,457 | 5,391,792,075 | -0.92% |
| `(?:(?:a?b?)*)*c(?:(?:a*b*)*c*)*d` | 42,315,165 | 42,323,286 | +0.02% |
| `(?:(?:a*b*)*c?){30}d` (context-heavy) | 75,396,901 | 74,949,648 | -0.59% |
| `(?:(?:a*b*)*c?){100}d` (context-heavy) | 408,324,381 | 404,654,006 | -0.90% |
| `(?:(?:a*b*)*c?){300}d` (context-heavy) | 3,251,259,428 | 3,204,927,944 | -1.43% |
| `(?:(?:(?:a*b*)*c*)*(?:(?:d*e*)*f*)*)*x` | 40,983,611 | 40,983,342 | -0.00% |
| `(?:(?:a\|b*)*(?:c\|d*)*(?:e\|f*)*(?:g\|h*)*)*x` | 42,134,643 | 42,117,786 | -0.04% |

The nested-loop family is within 1% of BASE: it is now at or below BASE. At the review it was +8.98% / +18.70% / +20.05%, reproduced here before any edit: 82,164,135 / 484,697,939 / 3,903,276,584. The 14 heavy rows are all within 1%, worst +0.52%. After the uncharge alone, the family was still +3.7% / +7.8% / +8.4%. The inline pair hit closed the rest, so the STOP rule did not apply.

## Gates

Local, done (tip 37eee2a7e's code):
- `make -j8` clean; `make strict` rc 0.
- tests/core/run_core_tests.sh: 13/13 pass, product_check pins unchanged.
- tests/codegen/run_n1_budget.sh: 14/14.
- `scripts/m6read_check_sab_anchors.py`: 1521 rows, all anchors resolve.
- VALIDATE_ONLY on S3797 S3821 S3822 S3825-S3827: 6 valid.
- REACH_ONLY on S3797 S3821 S3822 S3825 S3826 S3827 S3815 S3728: 8/8 REACHED.
- Every plant drilled by hand on a scratch copy (numbers under Fixes by id).
- Growth script control: on the pre-fix tip `pcrec.tip0` it reads DIFF at N=1825 (dfa to vm). Its smoke run on the fixed tip reads SAME.

Queued: batch b20261203154803412706 (owner main, prio 120, tree worktrees/u2c1fix, stages file /var/tmp/pcrec-pcrec/scratch/u2c1fix/stages). Each job waits for the one before it to go green:
- `main-b20261203154803412706.sweep1`: emit_sweep identity against c221eec49, default population; 0 movers expected.
- `main-b20261203154803412706.sweep2`: the `--extra=--no-captures` streams sweep; 0 movers expected.
- `main-b20261203154803412706.growth`: r158's accepted process change. It runs scratch `u2c1fix/growth.sh` with 23 rows on BASE and on the tip, comparing engine, .c/.h, stderr and rc:
  - the nested-loop family under auto at N = 100..2000, including 1824-1830 around the budget boundary;
  - under `--engine=dfa` at N = 1825..2800, toward the K7 cap;
  - plain nesting at depth 8..64.
  - Expect `== growth COMPLETE: 23 rows, 23 same, 0 differ ==`.
- `main-b20261203154803412706.mech1`: S3815-S3822, S3825-S3827, S3728, S1307; all expected DETECTED.
- `main-b20261203154803412706.mech2`: S3781-S3802 (S3797 included); all expected DETECTED.
- `main-b20261203154803412706.test`: make test via perfrun.

## STATE AT HANDOFF

STATE: delivered. Every FIX-NOW id is done, both PLAN rows are filed, and R-1 is classified. The code tip is 37eee2a7e; the report commit follows it.

Last ruling applied: R-1. The rulings file was re-read before each commit, before queueing and before this report.

OWED: none. The queued batch is dispatched and its verdicts go to main.

Queued keys:
- main-b20261203154803412706.sweep1
- main-b20261203154803412706.sweep2
- main-b20261203154803412706.growth
- main-b20261203154803412706.mech1
- main-b20261203154803412706.mech2
- main-b20261203154803412706.test

No earlier queued jobs ran on this worktree; lane/u2c1's jobs ran on worktrees/u2c1, which this lane did not touch.

Not done, by design:
- MAXCELLS-HAND-ARG and GENERAL-FORMS (NOTED).
- Form W in one home (NOTED half of NAMED-WALKER-RESIDUE).
- The wrong-field case of the limit accessor (RAISE-ONLY-FAMILY's).
- docs/spec/limits.md §3.3 and limits.def's unit text need no hunk: with contexts uncharged, the subset budget charges what it charged at BASE.
