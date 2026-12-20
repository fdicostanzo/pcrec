# lc1bland report: landing of kit R-55 unit LC-1b (Linux legs, re-pins, notices)

## Summary

- Merged `origin/lane/memfn-lc0` (tip 87794f68d) with `--no-ff`, no conflicts. `MF_SITE_ABI` is 31 (memfn.h:39). `make CC=gcc` and `make strict` are green.
- No src/, cli/, lib/ or memfn/src/ edit by this lane; no emitted-byte mover seen (axes sweep answer-identical).
- Five of six legs are done and green; ONE is RED for a reason that is not a floor (STOP rule; ruling R1 says report it as OPEN, not fix it):
  - `make test-memfn-g2`: `FAIL: (b) rows never chosen: pc/PC1`. 70,358,675 checks passed, 1 failed (that line).
- The sabotage matrix (leg 4) is OWED: it takes about 100 min (32 rows, ~3 min each), so it is a box-queue job (below).
- `make test` was NOT queued: R1 says it would be red on the same (b) line.

## Legs

All on the Linux dev box (Ryzen 7 7700X, gcc 15.2), worktree lane/lc1bland, TMPDIR under scratch/lc1bland.

| leg | result |
|---|---|
| 1 `make test-memfn-g2` | RED, rows tier (b): `rows never chosen: pc/PC1`. Log tail: `row-chosen pc PC1 0`, `row-chosen pc PC2 149`; every other line PASS: (a) (c) (e) (f) (g), 22 kit processes printed REACH, ENFORCED classes above floors, window/presence/any/mfind/SIMD families 0 failed. Cause: `tests/memfn/row_floors.tsv:130` `pc	PC1	-	PLACEHOLDER` plus `run_g2.sh:1160` `rows_zero` (counts every non-`fd` row at 0); the rows tier has no traced process that draws PC1 (the pctx family, which does, is not in the rows tier). Same shape as the mfind (2026-11-15) and partd (2026-11-13) precedents. OPEN, kit-owned (R1). |
| 1b `run_g2_pctx.sh` x3 | 3 runs, identical to the unit. x86-64-v3 and x86-64 passes EXECUTE; armv8-a TEXT-ONLY (2 passes). Floors all held; `join 4778/0 run 75566/0 asan 37783/0` per executing pass, `generator-fails 0`. No UNREACHED lines. After re-pin: `floors: 752 held, 0 below, 82 skipped`, checks 1,073,187 passed / 0 failed. |
| 2 `run_pctx_card.sh` | rc 0, 144 cells, 0 refused; instructions:u card in `$PCREC_TMPDIR/scratch/lc1bland/card_linux.tsv` (not committed; information only). Dump is in `leg1b.log` there. |
| 3 `make test-memfn-d27frame` | PASS: 8,566,050 checks, 0 failed, floors held (floor 6,500,000); control and empty variants red as designed. No floor crossed, so no re-measure and no floors.tsv header note. |
| 4 `run_sabotage_matrix.sh` S4670-S4685 S4687-S4697 S4651 S800 S801 S570 S686 | OWED. First attempt (inside a boxlock leg) was killed after ~7 min by me (safekill) to requeue as a job; no verdict yet. Job: `319-main-lc1bland-mech` (key printed in the handback). S4686 and S4698 (runner-only) excluded per the report. S4679/S4691 EXACT halves execute here (x86). S4694 and S801 should also go RED by the UBSan nonnull fault under glibc (lc1bfix report): confirm in the matrix output. |
| 5 axes, pres-ctx ASSERT_ZERO cells | PASS via `AXES="--memfn=no-pres-ctx" bash tests/axes/run_axes.sh` (902 s): 8 cells (`pres-ctx @default|@simd` x byte/utf8 x c-default/c-vm), each `ASSERT_ZERO differ=0 refused=0 of 6246`; all axes answer-identical. Not the full `make test-axes`. |
| 6 `run_arm_pins.sh` | rc 0, checks 407 / 0 failed (128 rows, landmark context cases 7738). Check 14b's UBSan leg is exercised by the matrix rows S4694 and S801 (OWED). |

## Re-pins

- `memfn/tests/run_g2_pctx.sh` FLOORS (commit `lc1bland WIP`):
  - Method: each literal is the Linux count less ~10% (`int(0.9 * count)`, at least 1; the house margin, as run_g2_gate.sh and run_g2_win.sh). Counts identical over three runs. Script: scratch/lc1bland/repin.py (not committed).
  - Every Mac-pinned count (g., j., d., a.) was EXACTLY equal to the Linux count (0 differences): the generator, join and cell counts are seed-fixed and host-independent. So all previously unmargined literals dropped about 10% (for example g.member 191 -> 171, d.member_firstfail 561 -> 504).
  - Added: d./a. floors for x86-64-v3 and x86-64 (default and mfind passes), same key set and values as the generic pass at the same lever (verified equal).
  - armv8-a d./a. floors cannot be measured on Linux (text-only); they keep the Mac-measured count with the same margin applied.
  - Header comment rewritten to say so.
- Not re-pinned: the d27frame floors (none crossed). `tests/memfn/row_floors.tsv` pc rows: untouched (the gap above belongs to the kit).

## Notices filed

- plan.md, two rows under [MEMFN] (after MEMFN-RTDISPATCH), `make -s test-plan-lint` PASS:
  - `[MEMFN-G2-TESTEDRUN]` (r257 SOUND-1): the G2 draw of a member landmark beside a tested run needs a blinded-oracle change; trigger: the first pcrec site that states the shape.
  - `[MEMFN-SERVES-ALL]` (r257 house-4): one `MF_SERVES_ALL` over fields.def for the whole `_SERVES` family (9 homes); trigger: the next new field in fields.def or a missed-field decline at a stating site.
  - `scripts/entry -g` found no existing row for either.
- architecture.md register row 46: ALREADY carries the recounted cells (where = 5 `*_row_contract`s with `pc_row_contract` added at LC-1b; deletes = 5 enumerators plus the four unwalked tables; Q-9 NOT TAKEN, fifth pass added to `reach_print`). It was written by landreg (ba5e33790) and 630f6dabb; no edit needed.
- NOT applied, by instruction: the unit-4 EFFECT wording (registry/tuning section 2.43 paragraph 3c). It lands with unit 4.
- Summary: `docs/summary/search_kit.md` line 37 (LC-1b landed) and `verified:` bumped; `summary_lint.py --drift` was `drift 1 summaries` before, re-checked below.
- Ledger: one minor line appended to docs/dev/full_suite_ledger.md.

## STATE AT HANDOFF

- Branch `lane/lc1bland`: merge of origin/lane/memfn-lc0 87794f68d, then WIP (pctx floors, plan rows), then docs/report. All committed.
- Rulings: R1 (05:40 12-20) applied: run_g2.sh and row_floors.tsv NOT touched; make test NOT queued; the gap reported OPEN.
- OPEN for main/kit: `FAIL: (b) rows never chosen: pc/PC1` (row `tests/memfn/row_floors.tsv:130`; `memfn/tests/run_g2.sh:1160`). The same red appears in any gate that runs `make test-memfn-g2` (the cloud shards, `make test`).
- OWED: the sabotage matrix job (name below in the handback message); its log is `build/boxqueue` log for key `319-main-lc1bland-mech`; the verdict is the matrix table's rc (read with `scripts/verdict`). `main-lc1bland-maketest` was deliberately NOT queued (R1).
- STOP rule: fired once (leg 1 red, not a floor); not fixed, per R1.
- No run of mine is live except the queued job.

STATE: stopped (R1: make test deliberately not queued, so the deliver file's owed key main-lc1bland-maketest cannot exist; lanecheck rc=1 on that item only)
