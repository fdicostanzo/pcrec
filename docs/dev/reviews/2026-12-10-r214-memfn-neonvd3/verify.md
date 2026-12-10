# VERIFY r214 memfn-neonvd3

## Verdicts

### V1 HOLDS
Own probe (verify/p1.c, from §3.3's text: always_inline `f_b` using vqtbl2q/vqtbl1q/vtstq/vminvq_u8 + always_inline `f`), gcc-16 `-O2 -fkeep-inline-functions -fkeep-static-functions -Wno-unused-function -march=armv8-a+nosimd -c`:
- unused always_inline chain: `unused always_inline rc=0`
- same chain + extern `int caller(...){return f(s,c);}` (-DCALLER): `error: inlining failed in call to 'always_inline' 'vminvq_u8': target specific option mismatch`, rc=1
- plain `static inline` (no always_inline), unused: rc=1 (RED); with caller rc=1.
check_targets.sh (W/memfn/tests/check_targets.sh, the awk at ~:429-440; line numbers are ~10 off the brief's :420-440): `{ if (!d) { if ($0 !~ /^static/) next; ...` keeps only `^static` blocks; nothing appends a caller to lv_$l.c (head.c + kept blocks, then the compile at :448). So the needs-"" plant on always_inline helpers passes by silence.

### V2 HOLDS (both parts)
Built W's g2_vspan_gen (`gcc-16 -O0 -I W/memfn/include -I W/memfn/tests/g2 ... W/build/libpcrec.a`), spec `1 31 none 000000000000ff037e0000007e00000000000000000000000000000000000000` (the n0 spec; my first spec of a single byte rendered no span-vector, form window-search), `gen spec o x86-64-v3` -> vsites.c lines 14/19/30/38 are the four `^static` lines. The script's own expression (`match($0, /[A-Za-z0-9_]+\(/)`, nm=substr(...RLENGTH-1)) applied to each:
`captured: __attribute__` (x4: __body, __w32_b, __w32 and the selector).
(a) so no V helper name ever ends `__[a-z0-9]+$` stamp-wise: all fall to keep=1 and own_n never counts them.
(b) selector line (vsites.c:38): `static inline __attribute__((always_inline)) int g2vu1_mf1_vs0(const unsigned char *g2vu1_mf1_s, size_t g2vu1_mf1_c)` -> body `return g2vu1_mf1_vs0__w32(...)`; its name carries no `__<stamp>` and is not `g2v_[fc]N`, so even with the capture fixed it is kept in a lesser-width cell while its callee is dropped.

### V3 HOLDS (N0-3 + ENUM-3, one class: the Mac gate's tool resolution is bare `gcc`/`nm`/`objdump`)
- Makefile:1540-1542: `test-memfn-targets: all` ... `CC="$(CC)" bash tests/memfn/run_targets.sh`; Makefile:163 and :2026 call `bash memfn/tests/check_targets.sh` bare. run_targets.sh:88: `if out="$(bash "$ROOT_DIR/memfn/tests/check_targets.sh")"; then ok "$out"`; grep of `TARGETS_GCC` in run_targets.sh and Makefile: no hit. check_targets.sh:71: `GCC="${TARGETS_GCC:-gcc}"`.
- `gcc --version | head -1`: `Apple clang version 21.0.0 (clang-2100.1.1.101)`.
- `gcc -fkeep-static-functions -c -o /dev/null e.c`: `clang: error: unknown argument: '-fkeep-static-functions'`, rc=1 (check_targets.sh:448 passes it).
- simd_floor_check.py (W/tests/memfn/): :343 `subprocess.run(['nm', obj]...)`, :353 `['objdump', '-d', '--no-show-raw-insn', '--disassemble=' + c, obj]`, :475/:536/:542/:657 bare `gcc`.
- `objdump -d --no-show-raw-insn --disassemble=foo o.o` (/usr/bin/objdump, LLVM): `error: unknown argument '--disassemble=foo'`.
- `nm o.o` on a Mach-O object (gcc-16): `0000000000000000 T _foo` (underscore-prefixed).

### V4 HOLDS
Read: in the N0 critic's prototype (RD/n0/proto/ct_new.sh) one variable `hostlv` (:391, count of host-family levels) gates BOTH `level admission SKIPPED: ... has no level` (:396) and `needs suffice SKIPPED: ... has no level` (:440); the floors ("both >= 1", NEEDS_FLOOR) sit in the else-branches of those same tests, so they share the predicate.
Ran: copy of RD/proto-row/tree (verify/tr, LV_A64_Q16 row present), ct_new.sh installed as memfn/tests/check_targets.sh, line 391 replaced by `hostlv=0`, `TMPDIR=verify/tmp TARGETS_GCC=gcc-16 bash memfn/tests/check_targets.sh`:
`targets-check: level admission SKIPPED: host family MF_FAM_AARCH64 has no level` / `needs suffice SKIPPED: host family MF_FAM_AARCH64 has no level`; last line `targets-check: ok: 2 families, 4 targets, 1 compared against gcc-16 -march, ... level admission 1 admitted + 1 refused against gcc-16 (1 skipped) ... needs suffice at 0 levels (1 skipped)`; `plant rc=0` (expected RED: the table has LV_A64_Q16). Note the same prototype UNPLANTED on proto-row reads MISMATCH (`kit rendered no helper of stamp q16`, `compiled 0 levels (floor 1)`) because proto-row renders `__body` only; the critic's control used a simulated q16 text, which I did not rebuild, so the plant's green is shown only against that proto-row state, but the shared-predicate mechanism is by reading.

### V5 HOLDS
- target_text.py:101-126 `moved_out` runs `diff --unchanged-line-format=' %L' --old-line-format='-%L' --new-line-format=''` (:116-117) and rebuilds the OFF text from the records (`out.append(l[1:])`: every unchanged line is re-emitted, deleted ones skipped only when a header ahead of the region), i.e. it needs the unchanged lines in order.
- `git diff --no-index -U0 o1.txt o2.txt` (o1=a,b,c; o2=a,c,d) emits only `@@ -2 +1,0 @@` / `-b` / `@@ -3,0 +3 @@` / `+d`, rc=1: no unchanged lines. Apple diff (`diff --version`: "Apple diff (based on FreeBSD diff)") on the same GNU-format command: see its rc below.
- Callers by grep (`grep -rnE 'moved_out|diff_lines' tests/memfn/*.py scripts/emit_sweep.py`): moved_out: simd_floor_check.py:503, libc_census.py:317, emit_sweep.py:2006; diff_lines: simd_floor_check.py:264, :297, :528 (def :214; its format is `--unchanged-line-format= --old-line-format=-%L --new-line-format=+%L`, a (-,+) pair only). Same list as N0-5's (simd_floor_check.py :264,:297,:503,:528; libc_census.py:317; emit_sweep.py:2006). Matches.

### V6 HOLDS
`GIT_CONFIG_GLOBAL=verify/gc.cfg` (`[color] diff = always`), `git diff --no-index --minimal -U0 o1.txt o2.txt`: rc=1, output carries ANSI escapes (`^[[1mdiff --git ...^[[m`, `^[[36m@@ -2 +1,0 @@^[[m ^[[ma^[[m`, `^[[31m-b^[[m`, `^[[32m+^[[m^[[32md^[[m`; 8 lines contain ESC), so a parser keyed on a leading `-`/`+` finds none of the content lines (`-b` is wrapped, line starts with ESC).
(V5 addendum: Apple diff on the GNU-format command: `diff: unrecognized option `--unchanged-line-format= %L'`, rc=2, so on this box moved_out/diff_lines get empty stdout today.)

### V7 HOLDS
W/tests/memfn/run_targets.sh:97 `host="$(uname -m)"`; :212 `if [ "$host" = x86_64 ] && [ -x "$PCREC_BIN" ]; then` opens the artifact section (§4 pcrec artifact cells; §4b "consumer translation units (gcc)" echo at :300 is inside it); closing branches :359-362 `elif [ "$host" = x86_64 ]; then bad ... else skip "pcrec artifact cells: host is $host, not x86_64 (counted: $((ART_GCC_CELLS + CONSUMER_CELLS + 6)))"`. `uname -m` on this box: `arm64`. So on the Mac both sections SKIP (counted) and an armv8-a-level cell would need new Mac-side code.

### V8 HOLDS (by command + reading; the CELLFAIL itself not re-run, enum's extracted `cell_checks` repro in RD/enum/cell/ not repeated)
- `RD/proto-row/tree/build/pcrec -p rx -fmemfn-simd=armv8-a -o verify/v8/a --pattern '(?i)foobarbaz'` (header `Pattern: (?i)foobarbaz`): `a:361:#define RX_MEMFN_FORMS "none"`. So vrun's arm (g2_pres_run/gen's population) never reaches an arm64 level, N1-2 in force.
- run_g2_pres.sh:150-160 (header): "on a pass whose target admits the level, the least over those passes less ~10%, a cell at 0 a named failure"; :542-568 `cell_checks`: `case "$adm" in *" $stamp "*) ... if [ "$c" = 0 ]; then echo "CELLFAIL: $tag: $stamp $lay: 0 arm entries (a cell that measures 0)"`. :80 `TARGETS="x86-64-v3 x86-64 generic"`; the note's row (neon_v.md:1076) adds `armv8-a` to the Mac pass list and keys cells by stamp.
- target_text.py:51-53 `admitted(t, levels)`: `l['family'] == t['family'] and tokens(l['needs']) <= tokens(t['features'])`. proto-row: targets.def:94 `MF_TARGET(MF_TGT_ARMV8_A, "armv8-a", ..., MF_NO_NEEDS, "neon", ...)` (features "neon"), levels.def:58 `MF_LEVEL(LV_A64_Q16, "arm64", "neon", ...)` (needs "neon"): armv8-a ADMITS q16, so the rule floors it while vrun renders no arm64 arm (FORMS none): reads 0 -> CELLFAIL by construction.

### V9 HOLDS
Copy verify/tr (proto-row), added tests/mech/sabotages/S760_q16_needs_empty.sh with `SAB_FILE='memfn/src/levels.def'`, `SAB_BEFORE='"neon", MF_INC_LEVEL_Q16'`, `SAB_AFTER='"", /* SABOTAGE */ MF_INC_LEVEL_Q16'` (S726's shape; no allowlist row added), then `( cd verify/tr && bash tests/memfn/run_arch_blind.sh )`:
`FAIL: NEW architecture vocabulary: tests tests/mech/sabotages/S760_q16_needs_empty.sh class 1 (isa-name): 1 hit(s), 0 allowed; first new at line 10: 'SAB_BEFORE=\'"neon", MF_INC_LEVEL_Q16\''`, `checks passed: 31 / checks failed: 1`, rc=1 (the one failure is this row).
run_sabotage_matrix.sh (tests/mech/, :1415-1431) skip_arm classes documented: no-oracle, no-git-history, retired; `grep -oE 'skip_arm NAME CLASS'` over the file: no-git-history 3, no-oracle 7, retired 2 uses; no family / other-family class. (The "undetectable on an x86 host" half of ENUM-4 is by the critic's reading of rules 3/5; I did not run the matrix.)

### V10 HOLDS
`( cd verify/tb && CC=gcc-16 timeout 110 bash tests/memfn/run_libc_census.sh --quick )` (tb = copy of RD/tree-base; uptime load 4.60): 
`PASS: FORMS movers (SIMD-on): FORMS is not "none" exactly on the 0 movers of 956 pattern-stream artifacts`
`FAIL: FORMS movers: 0 SIMD-on movers < floor 1 (a population nobody counted, K35)`; `checks passed: 34 / checks failed: 1`; rc=1.
Code: libc_census.py:304 `for flag in ('-fno-memfn-simd', '-fmemfn-simd'):` (bare, host family default list); :127 `MOVERS_FLOOR = 1`; :422 `if movers < MOVERS_FLOOR:`.

### V11 HOLDS
- scripts/emit_sweep.py:1707 `# The FIFTH stream: the REGISTRY DUMPS ([REVW.4] wave 4).`; :1716-1718 `DUMP_SURFACES = ("--list-syntax", "--list-definitions", "--list-verbs", "--list-families", "--list-axes", "--list-limits", "--list-schema")`; :1866-1867 the stream loops them; comment :1711-1713: a change re-deriving what `--list-axes` prints "is invisible to all four and reads as a clean green" without it.
- W `build/pcrec --list-axes` line 233: `span-vector	deny	any	scalar	--memfn=no-span-vector	long window spans of one byte set are tested by a call of a function, at every setting: its one body is the inline test, or, where the SIMD layer admits a 32-byte level, a block test of 32 (under 32 positions, 16) bytes per step; ...` : the options.def doc string N2 makes level-neutral (neon_v.md:255), so the dump moves.
- The subject names `--list-axes` once (neon_v.md:687, about REACH/§4.8 listing), not in §8.4/§11's identity gate: the "undeclared" half holds.

### V12 HOLDS (directional; MEASURED, M1 Max, gcc-16 -O2 -march=armv8-a, FIND-ALL driver = n4/ws/drvall.c copied unchanged, median of 7 x >= 30 ms; subjects = n4/ws/c6_*.bin read-only)
Rebuilt in verify/ws: my own `W/build/pcrec -p rx -fmemfn-simd=armv8-a [--memfn=no-span-vector] [--features all] -o ... --pattern '[0-9a-f]{32}' | '\b[0-9a-f]{32}\b'` artifacts (headers `Pattern:` checked; RX_MEMFN_FORMS "none" in both V-body and H64 arms; text differs from the critic's only by the --emit-main stdio includes/main); NEON arm = n4/ws/splice_n4.py (LO 0, K 31, mask 6=255,7=3,12=126) over my V-body artifact. Spliced block text vs §3.3's fenced block (with `<s>`->q16, LO->0, K->31, bitmap): IDENTICAL (python compare printed `section 3.3 == spliced: True`); also identical to the critic's spliced text. Match counts agree across arms: hex32 32768 / 32768, hexb32 31775 / 31775 (misses 0).
uptime before/after: `load averages: 5.44 3.38 2.98` / `5.25 3.37 2.98` (higher than the critic's 2.4-3.0, one round, 8 timed runs):
| cell | H64 ns/B | NEON ns/B | V-N/H64 | critic's |
|---|---|---|---|---|
| hex32 hit-dense | 0.5118 | 0.1034 | 0.202 | 0.208 |
| hex32 near-miss-in | 4.7402 | 1.4835 | 0.313 | 0.313 |
| hexb32 hit-dense | 0.6228 | 0.2019 | 0.324 | 0.324 |
| hexb32 near-miss-in | 1.4796 | 1.2085 | 0.817 | 0.839 (r1 0.814) |
V-N/H64 < 0.8696 holds in all four, thinnest hexb32 near-miss-in (0.817, a margin of ~0.05; the same cell reads 0.81-0.84 across three rounds). I did not re-run the dig32 cells or miss-heavy/random (the "fires at dig32 random/miss-heavy" half of N4-1's drill output is NOT re-measured here).

### V13 HOLDS (N4-3 and N4-4)
adv.py (copied to verify/adv.py unchanged) loads the drill by `importlib.util.spec_from_file_location("d", E + "/c6n_drill.py")` and uses `d.build`, `d.outcome`, `d.accept`, `d.fires`, `d.arms`, `d.L`, `d.REAL`, `d.SITE`: the drill's own functions, unmodified (only the cases are the critic's). `timeout 100 python3 -I -B verify/adv.py RD/R/subject/neon_v W`:
- `(a) dig32 V-N 1.10 x H64, V-body arm 4 launches (unread)   ACCEPTED (8 real-site WIN)`
- `(a0) control: same with V-body read   NOT ACCEPTED: trigger FIRES at 4 real-site cell(s)`  -> same V-N, only the V-body arm's readability differs: N4-4 reproduces.
- `(b) LOSS only at synthetic k1000 random, window real WIN   NARROW (role window; re-measure owed)`; `(b') ... re-measured after the drill's narrowing (window role)   NARROWED -> NOT ACCEPTED: no real-site WIN`; `(b'') a k-1000 narrowing instead (not offered by the rule)   ACCEPTED (8 real-site WIN)`
- `(c) LOSS at synthetic k32 and k1000, window real WIN   NARROW (role window; re-measure owed)`.
Text (neon_v.md §6.3, NARROW-OR-BLOCK): "(1) every standing LOSS in one ROLE (scan or window), or at one k, AND the row narrowed there still serves at least one real site -> NARROW ... (2) any other standing LOSS -> BLOCK". A LOSS at k32 AND k1000 is not "at one k", so by the text's own "or" only the ROLE branch can match, and it does (both are window role): the window role is narrowed, which removes the window real sites and their WINs; the text offers no "narrow the k range to k <= 31 only" (the §4.4 k-range column the drill never reaches). So "at one k" cannot apply to a LOSS at two k's; the role branch fires first, as the drill shows.
Unread V-body arm: §6.2's V-body row (neon_v.md table, "a CHECKED A/A of H64 (...a non-TIE V-body vs H64 is reported and re-timed)") and §6.3's POPULATION clause speak only of a real-site CELL reading NOISE/HARNESS; grep for V-body with unread/launch/short/NOT-RUN/missing finds nothing. The text does not say what an unread/short V-body arm does; the drill's behaviour is to drop the V-body half of the trigger max silently (case (a)).

### V14 HOLDS
Copies of RD/n4/mut/m1_retimeNOISE.py and m3_trig105.py in verify/mut/; `diff` against RD/R/subject/neon_v/c6n_drill.py shows each is exactly one line: m1 `if rt is None or cards.c6_pass(rt)[0] == "NOISE":` -> `if rt is None:` (:106); m3 `TRIGGER = 1.05` -> `TRIGGER = 1.059` (:29). `python3 -I -B <mutant> W`, last line of each:
`c6n_drill: 19 drills, 0 failed; drill B after the arms: NOT ACCEPTED: trigger FIRES at 8 real-site cell(s); no real-site WIN (4 WIN(s), all synthetic); drill G: NARROWED -> ACCEPTED (8 real-site WIN)` -- byte-identical to the unmutated drill's last line (same command, same output). So both mutants survive: no row moves on re-time-NOISE firing or the 1.05 boundary.

## End
VERIFY COMPLETE
