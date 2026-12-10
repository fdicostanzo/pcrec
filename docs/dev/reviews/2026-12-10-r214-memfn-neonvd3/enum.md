# CRITIC enum: r214 memfn-neonvd3

## Findings

### Step 1: enumerating sites re-derived by grep at W (fe541e182), BEFORE diffing against §8.4

Greps (`git -C W grep`, excluding docs/, studies/, *.md, and the denylist): `mf_levels(`, `MF_NLEVEL`, `levels\.def`,
`kit_target_levels`, `kit_level(`, `simd_levels`, `list-cpu-targets`, `targets\.def`, `MF_TGT_`, `test_march`,
`MF_INC_LEVEL`, `host_has`, `FORM_IDS`, `CARD_FORMDEP_COUNT`, `MEMFN_FORMS`, `skip_arm`, `immintrin`; a stamp-literal
census (`(__w|[^a-z0-9_]w)(16|32)`, `__w(`, `__w%`, `_b(`: 60 files outside tests/mech/sabotages); and NEW this
round, every BARE `-fmemfn-simd` (the HOST family's default target list, so a host-keyed target enumeration).
r212's E1-E17 all re-found at the same lines. Changes vs r212's E-table:

| # | site | enumerates | in rev 2.1? |
|---|---|---|---|
| E1-E17 | as r212 n0enum (check_targets.sh, C18, target_text, run_g2_pres, simd_guarded_check, targets_check.c, dumper, libc_census `--levels`, emit_sweep target_table, d27.py, run_cli_tests mf_rows/xt_*, run_axes/memfn_arm, gate.c/fields.def, vany/vrun/ofsskip MF_NLEVEL, literal x86 lists, TEST_SECTIONS/shards/trailer, C4) | unchanged | §2/§8.4 now name E1, E2, E3 (header half dropped, P1-4), E4, E10, E16 (N3); E8 still unnamed (see E18) |
| E18 | tests/memfn/libc_census.py :304-321, :406-424 (C11's movers half; `make test-memfn-stamps`) | the ON layer is BARE `-fmemfn-simd`: the host family's default target (x86-64 on the dev box, armv8-a on the Mac) | **MISSING** (ENUM-5) |
| E19 | tests/memfn/run_targets.sh §4/§4b (:212-363) | host branch `[ "$host" = x86_64 ]` around every artifact + consumer cell | named (P1-5's cell), but the branch is not (ENUM-1) |
| E20 | tests/memfn/simd_floor_check.py's host TOOLS: `gcc` (:475, :536, :542, :657), `nm` (:343, :546), `objdump --disassemble=` (:353) | the compiler/binutils per cell, hard-coded | **MISSING** (ENUM-3; the diff half is N0E-6, N0's) |
| E21 | memfn/tests/g2/g2_pres_run.c :240-252, :609-625, :992 (the driver's per-width arm-entry counts, by LOAD SIZE) | widths 16/32 | implied by "the driver prints per stamp" (ENUM-2) |
| E22 | tests/mech/run_sabotage_matrix.sh as the runner of N2's needs-`""` row | rows x host | N3 only (ENUM-4) |
| E23 | tests/memfn/reach_equal.py DEFAULT_ARMS (bare `-fmemfn-simd`), tests/memfn/run_wreply.sh FLAGSETS (bare), tests/cli/run_cli_tests.sh :2590 (bare), d27.py :711/:735 (bare) | host default | not named; fine: reach_equal is opt-in BASE-vs-HEAD; the others' witnesses reach no V site (longest class `.{1,3}`, `(ab)c?userpass`, d27's `{3}`) |
| E24 | tests/memfn/routing_shape.py (C11's routing leg) | helper names by `fn__\w+` | fine: stamp-agnostic (:128, :134) |
| E25 | scripts/emit_sweep.py arms `-fmemfn-simd=x86-64` (:536-568, :2291), tests/memfn/g1_span_vector.py LAYERS (:49), tests/memfn/stamp_mover_census.py, tests/subst/cli_option_census.py, tests/memfn/run_proof.sh | literal x86 / historical / option census | fine (never reach the row) |

### ENUM-1: P1's witness cell ("+1 armv8-a consumer-TU cell" in run_targets.sh §4b) lands inside an x86_64-only branch: it can run only where it cannot compile
CONFIRMED (reading + host probe). Severity: build (P1's only runtime witness never runs: a check that cannot fail).
Effort: small (an aarch64 host branch, its own RAN floor and skip count). Blast radius: P1 / N2 gate, the P1-5 ruling.
§2 row "`tests/memfn/run_targets.sh` §4b (:307-324, x86 cells only) | +1 armv8-a consumer-TU cell (the artifact, then
a TU using `vld1q_u8` after it): P1's witness [r212 P1-5] | N2"; §8.4 last row; §11 N2 "run_targets.sh's armv8-a cell".
At W, all of §4 and §4b sit in `if [ "$host" = x86_64 ] && [ -x "$PCREC_BIN" ]; then` (:212), closed at :359-363
by `elif [ "$host" = x86_64 ]; then bad ...; else skip "pcrec artifact cells: host is $host, not x86_64 (counted:
$((ART_GCC_CELLS + CONSUMER_CELLS + 6)))"`; `host="$(uname -m)"` (:97) reads `arm64` on this Mac (run). The §4b
cells call bare `gcc` (:345 `ccell`). So a cell added "to §4b" runs only on the dev box, where gcc cannot compile a
TU holding `<arm_neon.h>`/`vld1q_u8`, and is skipped on the Mac, where it could. It also inherits x86 literals:
`CONSUMER_CELLS=4` (:84, a RAN floor `cran -ge`), the skip count above, `fskip ... x86-64 x86-64-v3` (:307).
r212 P1-5's ruled fix ("a run_targets.sh §4b armv8-a cell") is APPLIED as worded, but the wording carries the defect.
Fix shape: the armv8-a cell in its OWN host branch (`arm64|aarch64`), compiled with the box's gcc-16 AND Apple clang
(§3.7), its own RAN floor literal, SKIPPED-and-counted on an x86 host (the shape §8.4 states for every other check);
§2's row says so. Its control: with P1 reverted (the early return restored) the cell is red (the N3 mech row's
detector could then be this cell, not only C9's arm64 cell).

### ENUM-2: run_g2_pres.sh's fix shape floors every level a pass target ADMITS; vrun serves no arm64 level (N1-2), so the stamp-keyed q16 cell at the Mac's armv8-a pass is a cell that structurally reads 0 (CELLFAIL), and K38-3 coverage demands a target for a level this family never exercises
CONFIRMED (the script's own function, re-keyed as the note prescribes, on proto-row's level table; vrun at
armv8-a in proto-row). Severity: build (the Mac half red by construction; the same rule makes the dev-box coverage
loop's "SKIPPED" the only thing between it and red). Effort: small. Blast radius: run_g2_pres.sh (test-memfn-g2
section 4p). §8.4 row `run_g2_pres.sh` ("coverage per host family ...; the driver prints cells per STAMP and
`cell_checks` reads ` <stamp>=`; `CELL_FLOORS` per family; on the Mac the pass list gains `armv8-a` ...; `host_has`
answers by family"); §2 same; r212 N0E-8 (fix applied as ruled; this is what the ruled shape still misses).
- The family rule (run_g2_pres.sh :150-160, :542-568): "on a pass whose target admits the level ... a cell at 0 a
  named failure"; "admits" = `target_text.admitted()` = family equal AND needs within features (target_text.py :51-53),
  i.e. NEEDS, not service. proto-row's level table (level_table's own python, built against each tree):
  `admits armv8-a q16` (row tree), `admits armv8-a` (base).
- The pres family exercises vrun (g2_pres_gen.c :217, :1063-1066 counts `__w16(const`/`__w32(const` helpers). N1-2
  (IN FORCE): vrun's `ops_of`/`mfind_simd` do NOT gain an arm64 row. proto-row at `-fmemfn-simd=armv8-a`:
  `(?i)union.*?select`, `(?i)foobarbaz` -> `RX_MEMFN_FORMS "none"` (both trees).
- Repro (`enum/cell/`): `cell_checks` extracted verbatim, ` vw$vw=` -> ` $stamp=` (the note's re-key), CELL_FLOORS +
  `q16:1:1:1`, cells line `G2P cells q16=0,0,0` at pass `armv8-a.0` -> `CELLFAIL: armv8-a.0: q16 U: 0 arm entries (a cell
  that measures 0)` (and L, A). Any CELL_FLOORS value reds it; no value makes it measure something.
- Coverage (:802-814): "every level the kit lists is admitted by a target this run's pass list runs on this host,
  else ... a named failure". On the Mac the note satisfies it by adding armv8-a, which runs the cell above.
- Also: the driver counts arm entries by LOAD SIZE (g2_pres_run.c :250-252 `n == 16` -> bit 0), so "prints per
  stamp" needs the (family, vw) -> stamp map handed to it; any 16-byte load (a compiler-vectorised scalar loop
  under -O2 instrumentation) would be booked to q16 at armv8-a. Not named.
Fix shape: the family rule's population is "levels the target admits AND vrun SERVES" (N2-1's own wording, "admits a
level THIS KERNEL SERVES", applied to this check), read from a fact vrun declares (as vany's `vany_levels`, N2-4),
never from a name; a served-nothing level is EXACTLY 0 at every pass (that becomes a real control at armv8-a: vrun
must render no arm64 arm), and coverage asks a target only for served levels. Then the Mac's armv8-a pass is the
exactly-0 witness, not a floored cell. State it in §8.4's row and §2.

### ENUM-3: C18's -O0 rule and C9 leg read the Mac's host tools as if GNU on ELF: `gcc` is Apple clang, `nm` prints Mach-O `_`-prefixed names, `objdump` refuses `--disassemble=`; every arm64 V mover's -O0 cell reads red and leg (1) passes vacuously. §8.4 fixes the diff tool only (N0E-6's class, unlisted sites)
CONFIRMED (C18's own functions run on the Mac). Severity: build (N2's gate "C18 green on the Mac AND the dev box"
unreachable as written) + one fail-open leg. Effort: small (resolve the compiler per cell; strip Mach-O's `_`;
disassemble the whole object or use `--disassemble-symbols=`). Blast radius: every arm64 C18/C9 cell, the arm64
-O0 control plant. §8.4 C18 row ("the -O0 rule's level instruction per family (x86 `pshufb`, arm64 `tbl`) WITH an
arm64 control plant ...; C9 cells for arm64 (`[]`, `-march=armv8-a`, `-march=armv8.2-a`, `-mcpu=apple-m1`; gcc-16
and Apple clang)"); §11 N2 gate. Not re-opening an r212 id; the same defect class as N0E-6 (a GNU tool assumed on
the Mac), at sites N0E-6's fix does not touch.
- Code (W): simd_floor_check.py hard-codes `sh(['gcc', ...])` (:475 `-E -P`, :536 C9 -O2, :542 C9 -O0, :657 the
  -O0 control), `subprocess.run(['nm', obj])` with `re.findall(r' [tT] (\w+)$')` (:343-344) and `r' t (\w+)$'`
  (:546-547), and `['objdump', '-d', '--no-show-raw-insn', '--disassemble=' + c, obj]` (:353). No CC is passed in.
- Mac: `which gcc nm objdump` -> /usr/bin/* ; `gcc --version` -> `Apple clang version 21.0.0`. So "gcc-16 and Apple
  clang" cannot both be exercised: the check runs one compiler, and it is not gcc-16.
- Repro (`enum/p/o0probe/`): a V shape (`rx_mf1_vs0` always_inline selector -> `__w16` -> `__w16_b` using
  `vqtbl1q_u8`/`vminvq_u8`, called by `rx_search`), compiled as C18 compiles it (`<cc> -O0 -c -march=armv8-a`),
  then `simd_floor_check.o0_inline_issues(ton, {'rx_mf1_vs0': '16'}, obj, 'armv8-a')` imported from the base tree:
  Apple clang AND gcc-16 -> `ISSUE C9 armv8-a -O0: no defined function calls rx_mf1_vs0` (nm: `T _rx_search`; the
  text says `rx_search`). Leg (2) therefore never disassembles; were it to, `objdump -d --no-show-raw-insn
  --disassemble=caller` -> `error: unknown argument '--disassemble=caller'` rc 1, empty stdout -> "holds no tbl"
  (the instruction itself prints as `tbl.16b v0, { v0, v1 }, v2`, so a `\btbl\b` regex would match it).
- Fail-OPEN half (plant): the `__w16` helper made a plain `static int` (so the -O0 object DEFINES it:
  nm `t _rx_mf1_vs0__w16`) -> `family-defined issue seen: False`: leg (1) ("NO symbol of the selector's family is
  defined") cannot see it on Mach-O. The C9 nm lookup (:552 `'%s__w%s' % (fn, vw) not in defined`) has the same
  prefix blindness (red on every non-inline selector).
- The arm64 -O0 control plant the note adds (`vqtbl2q_u8(` -> scalar) is judged by this same leg, so on the Mac it
  "rejects" for the wrong reason (no caller found), and the CHECKS-1 claim "rejected by the -O0 rule alone" holds
  vacuously: the control shares the defect.
Fix shape (into §8.4's C18 row, N0's first commit or N2's): C18 takes its compiler(s) from the caller (CC, and the
arm64 cells' list gcc-16 + Apple clang explicitly), reads symbols through one helper that strips the object format's
global prefix (Mach-O `_`), and disassembles by a portable call (`objdump -d` of the whole object then a per-symbol
cut, or llvm's `--disassemble-symbols=` where `objdump --version` says LLVM); a tool rc other than 0 is a FAIL, never
an empty listing (N0E-6's rule, generalised). Control: the plant above (a defined family at -O0) must red on the Mac.

### ENUM-4: N2's needs-`""` mech row lands without its C4 allowlist row, and one unit before the `other-family` skip class it needs: on the dev box it reads MISSED from N2 until N3
CONFIRMED (C4 run on a copy with the row; matrix by reading). Severity: build (N2's `make test`/C4 red; the mech
matrix red on the dev box between N2 and N3). Effort: trivial (move the row to N3, or move the skip class + C4 row to
N2). Blast radius: run_arch_blind.sh (C4), run_sabotage_matrix.sh on the dev box. §8.4 rule 4 ("A mech row for the
plant lands with N2's row (needs `""`, detector `memfntargets`)"); §11 N2 ("the needs-`""` mech row"); §8.3 / §2 give
C4 rows only to N1's re-aims and N3's rows, and `SAB_FAMILY=arm64` + `skip_arm ... other-family` to N3 [r212 N1-6].
- C4: in `enum/tr` (row present) I added the row as S726 spells its twin (`SAB_FILE='memfn/src/levels.def'`,
  `SAB_BEFORE='"neon", MF_INC_LEVEL_Q16'`, `SAB_AFTER='"", /* SABOTAGE */ MF_INC_LEVEL_Q16'`) and ran
  `bash tests/memfn/run_arch_blind.sh`: rc 1, `FAIL: NEW architecture vocabulary: tests tests/mech/sabotages/...
  class 1 (isa-name): 1 hit(s), 0 allowed; first new at line 9: 'SAB_BEFORE=\'"neon", MF_INC_LEVEL_Q16\''`
  (the class 6 hit was my comment's "arm64"; a real row's SAB_DESC will carry one too). Base S726 carries its C4 row
  (`tests ... S726_w32_under_weak_guard.sh 1 2`). The `"neon"` anchor is unavoidable: it is the token the plant edits.
- Matrix: §8.4 rules 3 and 5 make needs-suffice compile the HOST family's levels only; on the dev box the arm64
  level's needs are never compiled, admission compares host-family levels only (check_targets.sh :343), and no other
  listed detector reads the arm64 needs. So the row is undetectable on an x86 host BY DESIGN, and run_sabotage_matrix.sh
  has no host field (`grep SAB_` there: no family/host field; `skip_arm` has three classes, :1415-1435). It needs
  `SAB_FAMILY=arm64` and the `other-family` class, both N3's.
Fix shape: the needs-`""` row lands in N3 with the other arm64 rows (SAB_FAMILY, C4 row, C4_ALLOW_FLOOR review), or N2
carries the skip class and the row's C4 row; §8.4 rule 4 and §11 say which.

### ENUM-5: C11 (libc_census.py, `make test-memfn-stamps`) enumerates the HOST's default target (bare `-fmemfn-simd`) and is not in §8.4: red on the Mac today (0 movers < floor 1), and N2 silently changes its Mac population to arm64 V movers
CONFIRMED (run, base tree, Mac). Severity: build/maintenance (a host-keyed population nobody names: K35; N2's gate
"`make test` on the Mac" includes it). Effort: trivial. Blast radius: C11's movers half. §8.4 "Every other
enumerating check" (absent); §2 (absent); §11 N2 gate "`make test` on the Mac and the dev box".
- Code (W): libc_census.py :304 `for flag in ('-fno-memfn-simd', '-fmemfn-simd'):` (bare: the host family's default
  list, cli; emit_sweep.py :529-533's U3 comment names exactly this: "bare -fmemfn-simd is the HOST family's default
  list: an arm64 host renders no vrun row"), :406-424 the movers half, :127 `MOVERS_FLOOR = 1`.
- Run: `( cd enum/tb && CC=gcc-16 timeout 110 bash tests/memfn/run_libc_census.sh --quick )` (base tree, Mac):
  `PASS: FORMS movers (SIMD-on): FORMS is not "none" exactly on the 0 movers of 956 pattern-stream artifacts` /
  `FAIL: FORMS movers: 0 SIMD-on movers < floor 1 (a population nobody counted, K35)`, rc 1. (Quick tier; minimum
  witness 956 artifacts.)
- After N2 the Mac's ON layer is armv8-a with a V level: span_seed.rxt's V sites in the default stream (run_libc_census.sh
  :27-31 names "the 6 vector span selectors") would become movers, so C11 turns GREEN on the Mac for a reason no row
  states, while the dev box keeps reading x86-64's vrun movers: one floor, two populations. P1's file-scope
  `<arm_neon.h>` is NOT set aside by `target_text.aside` at a region-less target (header_run needs an open, :73-74), which
  is harmless only because that line rides a mover (state it, or the "aside" claim in target_text.py's header is false
  at armv8-a).
Fix shape: list C11 in §8.4: its ON arm names its target per host family (as emit_sweep's U3 arm does, `-fmemfn-simd=
x86-64` / `=armv8-a`), the movers floor per family, the Mac's 0-mover red recorded as pre-existing and cleared by N2's
row (or SKIPPED-and-counted on a family with no movers).

### ENUM-6: N2's identity gate ("0 movers") also runs emit_sweep's REGISTRY-DUMP stream, which enumerates the options table through `--list-axes`; N2 moves two of its rows and the note declares neither
CONFIRMED (reading + W's dump). Severity: doc/build (the gate as spelled reads red, or a builder improvises the
declaration). Effort: trivial. Blast radius: N2's identity-gate command. §11 N2 gates ("identity gate: 0 movers at
x86 / generic / SIMD-off and at armv8-a + `<deny>`"); §2 options.def row ("+1 deny row `<deny>` ... the `span-vector`
row's doc string becomes level-neutral"); §7. The note never names `--list-axes`/the dumps stream (grep: one hit,
:687, about §4.8).
- emit_sweep.py :1707-1719: "The FIFTH stream: the REGISTRY DUMPS ... a change that re-derives what `--list-axes` ...
  prints is invisible to all four"; DUMP_SURFACES includes `--list-axes`; whole-file byte compares judged against
  `--dumps-declared-rows` / `--dumps-declared-new` (:3733-3751), "every other line byte-identical".
- W's `build/pcrec --list-axes` carries the row `span-vector	deny	any	scalar	--memfn=no-span-vector	long window
  spans of one byte set ... where the SIMD layer ...` (line 233 of the dump): the doc string N2 rewrites; the `<deny>`
  row is a new line.
Fix shape: §11 N2's identity gate spells `--dumps-declared-rows --list-axes:span-vector` and `--dumps-declared-new
--list-axes:<deny>` (and N1/P1's gates none), so "0 movers" is the judged claim, not an improvised one.

### ENUM-7 (text): two small site-text slips in the §2/§8.4 rows
CONFIRMED (reading W). Severity: doc. Effort: trivial. No r212 id re-opened beyond N2-3's wording.
- §2 finder_check row: "the floor's comment's census rule applied (floor stays 18, a floor)". The comment at
  finder_check.py :193-196 reads "the instance count, pinned (14 at S2c's table + mfind; 16 at lane mfind; 18 at
  review r79 F1/F18 ...)": its rule has re-pinned the literal to the count at every addition. Applying it gives 19;
  "stays 18" is the opposite. Say which (19, pinned AT the measure, is the house shape: K35 slack closed).
- memfn.h's "(ascending width)" is at :2050 (grep at W); §2 cites :2050 (right), §8.4's check_targets row cites
  "memfn.h:2049" (one off; r212's n0enum PROBED line had it backwards).

## PROBED-AND-HELD

- **Step 3, r212 ids against rev 2.1** (r212.md dispositions :88-132, rev 2.1 §R2.1, §2, §8.3, §8.4, §11):
  N0E-7 = P1-1 APPLIED EXACTLY (placement/BODY_OPEN keyed on a declared region, plants N/A-and-counted, arm64 -O0
  control with V_CONTROL_TARGETS per family) — but the control is judged by the leg ENUM-3 shows broken on the Mac;
  N0E-8 APPLIED AS RULED (cells by stamp, CELL_FLOORS per family, :80 unmoved) — insufficient (ENUM-2);
  N0E-9 APPLIED EXACTLY (listed with the spec hunk, OWED to a D27 author); N0E-11 APPLIED EXACTLY (N3: TEST_SECTIONS,
  shard row, trailer); N0E-12 APPLIED EXACTLY (:272, :291, :295, :552, :146-148, :677 all in the C18 row, cites hold at
  W); N2-3 APPLIED (three literals + the FORM_IDS row text; the floor wording ENUM-7); N2-7 = N34-7 APPLIED EXACTLY
  (block shape from the design, B = vw rule, floor keys per family; every cited line holds at W:
  span_vector_identity.py :94/:107/:210/:250, g2_vspan.py :220/:223/:225/:290/:301/:651/:670, span_pins.py :103,
  cards.py :794/:815/:845); N1-6 APPLIED (N3's `other-family` class) — N2's needs-`""` row predates it (ENUM-4);
  P1-5 APPLIED AS WORDED — the worded site is x86-host-only (ENUM-1).
- C18 stamp regexes "BUILT from the admitted stamps" (prototype, `simd_floor_check` HEAD imported from the base tree):
  today's SELECTOR/HELPER find 0 of the §3.3 shape (`__q16`, `__q16_b` with 3 args); built from (w16, w32, q16) they
  find the selector (stamp q16) and both helpers; ONE plant (the selector calls `__w16` at armv8-a, admitted {q16})
  is flagged. The shape holds and can fail.
- simd_guarded_check.py (E5): its `simd:` arms are pcrec compiles per `--list-cpu-targets` family target (no host
  compile), so the armv8-a arm runs on both boxes; the "every bounds row read" rule (:444-446) is met by the NAMED
  `vspan` `[0-9a-f]{17}` at armv8-a (K 17 >= 16); the vrun.c guarded_max pin (:265-282) covers `vrun-`/`mfind-` rows
  only, so `span-vector-<s>` is unpinned to its kit declaration exactly as `span-vector-w32` is today (pre-existing,
  not N2's). 'simd-form-named' 9 is a floor: the extra armv8-a cell cannot red it.
- routing_shape.py (C11's routing leg): level helpers recognised as `fn__\w+` (:128, :134): stamp-agnostic, holds.
- Bare `-fmemfn-simd` sites other than C11 (run_wreply.sh FLAGSETS, run_cli_tests.sh :2590, d27.py :711/:735,
  reach_equal.py DEFAULT_ARMS): their witnesses reach no V site (no class repetition >= 16), and reach_equal is an
  opt-in BASE-vs-HEAD tool; no change needed.
- emit_sweep arms (`-fmemfn-simd=x86-64`), g1_span_vector.py (x86-64-v3 LAYERS), span_pins.py (V3 literal):
  literal x86 targets, never reach the row.
- run_g2_pres.sh on today's Mac: x86-64-v3 SKIPPED (`host_has` reads /proc/cpuinfo), x86-64 `host_has` returns 0 so
  its pass would compile x86 text with an aarch64 gcc — the note's "`host_has` answers by family" covers it. gcc-16
  on the Mac accepts the recording flags (`-fsanitize=kernel-address --param asan-instrumentation-with-call-threshold=0`)
  and `-fsanitize=address,undefined` (probe, rc 0), so the armv8-a pass is buildable once ENUM-2's rule is fixed.
- C4 (arch_blind_check) on the row tree without new files: 31 + the prototype's 2 FAILs only; the row in levels.def
  is under memfn/ (exempt), as §8.3 assumes.
- Cross-lens note (NOT counted, the N0 lens owns the diff primitive): target_text.moved_out reads GNU diff's
  `--unchanged-line-format= %L` (it needs the UNCHANGED lines to rebuild `toff`), so "parsed to the same (-, +) lines"
  from `git diff -U0` is not enough for that caller as worded.
- Budget: pcrec compiles 6 (of 300); check-script runs 2 (C4 on `enum/tr`, C11 `--quick` on `enum/tb`, both < 2 min,
  no lock needed; the lock file write was refused by the harness, so no run over 2 min was attempted) + C18 functions
  imported on probe objects (2 compilers) + cell_checks on synthetic input. Minimum witness: C11 956 artifacts;
  C18 -O0 leg one V shape at armv8-a under gcc-16 and Apple clang; run_g2_pres one synthetic cells line.

## End

VERDICT §8.4: not ready — ENUM-3 (C18's -O0/C9 legs read GNU-on-ELF tools; on the Mac every arm64 V cell is red, leg (1)
fails open, the new arm64 control passes for the wrong reason: N2's "C18 green on the Mac" unreachable as written),
ENUM-2 (run_g2_pres's ruled stamp re-key still floors a level vrun never serves: the Mac's armv8-a pass reds by
construction), ENUM-1 (P1's only runtime witness sits in an x86_64-only branch); text fixes: ENUM-4 (N2's needs-`""`
row: C4 row + it is MISSED on the dev box until N3), ENUM-5 (C11 unlisted, host-keyed), ENUM-6 (dumps stream
declarations), ENUM-7.
ENUMERATING CHECKS: 28 found (E1-E25 + finder_check + the N2-7 tool group + emit_sweep's dumps stream), 12 in the note
with a working fix shape (E3, E5, E6, E7, E10, E12, E13, E14, E16, finder_check, the N2-7 tools, g2_vspan TARGET/N3),
5 listed with a wrong or incomplete fix shape (C18 E2/E20, run_g2_pres E4/E21, run_targets E19, C4+matrix for N2's row
E17/E22, check_targets E1 = N0 lens's, not judged here), 2 missing (C11 E18, emit_sweep dumps stream), the other 9 need
no change (E8, E9, E11, E15, E23, E24, E25, simd_bounds pin, routing_shape).
CRITIC COMPLETE
