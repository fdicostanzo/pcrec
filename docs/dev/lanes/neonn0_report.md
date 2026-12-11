# neonn0 — NEON V unit N0: the one diff primitive and the arm64 table-check rules

## Summary

Unit N0 of `docs/design/memfn/neon_v.md` rev 2.2 (§11's N0 row, §8.4 rules 1-8), built on lane/neonn0 from
f7a55c08c under the owner's build go R-4 ("NEON V: go"). Two commits of substance, the diff primitive first and
alone:

1. **The ONE line diff primitive** (`tests/memfn/target_text.py`: `diff_records`, `diff_lines`, `moved_out`).
   Ordered `(op, line)` records (` `, `-`, `+`); GNU diff where `diff --version` says GNU (its three line
   formats), else `git diff --no-index` with the pinned flags (`--no-color --no-ext-diff --no-textconv
   --diff-algorithm=myers --minimal -U0`) under `GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null` (every other
   `GIT_*` variable dropped, cwd the scratch dir), the hunks re-assembled with both texts by their `@@` positions
   and each hunk checked against the texts. A tool rc other than 0/1 raises `DiffError`; the records must
   re-assemble both texts or it raises. Lines split at `\n` only (python's `splitlines` also splits at `\r`, `\f`:
   neither tool does). The six call sites: C18's four (`diff_lines` moved out of simd_floor_check.py into the
   primitive) and `moved_out`'s two outside readers, C11 (libc_census.py) and emit_sweep.py's `same_but_target`,
   re-pointed by the primitive itself (their call lines are unchanged). C18 gains the STANDING control, run first
   on every run (and alone with `--diff-control`): a known pair's ordered records, then the x86-64-v3 `(?i)cat`
   cell read as a mover. `PCREC_DIFF_BRANCH=gnu|git|compare` forces a branch; `compare` is r214 N0-6's dev-box
   one-off (both branches on every C18 diff; a count line, a FAIL on any difference).
2. **The arm64 table-check rules** (memfn/tests/check_targets.sh), for a family whose level does not exist yet:
   per-family floor and enable-one-token columns of the check (aarch64 `-march=armv8-a+nosimd`, `neon` ->
   `+simd` appended to the base's `-march=` word); rule 1's no-needs compiler control; rule 2's FLOOR cell in
   admission; rule 3's "no level: SKIPPED, counted" with rule 6's per-family floors (NEEDS_FLOOR x86 2 / aarch64
   0, FLOOR_VOCAB 20 / 1) applied unconditionally, so a SKIP under a floor > 0 is a MISMATCH; rules 4-5's
   needs-suffice cell over BOTH G2 generators (g2_vspan_gen gains the `G2V KIT TEXT BEGIN/END` markers) cut by the
   name grammar, selectors dropped, INSTANTIATED by one extern use per kept function, at floor + enable(each
   need), host-family levels only, `top` per host family; rule 7's stamp tokens; rule 8's tool resolution (make,
   make strict and run_targets.sh pass `TARGETS_GCC`; every gcc rc but 0 a MISMATCH; the `targets.check` stamp
   gains levels.def, includes_c.def, the library and both generators as deps). The Mac reads GREEN at N0.

N0 moves no emitted byte (emit_sweep below). Drills: `docs/design/memfn/neon_v/n0_built_drill.sh` re-runs §13 item
11's rows against the BUILT check (18 drills, 0 failed); the design drill n0_drill.sh still reads 23/0 with the
new markers.

## Premise

All four held, measured at f7a55c08c before any edit:
- `git rev-parse HEAD` -> `f7a55c08c044f8fb7068cb53e8e1b691991051c2`.
- neon_v.md line 3: `STATUS: PROPOSED, rev 2.2 (lane neonvd4, 2026-12-10; ...`.
- `bash docs/design/memfn/neon_v/n0_drill.sh <scratch>` -> rc 0, last line `n0_drill: 23 drills, 0 failed; the
  needs-'' plant reads: RED (inlining failed in call to 'always_inline' 'vminvq_u8'); on the generator-rendered
  q16 text: RED (...); today's capture: MISMATCH (rendered no helper of stamp q16)`.
- `bash memfn/tests/check_targets.sh` on this Mac -> rc 1, the three MISMATCH lines (`the host family
  MF_FAM_AARCH64 compared no target against gcc -march`, `the features control compared no target`, `level
  admission compared 0 admitted and 0 refused (both must be >= 1)`).

## Commits

- `1e6142cd9` memfn checks: the ONE line diff primitive (NEON V N0, first commit; neon_v.md §8.4).
  tests/memfn/target_text.py, tests/memfn/simd_floor_check.py, tests/memfn/CLAUDE.md. Separable: it may land alone.
- `24acb4664` memfn targets check: the arm64 table-check rules (NEON V N0; neon_v.md §8.4 rules 1-8).
  memfn/tests/check_targets.sh, memfn/tests/g2/g2_vspan_gen.c (the BEGIN/END markers), Makefile (TARGETS_GCC and
  LIBPCREC to the `targets.check` stamp and `make strict`; the stamp's deps), tests/memfn/run_targets.sh
  (TARGETS_GCC pass-through), memfn/tests/CLAUDE.md + NOTES.md, docs/design/memfn/neon_v/n0_built_drill.sh + its
  CLAUDE.md entry.
- the report commit (this file + the lanes history index entry): docs only.

No mech row was added and no sabotage id taken (R-5's S4500-S4509 unused): the needs-`""` row is N3's (r214
ENUM-4), and the diff control is a STANDING row of C18 by design, not a mech row.

## Gates

Mac (aarch64, gcc-16 16.2; Apple clang where named), at the code tip 24acb4664, under worktrees/.mac-suite.lock
(owner line `owner neonn0`; waited ~50 min on neonn1's hold, 20:44-21:38). Each gate by rc and LAST line.

| gate | rc | last line |
|---|---|---|
| `make CC=gcc-16 -j8` (rebuilds `build/targets.check`) | 0 | stamp: `targets-check: ok: 2 families, 4 targets, 1 compared against gcc-16 -march, 2 skipped (another family), host MF_FAM_AARCH64, 2 host cells (2 skipped), level admission 0 admitted + 0 refused against gcc-16, features complete at 1 targets over 1 vocabulary tokens, needs suffice at 0 levels (3 skipped), 2 host-family legs SKIPPED (rule 3)` |
| `make CC=gcc-16 test-memfn-targets` | 2 | `make: *** [test-memfn-targets] Error 1`: part 1 (the table check) PASS; the one FAIL is run_targets.sh's own guard `the section checked nothing past its first two parts` (parts 3-4 are x86-only on arm64). PRE-EXISTING SHAPE: at the base part 1 also failed. Gate moves to N2 by r212's RULING N0E-1 (Deviations 1) |
| `make -k CC=gcc-16 test-memfn-rows test-memfn-finder test-memfn-link` | 0 | `checks failed: 0` (link, the last); no `*** [` line in the log; per-part `checks failed: 0` x 6 (rows 5 / 33, finder 888 / 4 / 28954, link 12 passed) |
| `python3 scripts/m6read_check_sab_anchors.py` | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` |
| `bash memfn/tests/run_g2_win.sh --plant-check` | 0 | `plant-check: 39 plants, 39 edits, 0 bad` |
| `bash memfn/tests/run_g2_pres.sh --plant-check` | 0 | `plant-check: 34 plants, 40 edits, 0 bad` |
| `bash tests/memfn/run_proof.sh --plant-check` | 0 | `plant-check: 6 plants, 6 edits, 0 bad` |
| `bash tests/memfn/run_wreply.sh --plant-check` | 0 | `plant-check: 2 plants, 4 edits, 0 bad` |
| `CC=gcc-16 python3 scripts/emit_sweep.py --ref f7a55c08c --tree-rev 24acb4664` | 0 | `emit_sweep: DONE rc=0`; 22 stream lines, every one `movers=0 asymmetric=0`; `SELF-CHECK PASSED` (657.5 s) |
| the same `--extra=-fmemfn-simd=x86-64-v3 --no-differ-floor` | 0 | `emit_sweep: DONE rc=0`; 22 stream lines, every one `movers=0` (799.3 s) |
| the diff control alone, `simd_floor_check.py --diff-control` (git branch) | 0 | `checks failed: 0`, after `PASS: diff control: x86-64-v3 '(?i)cat' reads mover (git branch; SIMD FUNC(s) rx_mf1_ofsskip)` |
| `make CC=gcc-16 test-memfn-simdfloor` (C18 on the Mac, §8.4's "N0's gate records it") | 2 | `checks passed: 24562` / `checks failed: 1450` (base, §13 item 13: 2397 / 22529) |
| `VALIDATE_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` | 0 | `== mech FIELD VALIDATION COMPLETE: 1700 definition(s) valid ...`; the four rows anchored in files I edited (S2968, S3516, S3517, S3588) each find their BEFORE text once |

**THE MAC C18 COLUMN at N0's tip** (r214 RULING: name the legs). Every one of the 1450 FAIL lines is toolchain-bound:
C9's compiles by bare `gcc` = Apple clang (`unsupported argument 'x86-64-v2' to option '-march='` x 5 cells, and
`__trunc64` at the no-`-march` cell: 362 + 1086), (b)'s `gcc -E -P` by bare `gcc` (181: Apple clang preprocessing
x86 text under its family guard), and `no clean mover to plant the controls on` x 2 (every mover carries a C9/(b)
issue, so the PLANTS are not reached). No FAIL line is a diff-built leg. So the diff legs JOIN the Mac column: the
standing diff control (2 PASS), the per-cell text legs ((c), PLACEMENT, EXCLUSIVITY, (d), V head), the movers and
their floors (`x86-64: population at or above its floors (74, 74, {'w16': 74})`, `x86-64-v3: ... (105, 105,
{'w32': 105})`), the 13 named witnesses and the span-witness floor, beside the base's dumper floors, T-table pins
and SPAN-SEED pairs. The toolchain-bound legs (C9, (b), the -O0 nm/objdump legs, the plants behind them) stay LINUX
arms; rule 8's re-pointing of C18's compilers/symbols/objdump is N2's (§8.4's C18 row).

**The drills, each planted defect RED and the tree GREEN** (`bash docs/design/memfn/neon_v/n0_built_drill.sh
<scratch>`, rc 0, last line `n0_built_drill: 18 drills, 0 failed`). Per check change:
- rule 1 (no-needs control): tree `targets-check: ok: ...` GREEN; plant armv8-a features "" -> `targets-check:
  MISMATCH MF_TGT_ARMV8_A: the floor plus its features (no needs) (-march=armv8-a+nosimd) does not define what
  -march=armv8-a does: > #define __ARM_FEATURE_NUMERIC_MAXMIN 1 ...` RED.
- rules 3/6 (SKIP under a floor): tree `targets-check: level admission SKIPPED: host family MF_FAM_AARCH64 has no
  level` GREEN; plant aarch64 floor 1 -> `targets-check: MISMATCH level admission SKIPPED on host family
  MF_FAM_AARCH64, whose floor is 1 levels` RED.
- rules 2/4 (prototype q16 row + N2's spliced helpers, G2_TEXT_DIR): gcc-16 and Apple clang each `ok` with
  `level admission 1 admitted + 1 refused` and `needs suffice at 1 levels` GREEN; plant needs "" -> `targets-check:
  MISMATCH level LV_A64_Q16 (stamp q16, needs ''): its rendered text does not compile at -march=armv8-a+nosimd, so
  the needs are too weak for its intrinsics: the intrinsic vminvq_u8 needs ...` RED (gcc-16; Apple clang:
  `__builtin_neon_vld1q_v`). That line is the needs-suffice leg's own (admission isolated: it is a separate line).
- rule 5 (name grammar): plant today's capture -> `targets-check: MISMATCH level LV_A64_Q16 (stamp q16, needs
  'neon'): no G2 generator rendered a helper of stamp q16 at armv8-a, ...` RED.
- rules 4/5 on x86 (the generators' real x86-64-v3 text, Apple clang -target x86_64): w16 and w32 each `needs
  suffice: level LV_X86_W.. compiled at ...` GREEN; plant w32 needs "" -> `MISMATCH level LV_X86_W32 (stamp w32,
  needs ''): its rendered text does not compile at -march=x86-64 -mno-sse ... _mm_set1_epi8 ...` RED; plant the V
  selector kept -> `MISMATCH level LV_X86_W16 (stamp w16, needs 'sse2'): its rendered text does not compile ...` RED.
- the diff primitive (C18's standing control): tree `PASS: diff control: ... reads mover (git branch ...)` GREEN;
  plant the Apple diff as the GNU branch (`PCREC_DIFF_BRANCH=gnu` on the Mac) -> `FAIL: diff control: the gnu branch
  reads the known pair as 'DiffError: gnu diff exited 2: ...'` RED; plant today's reading (an empty diff,
  monkeypatched) -> `FAIL: diff control: x86-64-v3 '(?i)cat' reads NOT a mover (git branch): the diff reads empty?`
  RED.
- the design drill still holds with the new markers: `n0_drill.sh` -> `n0_drill: 23 drills, 0 failed; ...`.

check_targets.sh runs in seconds on the Mac (the drill's 12 runs together under 2 min): no parallelism review
needed. 

**LINUX LEGS, owed to the manager (dev box, x86-64, GNU gcc 15.2 and GNU diff; tree = lane/neonn0)**, each with the
line that passes. Dry-run here: `make -n` expands each target to the commands named (`TARGETS_GCC="gcc"
LIBPCREC="build/libpcrec.a" bash memfn/tests/check_targets.sh` under strict; `CC="gcc" bash
tests/memfn/run_targets.sh`), and `VALIDATE_ONLY=1` reads the mech rows' fields.
1. `make -j16 && make test-memfn-targets` -> `checks failed: 0`; its part 1 line `targets-check: ok: ... host
   MF_FAM_X86_64 ... level admission A admitted + R refused ... needs suffice at 2 levels (0 skipped), 0
   host-family legs SKIPPED (rule 3)`, R being today's refused count + 2 (the floor cell refuses w16 and w32).
2. `make strict` -> `strict: whole tree compiles clean with -Werror -Wshadow; the kit's target table check passes`.
3. `make test-memfn-simdfloor` -> `checks failed: 0`, with `PASS: diff control: the gnu branch reads the known
   pair's 6 ordered records` and `PASS: diff control: x86-64-v3 '(?i)cat' reads mover (gnu branch; ...)`.
4. r214 N0-6's ONE-OFF: `PCREC_DIFF_BRANCH=compare make test-memfn-simdfloor` -> `PASS: diff branches compared: N
   calls, 0 with different records` (N > 0; any difference prints `DIFFER:` lines and FAILs); and
   `PCREC_DIFF_BRANCH=git make test-memfn-simdfloor` -> `checks failed: 0` (the forced git branch over C18's
   population).
5. `make test-memfn-stamps` (C11, moved_out's reader) -> `checks failed: 0`.
6. the touched suites' mech rows: `bash tests/mech/run_sabotage_matrix.sh S725 S726 S1895 S1896 S1897 S1898 S1899
   S2975 S2976 S2977 S2978 S2979 S2980 S2981 S2994 S2996 S3003 S3004 S723 S724 S730 S3515 S3516 S3517 S3530 S3532
   S3533 S3534 S3535 S3536` -> each row its declared verdict (S726 DETECTED by the needs-suffice MISMATCH line, S2994
   by admission), as at the base.

## Deviations

1. **`make CC=gcc-16 test-memfn-targets` is not green on the Mac at N0** (§11's N0 gate). check_targets.sh, its
   part 1, IS green (the gate's reachability r212 N0E-1 asked for); the section reds on run_targets.sh's own guard
   because its parts 3-4 are x86-only, and the arm64 cell that fills them is N2's (r214 ENUM-1). Applied r212's
   RULING N0E-1 as written: "If it still cannot be, the gate moves to N2." Not changed here (the guard is honest).
2. **levels.def's ORDER text and memfn.h:2050's "ascending width within a family"** (§8.4's check_targets row, r214
   ENUM-7) are NOT edited: §11 puts levels.def's ORDER text and memfn.h's sentences in N2's package, and a memfn.h
   edit is not N0's to make. N2 carries them.
3. Added beyond the letter, each small and stated: `simd_floor_check.py --diff-control` (the control alone, so the
   Mac gate can run it); `PCREC_DIFF_BRANCH=gnu|git|compare` (the forced branches and N0-6's one-off as a mode of
   the primitive, over exactly C18's population); check_targets.sh's `G2_TEXT_DIR` (drills only, beside the
   existing TARGETS_DEF/LEVELS_DEF overrides) and one `needs suffice: level L (stamp S) compiled at FLAGS` line per
   compiled cell (a positive signal a drill reads when other legs are red); diag_summary reads Apple clang's
   `'X' needs target feature` form too; the primitive splits lines at `\n` only (python's `splitlines` would split
   at `\r`/`\f`, which neither tool does).
4. The primitive pins `--minimal` with myers (the note's argv) and drops every `GIT_*` variable besides the two
   config pins, cwd the scratch dir (a repo's local config cannot reach it).
5. Rule 8 at N0 covers check_targets.sh (TARGETS_GCC from make, strict, run_targets.sh); its optional preprocessor
   host cell `clang --target=aarch64-linux-gnu` still names `clang` (SKIPPED and counted where absent, as before).
   C18's tool resolution (its bare `gcc`, `nm`, `objdump --disassemble=`) is N2's per §8.4's C18 row.
6. A Mac C18 re-run was added to the gates (§8.4 says N0's gate records it); recorded above.
7. The N0-6 dev-box one-off could not run here (no GNU diff on the Mac); it is Linux leg 4.

## STATE AT HANDOFF

OWED: none (no queued run; the Linux legs go to the manager as commands, per the brief).

N0 is BUILT on lane/neonn0: the diff primitive (1e6142cd9, first and separable) and the check rules (24acb4664),
plus this report. Mac gates as in Gates (the targets section moved to N2 by r212's RULING; every other named Mac
gate green; zero movers on both emit_sweep arms). Linux legs 1-6 are the manager's, as commands with their pass
lines. No queued jobs, no lock held (worktrees/.mac-suite.lock released at ~22:12). Rulings file read through R-6
(last entry applied: R-6; R-5's id range unused). The next unit, N2, picks up: levels.def ORDER text + memfn.h
"within a family" (Deviations 2), NEEDS_FLOOR aarch64 0 -> 1 in check_targets.sh, run_targets.sh's arm64 cell
(which also turns the Mac targets section green), C18's rule-8 tool resolution and its arm64 cells.
