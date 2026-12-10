# CRITIC n0enum: r212 memfn-neonvd2

## Findings

### Step 1: the enumerating sites, re-derived by grep at fe541e182 (RD/tree-base), BEFORE reading §8.4/§2 closely

Greps (tree-base, excluding docs/, studies/, *.md, build/): `mf_levels(`, `MF_NLEVEL`, `levels\.def`,
`kit_target_levels`, `kit_level(`, `simd_levels`, `list-cpu-targets`, `targets\.def`, `MF_TGT_`, `test_march`,
`MF_INC_LEVEL`, `host_has`, `__builtin_cpu_supports`, then a stamp-literal census
(`__w(%|{|(|\d|[0-9]|')|'w' +|\bw(16|32)\b`, 41 files outside tests/mech/sabotages). Sites that ENUMERATE the
level or target table (a new row reaches them without an edit):

| # | site | enumerates | in the note? |
|---|---|---|---|
| E1 | memfn/tests/check_targets.sh (compiler control :244-268, features :270-314, admission :316-366, needs-suffice :368-459, host chain :217-242) | levels.def + targets.def rows via `gcc -E` | §8.4 / §11 N0 (partly: see N0E-1..N0E-5) |
| E2 | tests/memfn/simd_floor_check.py (C18/C9; :445 population, :452-454, :164-176, :272/:291/:295/:552 `__w%s` sites, :573, PLANTS :385-397, V_O0_CONTROL :411, V_CONTROL_TARGETS :415, NAMED :131-149) via run_simd_floor.sh | mf_levels() + targets via the dumper | §8.4 (partly: N0E-6, N0E-7) |
| E3 | tests/memfn/target_text.py `read_table`/`admitted`/`header_run`/`moved_out` (shared by E2, E8, E9, E10) | dumper rows | §2 (P1 half) |
| E4 | memfn/tests/run_g2_pres.sh (TARGETS :80, host_has :452, level_table :519, cell_checks :542-568, coverage :802-814, pass loop :815) | dumper levels x literal pass list | §8.4 coverage only (N0E-8) |
| E5 | tests/memfn/simd_guarded_check.py (`simd:` arm per `--list-cpu-targets` family target, rows `form-level` from FORMS) + simd_bounds.tsv | --list-cpu-targets | §2 (+1 bound row, NAMED) |
| E6 | tests/memfn/targets_check.c (admission literals :317-321, want_inc :274) | literal | §2 / §8.4 (holds under SKIP) |
| E7 | tests/memfn/simd_levels.c (the dumper itself) | mf_levels(), mf_targets() | generic, fine |
| E8 | tests/memfn/libc_census.py (C11, `--levels` -> targets) | dumper targets | not named (reads targets only; fine via E3) |
| E9 | scripts/emit_sweep.py `target_table` (:1983-1995) + target_aside/same_but_target | dumper targets, E3 | not named (P1 half via E3) |
| E10 | tests/memfn/d27_region/lib/d27.py (`read_listing` :166-205, canon/foreign :644-645, `forms-none-other-family` :418-420) | --list-cpu-targets | **MISSING** (N0E-9) |
| E11 | tests/cli/run_cli_tests.sh mf_rows (:2445) and xt_* (:2658-2690) | --list-cpu-targets, "the family with two targets" | not named; unaffected by a LEVEL row (targets unchanged) |
| E12 | tests/axes/run_axes.sh `memfn_top_target` (:1337) + tests/axes/memfn_arm.py | --list-cpu-targets, two-target family | §5/§8.4 (x86-64-v3 everywhere; holds) |
| E13 | memfn/src/gate.c :455-467 + fields.def :141-150 (NO_<level> classes, `_Static_assert`) | levels.def | §2 (fields.def row) |
| E14 | memfn/src/vany.c :208-242, vrun.c ops_of[MF_NLEVEL] :182 / mfind_simd :548, ofsskip.c rung[MF_NLEVEL] :583-589 | MF_NLEVEL | §2/§4.7 (vany); vrun/ofsskip by sparse init (N2 lens) |
| E15 | literal x86 target lists NOT reading the table: run_g2_simd.py TARGETS :190, run_g2_any.py :72, run_g2_mfind.py :76, g2_vspan.py TARGET :112, drivers' `__builtin_cpu_supports` | none (literal) | g2_vspan.py in §8.1/N3; others never reach the row (fine) |
| E16 | test-enumerating audits: Makefile TEST_SECTIONS :457, tests/ci/check_shards.sh + cloud_test_shards.tsv, tests/lib/test_trailer.sh | make sections | not named (N0E-11, N3's G2-N) |
| E17 | tests/memfn/arch_blind_check.py (C4) + c4_allowlist.tsv | vocabulary over tests/ outside tests/memfn | §8.3 N3 (C4 rows) |

`host_has`: only run_g2_pres.sh defines one. `__builtin_cpu_supports`: E15 sites + tests/memfn/run_targets.sh :121 and
d27_region/cases/consumer.c :178 (x86 consumer cells; not level-table readers).

### N0E-1: N0's gate "make test-memfn-targets green on the Mac" is UNREACHABLE at N0: two of today's three MISMATCH lines have no N0 rule that clears them
CONFIRMED. Severity: build (N0's gate cannot be met as written). Effort: small (two rules to state). Blast radius:
N0's gate, and through it N2's ("N2 waits for N0"). §11 N0 row; §13 item 6; §8.4 rows "admission", "vocabulary".
Repro (my lens dir, copies of RD/tree-base and RD/proto-row/tree): `TARGETS_GCC=gcc-16 bash t/memfn/tests/check_targets.sh`
-> both trees rc 1 with the same three lines (`ct_mac.txt`):
`MISMATCH the host family MF_FAM_AARCH64 compared no target against gcc-16 -march`,
`MISMATCH the features control compared no target`,
`MISMATCH level admission compared 0 admitted and 0 refused (both must be >= 1)`.
Reading which N0 item clears which line:
- (features) cleared by "the aarch64 vocabulary" (`neon -> __ARM_NEON`): armv8-a lists `neon`, gcc-16
  `-march=armv8-a` defines `__ARM_NEON` -> fcomp 1. Holds.
- (compiler control, :244-268) NOT cleared by any N0 item. The control compares only targets WITH needs
  (`[ -z "${tgt_attr[$t]}" ]` -> skipped, :250); armv8-a is `MF_NO_NEEDS` (targets.def:94), the aarch64
  family's ONLY target, so `ran` stays 0 on the Mac at N0 AND after N2, whatever floor/vocabulary N0 adds. The
  note names no rule for "a host family whose every target has no needs" (SKIPPED-and-counted, or a
  comparison of the no-needs target against a floor, e.g. `-march=armv8-a+nosimd` + the features'
  extensions vs `-march=armv8-a`). The header (:19-20) forbids the trivial "baseline against itself".
- (admission) NOT clearable at N0: the Mac's admission loop (:326-361) only compares levels OF THE HOST FAMILY
  (:343); at N0 no arm64 level exists, so admitted = refused = 0 and :364 stays red. §8.4's "synthetic refusing
  cell" is defined from "the level's test text" and the admitted side needs the level row: both arrive at N2.
  The note defines no N0 behaviour for "a host family with no level" (SKIPPED and counted would be the house
  shape the check already uses for targets).
So at N0 the Mac stays red on 2 of 3 lines; after N2 on 1 (compiler control). Fix shape: N0 states (i) the
compiler control's rule for a family with no needs-bearing target, (ii) admission + needs-suffice "host family
has no level: SKIPPED, counted, the run's ok line says so" (so N0 can be green and N2 is what makes the cells
run), or move the "green on the Mac" half of N0's gate to N2. r209: re-opens the "N0 = held" premise of §13
item 6 (r209 had it as pre-existing; the rev 2 gate now claims it is cleared at N0).

### N0E-2: the needs-suffice rule for a V-only level, as written, never reads the level's needs, so it cannot catch an under-declared need (the S726 class it exists for)
CONFIRMED (by the compiler). Severity: build (a check that cannot fail on its own defect class). Effort: small
(one sentence: floor = `-march=<test_march>+no<ext>` per family, then enable each need). Blast radius: every
future arm64 level's needs. §8.4 needs-suffice row: "**a V-only level's needs suffice** iff V's block text for
the level, rendered by G2-V's unit generator at the level's test_march, compiles with `-march=<test_march>` and
nothing else enabled".
The x86 rule compiles at the CHECK's floor (`-march=x86-64 -mno-sse`) PLUS `-m<each need>` (:446-449): the needs
column is in the command, so a level declaring `avx` for avx2 text fails (S726). The note's aarch64 rule compiles
at `-march=<test_march>` alone; armv8-a already enables NEON, so the needs column is not in the command line at
all. Probe (`$E/hoist_s.c`, the rev 2 NEON text, gcc-16 16.2): `-march=armv8-a` rc 0; `-march=armv8-a+nosimd`
rc 1 (always_inline target mismatch); `-march=armv8-a+nosimd+simd` rc 0; `-march=armv8-a+simd` rc 0. A plant
that empties the level's needs (`"neon"` -> `""`) or names a wrong one leaves the note's compile command
byte-identical: green. The rule as written tests "test_march suffices", which admission already holds. Fix:
the floor is the family's need-less spelling (`-march=armv8-a+nosimd`, the same text §8.4's refusing cell
uses), then "enable one need" (`+simd` for `neon`) per need; the plant above then fails. Plant to cite: needs
`""` on the arm64 row (and the mech row for it, N1 lens).

### N0E-3: "V-only level" has no defined selector at N0 (or N2): check_targets.sh cannot tell which generator renders a level without a name-keyed special case or the unbuilt §4.8 relation, and its extraction is x86-region-shaped
CONFIRMED (reading + run). Severity: design/build. Effort: medium. Blast radius: check_targets.sh's needs-suffice
leg on every host. §8.4 needs-suffice row; §4.8 ("named, filed with a trigger": not built); §11 N0 "the
needs-suffice rule for a V-only level".
(a) Selection: the cell today renders every level through `g2_simd_gen.c` (vrun/mfind) and a level with no
rendered helper is a MISMATCH by design (:441-444: "the kit refuses it at the widest level's target?"). The
note's rule switches the arm64 level to "G2-V's unit generator", but nothing in levels.def, mf_levels() or
any table says a level is V-only (§4.8's (form, level) relation is explicitly not built). The check would
key on the family or the stamp (a name-keyed filter, which check_targets.sh's own header :16-18 rules out),
or demote the no-helper MISMATCH to a fallback (weakening the catch it exists for).
(b) Generator: `g2_vspan_gen.c` takes `SPECFILE OUTDIR TARGET` where SPECFILE is written by the python runner
g2_vspan.py (its header :7-10); it writes `vsites.c` with no `G2V KIT TEXT BEGIN/END` markers (grep: only
g2_simd_gen.c :617/:619 writes them). The cell's extraction (:419 head cut at the first
`#if defined(__clang__)` = the x86 REGION's first line; :428-429 the markers) fits neither. Observed with the
row present and a simulated x86 host (`ct_x86sim.txt`): `head: illegal line count -- -1` (BSD head; GNU head
reads `-n -1` as "all but the last line", silently different), then a no-helper MISMATCH for every level.
Fix shape: N0 names the level -> generator rule as a FACT the check reads (or defers the V-only rule to N2 with
the relation), and an extraction keyed on the generator's own markers, not on a region's spelling.

### N0E-4: NEEDS_FLOOR = 2 and FLOOR_VOCAB = 20 are x86 literals; on the Mac after N2 needs-suffice compiles 1 level and is red, and the aarch64 vocabulary has no floor
CONFIRMED (reading). Severity: build. Effort: trivial. Blast radius: check_targets.sh on the Mac. §8.4 needs-suffice
row (not mentioned). :391 `NEEDS_FLOOR=2  # level cells compiled when the cell runs: w16 and w32`; :457
`[ "$needsok" -ge "$NEEDS_FLOOR" ] || mismatch`. With the per-host-family loop the note prescribes, the Mac
compiles exactly 1 level (q16) -> `the needs-suffice control compiled 1 levels (floor 2)`. :287-289 applies
FLOOR_VOCAB only to MF_FAM_X86_64; an aarch64 vocabulary of 1 token has no K35 floor. Fix: both floors per
host family (literals, K35).

### N0E-5: needs-suffice on a host family with no floor is skipped SILENTLY, not "SKIPPED, counted" as the header and the note's general fix claim
CONFIRMED (run). Severity: maintenance (a population nobody counts, K35). Effort: trivial. Pre-existing; N0's.
check_targets.sh :380-382 "a missing library or a host family without a floor SKIPS the cell, counted"; the
code (:405 `if [ -n "${floor[$host]+x}" ]`) has no else branch: on the Mac `needsskip` stays 0 and no line is
printed (both runs in `ct_mac.txt` print nothing about needs-suffice). The ok line would read "needs suffice at 0
levels (0 skipped)". §8.4's general fix ("count the other family's cells SKIPPED ... the shape check_targets.sh
already uses for targets") is not true of this leg today; N0 should make it so.

### N0E-6: C18 (simd_floor_check.py) and target_text.moved_out need GNU diff; the Mac's /usr/bin/diff refuses the options and both read an EMPTY diff: every C18 diff leg passes vacuously on the Mac and an "armv8-a FLOORS row measured at N2" there would pin 0
CONFIRMED. Severity: build (gate unreachable) + a fail-open check. Effort: small (resolve a GNU diff or diff in
python, difflib). Blast radius: C18/C9 on the Mac (G-5 "green on the Mac AND on the dev box"), target_text
readers (libc_census, emit_sweep, run_g2_pres's level_table does not diff). §0 G-5; §8.4 C18 row ("an armv8-a
FLOORS row measured at N2"); §11 N2 gate "C18 green on the Mac AND the dev box".
Repro: `/usr/bin/diff --unchanged-line-format= --old-line-format=-%L --new-line-format=+%L x1 x2` -> `diff:
unrecognized option`, rc 2 (Apple diff, FreeBSD-based; no gdiff on PATH). `simd_floor_check.diff_lines` (:218-229)
and `target_text.moved_out` (:112-126) ignore the return code. Running C18's own `text_legs` + PLANTS
(`bin/c18_probe.py`, my lens dir) on the base tree at x86-64-v3, `(?i)cat` (a real mover: its selector calls
`rx_mf1_ofsskip__w32`): `mover False`, `(c) inserted 0 bytes, SIMD_GUARDED_BYTES 0x...0e9a`, the "stray
#pragma" plant NOT rejected; `moved_out(OFF)` returns a 0-byte string (OFF was 12,843 bytes). Every ON cell on
the Mac reads as "not a mover", so movers/SIMD FUNCs per target are 0, C9 and (b) never run. The armv8-a cells
run ONLY on the Mac (the dev box's gcc meets the `#if !(defined(__aarch64__))` guard), so the note's "armv8-a
FLOORS row measured at N2" is measured where the mover count is structurally 0. Fix shape: one diff primitive
that works on both boxes (difflib, or a resolved GNU diff like tests/lib/timeout_bin.sh resolves timeout) and a
non-zero rc is a FAIL, landed before the FLOORS row is measured (N0 or N2's first commit).

### N0E-7: C18's PLACEMENT leg and its PLANTS assume a region; at armv8-a (empty open/close) every cell gets two placement issues and 3 of 5 planted controls do not apply or are not rejected; §8.4 fixes only the :452-454 `bad()`
CONFIRMED. Severity: build (C18 red at armv8-a on every cell; controls without reach). Effort: small. Blast
radius: C18 at armv8-a. §8.4 C18 row ("empty-region rule by needs (P1)"); §2 P1 row (simd_floor_check.py
:452-454). This is the C18 ENUMERATION's issue (armv8-a auto-enrols, :445), not P1's header path.
Repro: `python3 -I bin/c18_probe.py <tree> <dumper> <tree>/build/pcrec armv8-a '[0-9a-f]{17}'`, both trees (the
row tree admits q16 at armv8-a, so :445 enrols it): `placement: the open text occurs 18019 times, expected
once` and the same for close (`ton.count('')`, :241-251); PLANTS: "a stray #pragma outside the region" NOT
rejected, "the region close dropped" did not apply, "a stray #if around a level include" NOT rejected (the
other two reject or do not apply for other reasons). The leg's other region readers: BODY_OPEN "every function
body lies between open and close" (:255-261), the PLANTS that edit `t['open']`/`t['close']` (:385-397). Fix
shape: placement keyed on "the target declares a region" (and its plants marked N/A-and-counted at an empty
region), the guard-before-include and guard-once legs kept. Also not in §8.4: V_O0_CONTROL's plant is the x86
intrinsic swap `_mm_shuffle_epi8( -> _mm_packus_epi16(` (:411-412) and V_CONTROL_TARGETS = ('x86-64-v3',) (:415):
§8.4's "-O0 rule's level instruction per family (`tbl`)" needs its own per-family control plant (a `vqtbl` swap
that removes `tbl`), else the arm64 -O0 rule ships with no control (CHECKS-1's class).

### N0E-8: run_g2_pres.sh's per-level cells are keyed by WIDTH; the arm64 level (vw 16) reads the w16 arm's counts and every x86 pass goes red on the DEV BOX after N2 — §8.4 lists only the coverage loop
CONFIRMED (the script's own function executed). Severity: build (dev-box `make test` red at N2). Effort: small.
Blast radius: test-memfn-g2 pres on the dev box, both lever states, x86-64 and x86-64-v3 passes. §8.4
`run_g2_pres.sh` row (":80, :802-814", coverage only); §2 same.
`cell_checks` (:542-568) loops over `level STAMP VW` and reads the driver's ` vw$vw=U,L,A` (:548); g2_pres_run.c
:992 prints `G2P cells vw16=... vw32=...` (width-keyed). A level the pass target does not admit must read 0
(:562-564). Repro (`cellsim/`): the function extracted verbatim from run_g2_pres.sh, levels.txt built by
level_table's own python over each tree's dumper, a cells line with the 2026-11-11 counts: base tree all
CELLOK; row tree adds `CELLFAIL: x86-64-v3.0: q16 U: 181 arm entries where the target admits none` (U, L, A) at
x86-64-v3 and at x86-64 (6 CELLFAIL lines per lever state). Fix shape: the cells keyed by stamp (driver prints
per stamp) or the loop restricted to the pass target's family's levels, plus CELL_FLOORS (:161, literal
`w16:..` `w32:..`) per host family. This is the PREM-9 class (a width standing for a level), in a site the
note's stamp-reader list does not name.

### N0E-9: d27_region (a D27 blinded test) asserts "no level is admitted outside amd64" at every non-amd64 target: a contract assertion N2 falsifies, which today passes without reaching a V site; not in §2/§8.4
CONFIRMED (reading). Severity: build/doc (a stale contract check that cannot see the change). Effort: small, but a
D27 test's re-aim is the blinded author's (D27 ruling: the author re-derives it from the amended spec).
Blast radius: test-memfn-d27region on the Mac and the dev box. Missing from §2, §8.4, §11.
tests/memfn/d27_region/lib/d27.py :418-420: `if t.family != 'amd64': check(forms == 'none',
c + '/forms-none-other-family', 'tuning.md §2.43¶3a', 'no level is admitted outside amd64 (16-byte: x86-64,
32-byte: x86-64-v3)', forms)`, run for every `--list-cpu-targets` target (canon + foreign, :644-645, the loops at :691/:712/:767).
§7 changes tuning.md §2.43¶3a ("what On renders at arm64"), so after N2 this assertion contradicts its own
cited paragraph. Its population (cases/patterns.tsv: 14 patterns, the longest class repetition `[0-9]{3}`) has no
V site (K >= 16), so it stays GREEN after N2: "passes without reaching it". Also :410-413 bounds
SIMD_GUARDED_BYTES by "700 + 5,200 per FORMS token" (vrun's two rows' limits.md bounds), which a
`span-vector@q16` token would be held to by accident. Fix shape: N2 lists d27.py with the spec hunk, and the
re-aim goes to a D27 author (or is filed as owed), never silently edited by the build lane.

### N0E-10: Q-2's "the table check asserts stamp uniqueness" is in no unit and no check does it today
CONFIRMED (reading). Severity: build (small). Effort: trivial. §12 Q-2 ("the table check asserts stamp
uniqueness"); not in §11 N0, §8.4, §2. check_targets.sh reads `lvl_stamp` only in the needs-suffice leg
(:423/:436/:443/:452); no uniqueness or token-shape test on stamps (it does assert one include bit per level,
:340-342, the same shape). With §8.4 making every checker read stamps from the table, a duplicate stamp (e.g. a
second `w16`) would be read as the SAME level everywhere. Fix: N0 adds "every level's stamp distinct (and a
token)" beside the include-bit rule.

### N0E-11: test-enumerating audits are not named for the units that add suites (N3's G2-N)
SUSPECTED (would confirm when N3 lands). Severity: maintenance. Effort: trivial. §8.2/§11 N3 ("G2-N ... lands at
N3"). A new make section must join Makefile TEST_SECTIONS (:457), tests/ci/cloud_test_shards.tsv (held exactly
by tests/ci/check_shards.sh: "every TEST_SECTIONS member has EXACTLY ONE row") and the trailer
(tests/lib/test_trailer.sh). The note names none; if G2-N is folded into an existing section instead, say which.
Not an N0 item.

### N0E-12: §8.4's simd_floor_check.py line list omits the `__w%s` FORMAT-string sites; "stamp regexes BUILT from the admitted stamps" leaves three width-synthesised names
CONFIRMED (reading). Severity: doc (fix-shape completeness). Effort: trivial. §8.4 C18 row; §2 (:164-176, :573).
Beyond the regexes (:164 SELECTOR `__w(?P<vw>\d+)`, :165 HELPER, :176 LEVEL_CALL) the check SYNTHESISES helper
names from a width: :272 and :291 `vw not in vws` (HELPER's / SELECTOR's width group), :295
`'    return %s__w%s(%s);' % (fn, vw, ...)` ((c)'s forwarding check), :552 `'%s__w%s' % (fn, vw)` (C9's nm
lookup), and NAMED's span witnesses' target tuple `('x86-64-v3',)` (:146-148) and SPAN_NAMED_FLOOR's x86-64-v3
loop (:677). With stamp `q16` (vw 16, same as w16)
a width->name rule renders `__w16` for an arm64 helper. The fix's principle ("the stamp is read, not mapped
from a width") covers them; the site list should, so the build lane's grep is complete.

## PROBED-AND-HELD

- §13 item 6 reproduced in my copies: check_targets.sh, gcc-16, base and row trees, the same three MISMATCH lines,
  rc 1 (2 host cells SKIPPED: -m32, -mx32). The row changes nothing on the Mac (no aarch64 floor, so
  admission and needs-suffice never reach it): "passes without reaching it" today, as the note says.
- §8.4's needs-suffice "red how" holds: simulated x86 host (`bin/x86cc`: clang --target=x86_64-linux-gnu, the
  generator built natively), row tree: `top` = armv8-a and the kit renders no w16/w32/q16 helper there (3
  no-helper MISMATCH lines); base tree has no such lines (its other reds are the simulation's clang noise:
  `__k8` macros, `-fkeep-static-functions`, stated, not findings).
- Admission on the x86 host with the row: the arm64 level is skipped by :343 (not the host family): no new
  red there; the note's "N2 (cell)" split is consistent with that.
- The N0 vocabulary rule can fail: a plant dropping `neon` from armv8-a's features is caught by the features
  completeness leg (`__ARM_NEON` defined at `-march=armv8-a`, gcc-16) once the vocabulary row exists. The
  "enable one need" spelling holds: gcc-16 refuses `-mneon` ("unrecognized command-line option"); `+simd` is
  the extension; `-march=armv8-a+nosimd` drops `__ARM_NEON` (one ARM_NEON* macro remains,
  `__ARM_NEON_SVE_BRIDGE`, so the vocabulary must key on `__ARM_NEON` exactly, which the note does).
- The synthetic refusing cell can fail: §13 item 8's text refuses under `+nosimd` (reproduced with
  `$E/hoist_s.c`, rc 1); a plant replacing the level text by scalar text would compile there and turn the
  cell red. (It needs the level's text, hence N0E-1/N0E-3.)
- Dumper (tests/memfn/simd_levels.c) built against each tree: base 2 levels, row 3 (`LV_A64_Q16 arm64 neon
  arm_neon.h 16 armv8-a q16`); `--list-cpu-targets` byte-identical between W-base and proto-row binaries, so
  every `--list-cpu-targets` reader (E5, E10, E11, E12) sees no target change from a level row.
- run_cli_tests.sh's mf_rows / xt_* (E11) and run_axes.sh's memfn_top_target (E12) pick "the family with two
  targets" = amd64 on every host: unaffected by the row (as §5 says for the axes).
- targets_check.c admission("armv8-a", 0, 0, "body") (:320) and its want_inc (:274, w16/w32 bits only): hold
  under the SKIP mask (N2 lens owns the run).
- 5 armv8-a spot artifacts (`(?i)cat`, `[0-9a-f]{32}`, `a[bc]+d`, `(?i)union.*?select.*?from`, `\d{32}`,
  `--features all`) byte-identical W-base vs proto-row (vrun/mfind/ofsskip render nothing for the row).
- Cites that hold: simd_floor_check.py :116, :164-176, :173, :177, :445, :452-454, :573, :657;
  run_g2_pres.sh :80 and :802-814; check_targets.sh :362-366; memfn.h :2049 "(ascending width)" (the note says
  :2050: one line off). The note's needs-suffice cite ":404-444" is the leg's middle (it runs :368-459, `top`
  at :412).
- Population/budget: pcrec compiles used 16 (of 300); check-script runs 4 (check_targets.sh x 2 hosts x 2
  trees) + C18 text legs via its own functions on 3 cells + run_g2_pres's cell_checks executed on synthetic
  input (no G2 run: the driver is x86-only and run_simd_floor.sh calls `make`, which this lens may not run).
  Minimum witness: C18 legs at one armv8-a cell (`[0-9a-f]{17}`, the note's own NAMED witness) and one
  x86-64-v3 mover; no claim here rests on a population count.

## End

VERDICT N0: not ready — N0E-1 (gate "green on the Mac" unreachable at N0: compiler control and admission have
no N0 rule), N0E-2 (the V-only needs-suffice rule never reads the needs), N0E-3 (no defined level -> generator
selector, extraction x86-region-shaped); text fixes also owed: N0E-4, N0E-5, N0E-10.
VERDICT §8.4 (N2's enumerating-check amendments): not ready — N0E-6 (C18 needs GNU diff, fail-open on the Mac,
FLOORS would pin 0), N0E-7 (placement leg/PLANTS at an empty region; no arm64 -O0 control), N0E-8 (run_g2_pres
width-keyed cells red on the dev box), N0E-9 (d27_region's stale "no level outside amd64"); text fixes: N0E-11,
N0E-12.
ENUMERATING CHECKS: 17 found, 7 in the note with a working fix shape (E3, E5, E6, E12, E13, E14, E17), 3 listed
with a wrong or incomplete fix shape (E1, E2, E4), 2 missing that need a change (E10, E16); the other 5 need no
change (E7, E8, E9, E11, E15).
CRITIC COMPLETE
