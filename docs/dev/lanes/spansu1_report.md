# spansu1 report: R-54 U1 built (the M2.1 delegation, spans_design.md rev 4.1)

Lane spansu1 (opus), 2026-12-20, Mac (aarch64, gcc-16). Branch lane/spansu1 off the kit tip 700d9a6f9
(lane/memfn-spans). Owner's go: "spans u1 go: go" (via main). Rulings file entries applied: both 2026-12-20 entries
(the ids S4731-S4742; "finish U1 as briefed ... Do NOT widen scope").

## Summary

- **Premise test:** reproduced. Using r264's text prototype there were 0 movers at both bases, and the body plant gave 1,728 c-default / 0 c-vm.
- **Text first:** spans_design.md rev 4.1 fixes r264 F106-F110 and was committed ALONE as 604f08ebe, before any code.
- **The build:**
  - The code was written from rev 4.1's text. The r264 patch was used as a reference only, and every difference is listed below.
  - Kit side: `mf_site.walker` with MF_SITE_ABI 31 -> 32; slot STAY with rows S192/S-step and scope K-stay; `fd_admit` in ASK mode; and the walker refusals.
  - pcrec side: `pick_skip_states` asks the kit about each eligible state. The cap is `PCREC_STAY_SKIP_CAP` 4, labelled UNMEASURED. The ride-along `pcrec_dstate_stays` is added.
- **Identity, BASE 700d9a6f9 vs the build:**
  - byte base: 0 movers / 0 asymmetric on every stream (11 streams).
  - utf8 base: 0 / 0 on every stream.
  - `-fno-scan-edge` arm: U1 delta 0. That arm is now pinned (1279 / 0, manifest `.*=.*`), and its c-vm cell is in ASSERT_ZERO.
- **Plants:**
  - The STAY rows' `body` served by no class gives 1,728 c-default / 0 c-vm, RED.
  - The `need` shape (CM(N_OPTIONAL)) gives 1,728 / 0, RED.
  - The 12 design plants are mech rows S4731-S4742, all DETECTED (Mac mech, 0 undetected/unreached).
  - Re-anchored S4610 is DETECTED. S680 is an ANOMALY that predates U1: BASE plus the plant emits the same bytes and fails the same -Werror check.
- **Suites:**
  - Clean: `make`, `make strict`, test-memfn-finder, test-memfn-link, test-memfn-rows, test-memfn-manifest, run_deleg_sites, run_arm_pins (409/0), and the forms D27 oracle (SELFTEST OK).
  - G2: the generator stage is 0 fails. The full `make test-memfn-g2` fails 7 checks on the Mac, and BASE fails the same 7, line for line (Mac-only, pre-existing).
  - `make test-codegen` has 2 FAILs, both pre-existing on BASE: [SABAFTER] S4696 and [K100] (python 3.9's `re`).
  - reach_equal `--born fd:S192,fd:S-step` is GREEN (0 differing), after one rule that is NOT in the text: "armed by a born row", item 9 under What was built. Flagged for a ruling.
- **Not run:** `make test` was not run on the Mac, as briefed. The cloud test was dispatched as the last act.
- **STOP rules:** none fired.

## Premise test

- **Prototype:** r264's u1_text.patch (docs/dev/lanes/spansdes5_evidence lineage) was applied to an archive of the kit tip and built with gcc-16.
- **Sweep:** emit_sweep, BASE vs the prototype, all streams.
  - byte base: population 8091, 0 movers / 0 asymmetric on all 11 streams, rc 0.
  - utf8 base: 0 / 0 on all streams, rc 0.
- **Plant:** with PROTO_PLANT_STAY_BODY_NONE, c-default had 1,728 movers and c-vm 0. rc 1, so RED as required.
- **Result:** the premise holds, and the building started from it.

## Text fixes F106-F110

spans_design.md rev 4.1 (commit 604f08ebe, the text alone):

- **F106:** `PCREC_STAY_SKIP_CAP` is defined immediately ahead of the DEFINITION `struct DfaForm {`. `pick_skip_states` MOVES below it, because it takes `const DfaForm *`. Rows S01/S78/S614 are re-anchored to match.
- **F107:** born rows are declared on reach_equal's command line only (`--born`, like `--gone`). Unchanged: row_map.tsv, row_map.py, rows_check.py section M and ROW_MAP_PIN. A born key that the map names is red.
- **F108:** `fd_admit`'s walk facts:
  - kind `kind_cl(site_kind)`;
  - layer CL_L_OFF;
  - need from `pred.need`;
  - `.fd=&q.ff`.
- **F109:** the walker rule, stated once.
  - fill_site: a STRIDE site or nterm != 1 is VM_SPAN. An admissible site (one SET term, unbounded, cbc 0, count >= 192) is DFA_STAY. Anything else is DFA_EDGE.
  - `st_ref_base` is VM_SPAN at every W.
  - The NCASEs, the existing ADVANCE CASEs and mm_refuse use DFA_EDGE.
- **F110:** `accepted` counts EVERY kit-accepted state, whether chosen or not.

## What was built

The commits on lane/spansu1 after 604f08ebe:

- 16f0862b1: the code.
- 7f18b3f71: MFSTAY, mfstay_count.py, the STAY rows in rows/finder_check, and N7.
- 279fcb19e: re-anchors, pins and trace_format.
- 13b7341e3: codegen witnesses and the G2 stride controls.
- dab02adab: plants, gate cases and the shard reweigh.
- c7c35f9ba: the scan-edge pin and the docs.
- f2b6126a3: the G2 NCASE fix and the pin comment.
- The report commit.

**Kit (memfn/):**
- include/memfn.h:
  - `MF_SITE_ABI` 32, plus its history entry.
  - `enum mf_walker`: UNSTATED, DFA_STAY, DFA_EDGE, VM_SPAN.
  - `uint8_t walker`, appended last in `mf_site`.
  - `mf_walker_name`.
  - `mf_ask`'s STAY admission doc.
- src/finder.c:
  - Slot FD_STAY and the `admit` column.
  - The S192 and S-step rows. Both use the house `FD_CT(.., use_none, KD_ALL, NEED_ALL, MF_ANY, LY_ALL)` contract.
  - `FD_STAY_UNIFORM_MIN` 192.
  - `fd_scope_rows[]`, holding K-find, K-pres and K-stay, which answers a slot SET.
  - `fd_admit`, in QUIET and ASK modes.
  - The FD STAY MFTRACE record.
  - The listing.
- src/compose.c:
  - `walker_check` in site_check, covering unstated, out-of-range, and a stated `site_kind` on ADVANCE.
  - The STAY branch of `ask_sel`.
  - The STEP refusal at `mf_define`.
  - `mf_walker_name`.
- src/kit.h: `fd_admission` and the `fd_admit` prototype.
- src/window_check.c: `wf_old_fields` refuses `walker` on a window site.
- NOTES.md: the current-number reader.
- docs/trace_format.md: the FD STAY record.
- finder_history.md and journal.md: one entry each.

**pcrec:**
- src/core/internal.h: `pcrec_dstate_stays`, the ride-along.
- src/opt/scanedge.c: its three stay tests read it. `nx` is deleted. :604 is left as written, with a comment.
- src/gen/emit_dfa.c:
  - `dfa_edge_stays` is removed.
  - The CAP define sits ahead of `struct DfaForm {`.
  - Added: `stay_member`, `stay_advance_in`, `stay_advance` (walker DFA_STAY) and StayCand.
  - `stay_cand_order` orders by (stay count desc, index asc).
  - `pick_skip_states(f, ..)`:
    - three declines;
    - one site and one `mf_rows` per machine;
    - rc -1 is `pcrec_ctx_fail`;
    - MFSTAY under PCREC_CAND_TRACE.
  - `edge_advance` is DFA_EDGE.
- src/gen/emit_vm.c: VM_SPAN.
- src/gen/memfn_sites.{c,h}: `PcrecAdvance.walker` is carried to the site.
- tests/registry/limits_check.sh: a LIMIT_ALLOWLIST entry for the cap. limits_check gives 45/0, and `--list-limits` is identical to BASE.

**Tests:**
- arm_fixtures.c and d27_frame.c case 14 (the ruled MECHANICAL one-liner) state the walker. New gate cases: `adv-site_kind-stated` and `adv-walker-unstated`.
- g2_gen.c:
  - The fill_site rule.
  - The walker refusal CASEs.
  - The 191/192/193 admission loop.
  - DFA_EDGE on the ADVANCE NCASEs and mm_refuse.
  - `st_ref_base` is VM_SPAN.
  - The non-ADVANCE stride controls state no walker.
  - Refusal+API cases went 1341 -> 1353.
- rows.tsv / row_floors.tsv: the S192 and S-step witnesses (PLACEHOLDER floors).
- finder_check.py: STAY_ROWS, admit, order, totality.
- reach_equal.py: `--born`.
- mfstay_count.py (new). On N2 it gives accepted 6 / 5 / 5, and the independent count from the emitted tables agrees.
- tests/base/high_bytes.rxt: N7, `a[\x41-\xff]*\n`, 191 bytes, python-re verified, harness 28/0.
- The codegen R-54 U1 block: exact stay tables for N2 (12), `a[\x40-\xff]*\n`, `a[\x41-\xff]*\n`, `.*=.*` and `a(b|c)+d`.
- Population pins: rxtsource and the startset manifest.
- The emit_sweep DIFFER_PINS cell and the ASSERT_ZERO entry.

**TEXT vs REFERENCE (r264's u1_text.patch). The text wins in every case:**
1. `st_ref_base`: VM_SPAN at every W (F109). The reference had `W == 1 ? DFA_EDGE : VM_SPAN`.
2. The reference's PROTO_PLANT_* ifdefs were stripped. The plants are mech rows S4731-S4742.
3. The reference's row_map.tsv, row_map.py, rows_check.py and run_rows changes were reverted (F107). `--born` lives in reach_equal alone, read with plain `row_map.read_map`.
4. The FD STAY trace record prints `slot=` from `fd_slot_name[FD_STAY]`. The reference used a literal.
5. MFSTAY decline lines carry the state's stay count, `MFSTAY m dir st COUNT decline=..`, so the independent count can cover declined states. The reference wrote `-`.
6. The `walker_name[]` table lives in compose.c. The public header carries only the `#define` and the declaration.
7. Missing from the reference, which left G2 red: the three non-ADVANCE stride controls state `walker = UNSTATED` (it had "refusal fail 3"), and `ADVANCE-empty-MISS` states DFA_EDGE (F109).
8. Added beyond the reference, as nets the text's plants need: the arm-pins gate cases, the codegen U1 block, and mfstay_count.py.
9. NOT IN THE TEXT, flagged for a ruling: reach_equal's "armed by a born row" equality (G2 and suites, below). Rev 4.1 names `--born` but not the trace's whole-registry print once a born ask arms a process. Without the rule the proof is red on 32/32/80 patterns whose only difference is zero keys. Main or a critic may rule it out.
10. S4610's re-anchor (a pre-existing row, not one of U1's plants):
    - The obvious anchor, the new primitive `pcrec_dstate_stays` (`== self + 1`), widens the row into scanedge.c and HANGS the compiler: `abc` > 30 s, in known.c `cc_width` under `pcrec_cover`.
    - The row therefore keeps its original population, the emit_dfa.c readers with `(st + 1) % d->n`, as two edits: cand_from_escapes and stay_set.
    - The third reader, the pick's count, does not fit a two-edit row. S4739 plants the primitive itself (`!=`, no hang: `abc` 0.09 s).

## Identity sweep

BASE was built from an archive of 700d9a6f9. The build is the worktree at 13b7341e3. No later commit touches src/, memfn/src, memfn/include, lib/ or cli/ (checked with `git diff --stat 13b7341e3 HEAD`). The tool is emit_sweep, run with PCREC_BOXLOCK=0 and --jobs 4.

| base | streams | population | movers | asymmetric | rc |
|---|---|---|---|---|---|
| byte | all 11 (c-default, c-vm, emit-ir, emit-ir-auto, composition, dumps, facts, stderr, ...) | 8091 | 0 every stream | 0 | 0 |
| utf8 | all 11 | 8091 | 0 every stream | 0 | 0 |
| byte, `--extra=-fno-scan-edge --no-differ-floor` | c-default, c-vm | 8091 | 0 / 0 | 0 | 0 |

- **`-fno-scan-edge` arm:** BASE and the build agree under the flag. Measured against `<base>`, the arm differs 1279/1279 at c-default with stamp 0/0, and 0/0 at c-vm.
- **The pin:** pinned in scripts/emit_sweep.py DIFFER_PINS as `("byte","-fno-scan-edge","c-default"): (1279, 0, b".*=.*")` and `(..,"c-vm"): (0,0,None)`, with c-vm in ASSERT_ZERO.
- **Re-run with the pin and no waiver:** on the worktree corpus (8092, with N7), floor 1279/0 holds, rc 0.

## Plant and nets

**U1's plants** were swept on the REAL build, the build vs the build plus the plant, byte base, streams c-default and c-vm:

| plant | c-default movers | c-vm movers | rc |
|---|---|---|---|
| STAY rows serve `body` no class (MF_ANY -> 0 on both FD_CT lines) | 1,728 | 0 | 1 (RED) |
| STAY rows serve `need` CM(N_OPTIONAL) only | 1,728 | 0 | 1 (RED) |

**The id -> plant map** (main's ids, in rev 4.1's U1 PLANTS list order):

| id | plant | file(s) | net |
|---|---|---|---|
| S4731 | S192 at 193 | memfn/src/finder.c | codegen (192-byte witness `a[\x40-\xff]*\n`) |
| S4732 | S192 at 191 | memfn/src/finder.c | codegen (N7 witness `a[\x41-\xff]*\n`) |
| S4733 | K-stay's walker term dropped | memfn/src/finder.c | memfnarms (check 1: EDGE/VMSPAN fixtures refused) |
| S4734 | `exists` read inverted | src/gen/emit_dfa.c | codegen |
| S4735 | kit -1 for STAY scope + pcrec reads -1 as step | memfn/src/compose.c + src/gen/emit_dfa.c | codegen |
| S4736 | sort tie flipped | src/gen/emit_dfa.c | codegen (N2) |
| S4737 | stop at CAP-1 | src/gen/emit_dfa.c | codegen (N2 stay4) |
| S4738 | prefilter-owned s0 decline removed | src/gen/emit_dfa.c | codegen (`.*=.*`) |
| S4739 | `pcrec_dstate_stays` answers `!=` | src/core/internal.h | codegen |
| S4740 | stated `site_kind` on ADVANCE not refused | memfn/src/compose.c | memfnarms (gate case `adv-site_kind-stated`) |
| S4741 | STAY rows' `body` served no class | memfn/src/finder.c | codegen |
| S4742 | STAY rows' `need` CM(N_OPTIONAL) | memfn/src/finder.c | codegen |

**Row checks:**
- Every row has a SAB_REACH token run on the clean tree; S4733 and S4740 have none, because they use memfnarms reach by construction.
- m6read_check_sab_anchors: all anchors resolve (1805 rows).
- VALIDATE_ONLY: 25 definitions valid.
- check_sab_reach_arms (and its selftest): green.
- cloud_population: green after `cloud_reweight.sh mech`.
- check_sab_after_idents: only the pre-existing S4696 (BASE has it too).

**Re-anchored rows**, each carrying a RE-ANCHORED note: S01, S78, S614, S72, S1020, S596, S680, S4610. S4610 is now on internal.h: `return d->tr[cls] == self + 1;`.

**Mech matrix (Mac, gcc-16, `run_sabotage_matrix.sh`, two runs).**
- **Run 1:** S01 S1020 S227 S4063 S4130 S4252, then it was stopped by safekill inside S4610's first anchor (the hang described in TEXT vs REFERENCE item 10).
- **Run 2:** S4610 (re-anchored) plus the 12 U1 rows, S596, S614, S615, S680, S72 and S78. Result: 19 rows, unexpected 0, undetected 0, unreached 0, anomalies 1.

| row | arms | verdict |
|---|---|---|
| S4731 | reach ok, codegen 3 fail | DETECTED |
| S4732 | reach ok, codegen 4 fail | DETECTED |
| S4733 | memfnarms 25 fail | DETECTED |
| S4734 | reach ok, codegen 84 fail | DETECTED |
| S4735 | reach ok, codegen 13 fail | DETECTED |
| S4736 | reach ok, codegen 3 fail | DETECTED |
| S4737 | reach ok, codegen 3 fail | DETECTED |
| S4738 | reach ok, codegen 8 fail | DETECTED |
| S4739 | reach ok, codegen 22 fail | DETECTED |
| S4740 | memfnarms 1 fail (gate case adv-site_kind-stated) | DETECTED |
| S4741 | reach ok, codegen 6 fail | DETECTED |
| S4742 | reach ok, codegen 6 fail | DETECTED |
| S4610 (re-anchored) | reach ok, codegen 19 fail, corpus 28 fail | DETECTED |
| S01 / S1020 / S227 / S4063 / S4130 / S4252 | codegen 13 / memfnfinder 1 / scanedge 11 / prodemit 60, 95, 56 | DETECTED |
| S596 / S614 / S615 / S72 / S78 | candoracle 1 / corpus 2 / corpus 6 / codegen 3 / corpus 6 + mlinediff 1 | DETECTED |
| S680 (re-anchored) | reach ok, corpus 41 fail | ANOMALY: PRE-EXISTING, not U1's |

**S680's anomaly is the plant's own output, at BASE too.**
- The compile gate sees the generated `it_` counter "set but not used" under -Werror (gcc-16).
- Measured: BASE (700d9a6f9) plus S680's plant and U1 plus the same plant emit `(ab){2,4}` byte-identically, apart from the output file's own header name. Both fail `gcc-16 -Wall -Wextra -Werror` with the same error at gen.c:326.
- So the plant needs a warning-clean shape. That is the row's existing debt, which U1 does not move (the identity sweep is 0 movers). It is NOT fixed here: the owner said "nothing is fixed beyond U1".

**Scope note:** one corpus arm's scratch went to the system per-user temp (`/var/folders/.../T/tmp.*`) rather than the temp root, a harness child's mktemp. It was gone at the end of the run.

## G2 and suites

- **G2 generator unit (`run_g2.sh --quick --units k1`):**
  - g2_gen: 14106 sites, 0 render / 0 refusal / 0 vocab / 0 api fails; checks failed 0.
  - Refusal+API cases: 1353 (BASE 1341, +12 for U1's walker cases).
  - The first run had "refusal fail 3". Cause: three non-ADVANCE stride controls inherited VM_SPAN from `st_ref_base`. Fixed by stating UNSTATED.
- **Full `make test-memfn-g2` (quick), BASE vs the build on the Mac:**
  - Both fail the SAME 7 checks, the FAIL lines identical with their numbers: the SIMD family, window floors, find-any, mfind, and rows (b) `fn/mfind-w16 fn/mfind-w32` never chosen, which are x86 rows.
  - Pre-existing on the Mac, not U1's. The Linux/cloud G2 is the verdict of record.
- **Forms D27 oracle** (memfn/tests/g2/forms_oracle/run_selftest.sh, unedited): SELFTEST OK, plants RED, 2,571,673 cases with 0 bad.
- **Builds:** `make CC=gcc-16` is clean (0 warnings). `make strict CC=gcc-16` reports "whole tree compiles clean with -Werror -Wshadow".
- **`make test-codegen CC=gcc-16`:** rc 2. Both FAILs are pre-existing on BASE:
  - [SABAFTER] S4696 (`K_RUN`): BASE has it.
  - [K100] in run_size_term.sh: python 3.9's `re` raises "multiple repeat" on the possessive. BASE run_size_term.sh gives the same FAIL.
  - The R-54 U1 block: 5/5 PASS.
- **Memfn and limits checks:**
  - test-memfn-link (C15, C16, the R-28 4 KB stack bar, largest frame 3488): 12/0.
  - test-memfn-finder: 4/0 + 28972/0.
  - test-memfn-rows: 295/0 + 119/0, ask judge `fd/P2 fd/S192 fd/S-step`.
  - test-memfn-manifest: 15/0.
  - run_deleg_sites (C10): 14/0.
  - run_arm_pins: 409/0, 91 gate cases.
  - limits_check: 45/0.
  - start_readers_check: pass.
- **reach_equal** (`--born fd:S192,fd:S-step`, MF_TRACE-only builds of BASE and the build, 4 arms):
  - **First run: RED, rc 1.** 32 / 32 / 80 patterns differed in the '' / -fmemfn-simd / -e utf8 arms (vm 0). Every difference read "base None, head 0" (`arms/generic`, `arms/mismatch_inplace`, ...).
  - **Cause:** the trace prints the WHOLE registry at exit once any selection arms it. On these patterns the only kit selection at HEAD is the STAY ask, so the born row arms a process BASE never armed. Checked on `[a-z]*$`: BASE prints 0 REACH lines. HEAD prints 41, all 0 except `fd/S-step asked=3`.
  - **The rule added:** a narrow, counted rule in reach_equal (the file the text already has this lane edit for `--born`). A pattern "armed by a born row" compares equal ONLY IF all three hold: BASE printed no REACH line, HEAD's born rows were asked (> 0), and every other HEAD key is 0. Its count is printed per arm.
  - **Second run: GREEN, rc 0, 0 patterns differing.** Armed-by-born counts are 32 / 0 / 32 / 80, exactly the first run's differing sets. Row sets: base 38, head 40 (+ fd/S192, fd/S-step). Failing-compile sets are equal (578/578; utf8 506/506), and REACH_DROPPED is 0.
  - **Born reach at HEAD:** S192 asked 167 (utf8 4), S-step asked 2364 (utf8 9612), vm 0. Chosen is 0 for both rows, because STAY rows decide at the ask only (rows_check's ask judge agrees).
  - **This rule is NOT in rev 4.1's text.** See TEXT vs REFERENCE item 9.
- **MF_SITE_ABI readers, re-pinned by grep:** memfn/include/memfn.h:39 and memfn/NOTES.md:97. Every other hit is history (spans_design.md :472-475 names the rule).
- **summary_lint --drift:** rc 0, with one drift (search_kit.md vs memfn/CLAUDE.md) that predates the lane. memfn/CLAUDE.md is untouched here.

## Cloud run

- **What runs:** `scripts/cloudrun --owner kit --kind test --name spansu1-<sha7>`, from the worktree, as the LAST act after `scripts/lanecheck` printed DONE rc=0. It runs the cloud `make test` (the shard jobs of CI) on this branch's tip.
- **Dry run** (at 023bc5b6b, one commit before this section): "cloudrun: DRY-RUN would push 023bc5b6b -> origin cloud/kit/test/spansu1-023bc5b and record owner=kit kind=test in /var/tmp/pcrec-claude/.cloudrun/ledger.tsv".
- **The real dispatch** pushes the report's final commit, the branch tip. Its printed line is in the reply to main, because it is produced after this file is committed.
- **The verdict reaches kit** as CLOUD-DONE through queuewatch. The lane does not wait for it.
- **What the cloud may show:**
  - It runs `make test` only. d3floor (test-axes) and G2's full family are not in it.
  - The C3 pins are hand-inferred (STATE AT HANDOFF). If they are off by the reference python's verdict on N7, the rxtsource section names it.

## Charter-vs-committed checklist

| charter item | committed |
|---|---|
| premise test first (0 movers both bases; plant 1,728 / 0) | yes: reproduced exactly |
| STEP 1: F106-F110 in the text, committed alone first | yes: 604f08ebe (spans_design.md only) |
| STEP 2: code from the text; every reference difference a line | yes: 8 lines above |
| identity sweep, every stream, byte + utf8: 0 movers, 0 asymmetric | yes: 0/0 on all 11 streams at both bases |
| U1 plant (`body` no class) and `need` shape RED at 1,728 / 0 | yes: 1,728 / 0 both, rc 1 |
| every sabotage row/plant the text names, on its net | yes: S4731-S4742 (map above); mech verdicts above |
| G2 + forms D27 oracle | yes: generator 0 fails; full G2 = BASE's set on the Mac; oracle SELFTEST OK |
| make / strict / test-codegen (gcc-16), link checks | yes: clean / clean / 2 pre-existing BASE fails / 12/0 |
| MF_SITE_ABI readers re-pinned by grep | yes: memfn.h, NOTES.md |
| `-fno-scan-edge` floor measured, DIFFER_PINS cell, c-vm ASSERT_ZERO | yes: 1279/0 `.*=.*` |
| no `make test` on the Mac; cloud test last | yes |
| lanes/CLAUDE.md + every dir CLAUDE.md whose files change role + history index | yes: lanes, tests/memfn (mfstay_count.py, reach_equal `--born`), docs/design/memfn (rev line), history index |
| no edit outside memfn/ beyond the text's pcrec hunks, grep-found re-pins and the D27 one-liner | yes: the pcrec hunks are the ones rev 4.1 names (emit_dfa.c, emit_vm.c, memfn_sites, internal.h, scanedge.c, limits_check) |

## STATE AT HANDOFF

- **Branch:** lane/spansu1. The tip is the report commit, named in the reply to main. Not merged.
- **Last rulings-file entry applied:** the owner's (via main) 2026-12-20 "Start no new items ... finish U1 as briefed".
- **Validation:** complete on the Mac (numbers inline). The cloud `make test` was dispatched as the last act; its verdict was not awaited. The Mac suite lock was released.
- **LINUX LEGS FOR MAIN'S LANDING.** These cannot run on the Mac and are stated, not deferred work of this lane:
  - The d3 regen (`regen_pins.py --only d3`). It needs GNU ld `--wrap`. The N7 row adds one corpus pattern, so d3_floor.tsv's `compiles` (pop_band 0) gains +1 per cell. That gate is in test-axes, not make test.
  - The C3 pins. These were INFERRED, not regenerated: C3_PASS 41902 and C3_VERIFIABLE 45386 (+4 from verify_rxt.py on N7 in isolation; the Mac's python is 3.9, not the 3.14 reference).
- **Scope incident:** one regen_pins run picked up LOGNAME=fdicostanzo and created two empty directories under /var/tmp/pcrec-fdicostanzo (outside the mandate). They were mine and empty, and were removed with `rmdir` at once. Every later run sets PCREC_TMPDIR=/var/tmp/pcrec-claude.
- **Left unedited:** a stale `dfa_edge_stays` mention in a comment in tests/base/eol_scan_avoidance.rxt:362 (a `#` comment, not a reader).
OWED: none
