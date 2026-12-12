# CRITIC MEASURE: r224 memfn-neonn2

## Findings

### MEASURE-1 (SUSPECTED, design/measurement, effort S text, blast: C6-N's only quiet control) LOADAVG_MAX is a control that cannot fail
c6n_rule.md:86 (QUIET SAMPLE). The rule says a loadavg above LOADAVG_MAX 2.0 "opens QUIET SAMPLE BUSY in the record and the
cell's launches proceed with the busy flag set". No later clause (READABLE, VERDICT, REFUSED, ACCEPTANCE) reads the flag, so a
run on a loaded box reads exactly as a quiet one; 710's analogue (rule_710.md:58-63) at least caps/voids more repeats. Design
§6.5 says only "the quiet sample is `sysctl -n vm.loadavg` plus a per-launch involuntary-switch count, thresholds CHOSEN and
labelled", so the rule filled a gap with a no-op, written "before data" where N4 then "measures" the threshold. Also
NIVCSW_MAX is a fixed 20 per launch where the clause is headed "the DARWIN form of 710's" and 710's is a calibrated
`max(2, 2 x sample max) x max(1, T/T_CAL)`. To confirm: grep the block for any consumer of "busy"/"BUSY" (only the sentence
that sets it). Fix shape: name the consequence now (e.g. a busy sample VOIDs the cell's launches like ru_nivcsw does, or the
flag prefixes the verdict "BUSY: "), or drop LOADAVG_MAX and say the control is ru_nivcsw + spin rate. It must be fixed before
N4's commit (the sha moves anyway); after any timing it cannot be.

### MEASURE-2 (SUSPECTED, maintenance, effort S, blast: N4 and every later reading) c6n_rule.md has no mechanical tie to the design's constants or the drill
The rule was compared to neon_v.md §6.1/6.2/6.3/6.5/§9 by eye here (clause table in PROBED-AND-HELD: every clause present, same
numbers). Nothing keeps it so: cards.py's `rule_constants(c6n_rule.md)` returns only the four C6 constants
({FLOOR_MIN 0.15, SPREAD_MAX 0.3, AA_VOID_MAX 0.05, READABLE_MIN 0.5}; run here, `rule_sha` = a3ccef02afbdc546, the C6 sha
9a2875a6bf089837 prints as the design says); TRIGGER 1.05, SPIN_FLOOR 0.7, SPIN_VOID_MAX 0.05, LAUNCHES, WARMUP_MS are in the
block only as prose, and docs/design/memfn/neon_v/c6n_drill.py hard-codes `TRIGGER = 1.05`, `SPIN_FLOOR = 0.7`,
`SPIN_VOID_MAX = 0.05` (lines 44-46) and never reads the rule. A later edit of either side drifts silently until N4 wires cards.py;
no N2 check fails when the block's `TRIGGER 1.05` becomes 1.5. This is a "control sharing no source with what it controls"
in the wrong direction (two copies, no link). Fix shape (N2-sized, 15 lines): a selftest or `rows_check`-style row that parses
CONSTANTS of c6n_rule.md and compares TRIGGER/SPIN_*/LAUNCHES/WARMUP_MS to the drill's literals and to §9's table. Else file it
as an N4 row by name (N4 row names "c6selftest drills" but not "the rule's constants equal the drill's").

### MEASURE-3 (SUSPECTED, doc, effort XS) the REAL/SYNTHETIC sentence is garbled, and the class table is outside the sha
c6n_rule.md:34: "the 3 real sites at k 31 / the scan real site: REAL; every other cell: SYNTHETIC". The scan real site (`\d{32}`,
cards.py C6_SITE c6_dig32 = ("scan", 31)) IS one of the three; the slash reads as a second class. The class decides the
TRIGGER, READ, POPULATION and ACCEPTANCE (12 real-site cells in design drill B). The design never states the class table in the
block; the rule says it is "the population table's, fixed here", but the table is cards.py's C6_SITE/C6_REAL (not covered by the
rule sha, and C6-N has no entry yet), so "fixed here" is prose only. Fix: state the three patterns by text
(`[0-9a-f]{32}`, `\b[0-9a-f]{32}\b`, `\d{32}`: window, window, scan, all k 31) and say C6_REAL is parsed or compared at N4.

### MEASURE-4 (CONFIRMED by code + a 2-line repro, answer-masking, effort S, blast: two identity/floor gates) a killed or timed-out compile reads as "the compiler refused"
tests/memfn/span_vector_identity.py `one()` (called via scripts/emit_sweep.py:1106 `compile_stream_c`, `ok = rc == 0`; `run()`
returns (None, b"", b"TIMEOUT") on timeout) and tests/memfn/simd_floor_check.py:771 (`if off is None or on is None:` with both
None -> `continue`, no issue). Repro (no runner run): a stub compiler `#!/bin/sh; kill -9 $$` through
`emit_sweep.compile_stream_c(stub, "a{32}", 5)` returns `(False, None, '')`, the same shape as a real refusal
(`(False, None, 'pcrec: ... requires module X')`). Consequence in identity: if the reference AND both U2 arms die (an OOM kill of
the box's workers, a 60 s timeout under load) `one()` returns (rok False, same True) and the pattern is counted
`refused`, silently; only the per-cell mover FLOOR can notice and it reports "default movers N below the floor", naming no
pattern and not the cause. In simd_floor_check both-None skips the pattern with no issue and no count. A subject-only death is
caught (mover/deny differ). Fix shape: `compile_stream_c` (or a local wrapper) returns rc; "refused" is rc==1 with the known
diagnostic prefix, any rc None/<0/other is a FAIL naming the pattern and layer. Sibling sites: grep `ok = rc == 0` in
emit_sweep.py = 3 (lines 1106, 1117, 1245), so the class is shared by `compile_stream_ir` and the third; `emit()` in
simd_floor_check is the fourth copy. Class: "a population entry that cannot fail" (learnings §3).

### MEASURE-5 (SUSPECTED, speed, effort S, blast: the runners' wall time on a 10-16 thread box) worker pools are fixed constants, not nproc
span_vector_identity.py:439 `--jobs` default 8; simd_floor_check.py:642 `--jobs` default 4, wrapper
tests/memfn/run_simd_floor.sh:43 `--jobs ${SIMD_FLOOR_JOBS:-4}` under a 2400 s cap; g2_vspan.py:757 `G2V_JOBS` default 6. The
Mac here has 10 cores (`sysctl hw.ncpu`), the dev box 16 threads. Units are independent and CPU-bound subprocesses
(pcrec compiles ~6-8 ms; gcc -O2 ~0.25 s per 4095-wide artifact, measured here), so simd_floor_check's pool of 4 leaves
about 60 percent of a 10-core box idle: expected speed-up 2-2.5x at jobs=nproc on its gcc-dominated units (its unit is one
(pattern, engine) job that compiles every target's ON text and C9 cells serially inside the job). span_vector_identity's 8 vs 10
is within 25 percent (not worth a change by itself) but its cells run one after another with a barrier at each of 16+4 cells.
Fix shape: default `os.cpu_count()` (respecting the box lock's job budget) with the env/flag override kept.
N2 widens the work in both: +1 layer (a64: 12 -> 16 corpus cells, +33 percent) and +1 target (armv8-a) in every simd_floor_check job.
Parallel output equals serial by construction (futures/`ex.map` consumed in submission order, counters commutative), but no
runner carries a `--jobs 1` vs `--jobs N` control that proves it; see PROBED-AND-HELD for what I checked instead.

### MEASURE-6 (SUSPECTED, speed, effort M, blast: the manual all-plants form) run_g2_pres.sh is entirely serial over independent passes
memfn/tests/run_g2_pres.sh (header: "~1-2 min, one process at a time"). Units: one pass per (target, lever) plus
generic.oml0 and generic.deny, i.e. 6 on this Mac (armv8-a x2, generic x2, +2; the x86 arms SKIPPED other-family) and 8 on the
dev box; each pass is generator run + 3 gcc compiles (-Werror plain, -O2 recording + link, ASan) + 2 driver runs, all in
`$WORK/$tag.*` (per-tag files, no shared output except the tp/tf counters and `main.gen` copies). Expected speed-up on the
normal run about 4-6x of the pass part (floors/oracle stay serial). The larger cost is `--plants` (34 ids,
run_g2_pres.sh:420,766): each plant re-copies memfn/src, recompiles all 39 kit sources twice (`kit_objs`, a serial `for` at
:458; ~0.1-0.3 s each at -O1, measured 0.13 s for window_vform.c, so 4-10 s per call) plus builds two generators, then all
passes: about 34 x (1-2 min) = 35-70 minutes serial, and the plants share `$WORK/src`, `$WORK/c0`, `$tgt.$lev.*`, `fails.$id`
so they cannot simply be backgrounded. The mech matrix runs one `--plant ID` per row (its own mktemp WORK), so the matrix
parallelism is at the mech level and unaffected; the 34-plant form is manual. Fix shape: per-plant WORK subdirectory plus
`xargs -P` over ids, serial output merged by id order. Worker death in this runner is handled: a killed generator/driver
leaves no `g2_pres_gen failures:` / counts line and the run prints `FAIL: <tag>: the generator failed ?` / `the recording driver
printed no counts` naming the pass (read, not run).

### MEASURE-7 (SUSPECTED, design, effort XS) SIMD_LEVEL_CLASSES keys the official-CPU authorization by level, D147 add. 8.1 grants it per form
tests/memfn/rows_check.py:400 `SIMD_LEVEL_CLASSES = {"w16", "w32", "q16": ("m1max-p",)}`; check F then accepts a `q16`
line for ANY simd row with class m1max-p. D147 add. 8.1 (decisions.md at SUBJECT): "For the NEON V form's OWN cells ... It
admits no x86 form, no other aarch64 form ... Addendum 8 still governs every other aarch64 SIMD form". A future vrun/mfind/vany
row that lands at q16 would pass check F with the Mac P-core as its official class, i.e. the check would encode a ruling
broader than the ruling. Today only `span-vector-q16` has a q16 line, so nothing is wrong now. Fix shape: key by (row, level)
or add the row's name to the q16 entry; sibling sites: 1 table. Minor consistency in the same line: tests/memfn/simd_accept.tsv:44
writes tier `unofficial` and march `-` where the 14 CANDIDATE lines above carry tier `-` and their `-O2 -march=...` string (the
header allows `unofficial|bench`, so legal; the march column is empty though the card's build is `-march=armv8-a`).

### MEASURE-8 (SUSPECTED, measurement, effort XS note) form-hash dep covers the window shape only, the card also times a scan site
kit-grid.tsv (C6-N row) `deps kit:form.span-vector-q16` = formhash.c's one instance (MF_FH_WINDOW, set 0123456789abcdef, k 31,
armv8-a; hash ed99e6d2384c445a, verified by building tests/memfn/arm_fixtures.c against the SUBJECT libpcrec.a; the x86
`span-vector` hash e62da1e2d786d8c5 is identical in BASE, so x86 C6's key does not move: held). The card's population
includes the scan site (`\d{32}` k 31, scan k 24/64) and arm 1 (scan-role narrowing) is exactly a scan-role text change; a
change confined to the scan-role path of the q16 writer would not move this dep and would not stale the row. C6's x86 dep has the
same shape (window instances only), so this is parity with the design, not a defect of N2; flagged because the design's
sentence "an ARM text change stales only C6-N" is true only for window-shape text.

## PROBED-AND-HELD
Clause-by-clause, c6n_rule.md (SUBJECT 61e7aeafa) vs neon_v.md §6.1/6.2/6.3/6.5/§9: 31 clauses read, 0 missing, 0 weakened.
Held: CLAIM (V-N vs H64, both layers, Mac only, E-core refused per 8.1, clang/off axes reported not gated); ARMS (V-N, H64,
H64.b own pool, V-body = `--memfn=no-span-vector-q16` = the design's `<deny>`, V-off/H64-off identity, V-N-clang/H64-clang,
clang's reference H64-clang); POPULATION (3 real sites incl. `\b..\b` with --features all, k 16/31 w32, k 32/1000 w4095, scan 24
w32 / 64 w4095, k 17 w32, F2-N DIFFERS w4095; cuts k 15/1001/23/65 by C6's); CELL/UNIT/FLOOR/LAUNCHES 5; the constants (FLOOR_MIN
0.15, SPREAD_MAX 0.30, AA_VOID_MAX 0.05, READABLE_MIN 0.5 equal c6_rule.md's, parsed by cards.py `rule_constants`; TRIGGER 1.05
with "1.050 does not fire, 1.051 does" and strictly-above; SPIN_FLOOR 0.7, SPIN_VOID_MAX 0.05, WARMUP_MS 300); COMPARISONS
(V-N vs H64 verdict; V-N vs V-body and V-body vs H64 trigger/checked A/A only); RE-TIME extended to all four arms, fresh pool,
V-body in C6_DISJOINT; READ (V-body short = UNREAD); FIRES (re-time NOT-RUN/NOISE/V-body short fires); POPULATION re-read once,
single-pass WIN reads TIE, still unread = NOT ACCEPTED never BLOCK; NARROW-OR-BLOCK order k range before role, TRUNCATED prefix
dropped, one narrowing per run, synthetic-only LOSS never narrows a role away; ARM ADOPTION (scan-only fires, narrowed row serves a
real site, arm 2 a build lane never "measured"); ACCEPTANCE (untruncated NO LOSS, no UNREAD, no fire, at least one real-site
WIN, synthetic WINs never accept); DARWIN (no pin, spin >= 300 ms, median of 5, E-core handling, spin-void re-launch up to 2,
REFUSED ahead of VERDICT, QoS informational); RECORD (core class per launch, spin rate, ratios, failing-depth histogram as NEW
build = N4). Rule sha a3ccef02afbdc546 computes with cards.py's own `rule_sha`.
Added by the rule, not in the design (all fail-closed or label-only, see MEASURE-1/3 for the two that matter): REFUSED on an
UNFILLED P-core reference (sound: fills at N4 before data, the sha moves then); LOADAVG_MAX 2.0 and NIVCSW_MAX 20 (design says
"thresholds CHOSEN and labelled": labelled UNMEASURED DEFAULT); the `#c6n` header grammar (mirrors C6's `#c6`).

Axes per comparison (apples to apples), measured by emitting the four texts for `[0-9a-f]{32}` with the SUBJECT binary
(8 compiles):
- V-N vs H64 (both `-fmemfn-simd=armv8-a`, one binary): the arms differ in 37 changed lines: the V ALGORITHM (q16 block,
  vqtbl2q_u8 bitmap, hoisted tables), the CALL STRUCTURE (always_inline selector + `__body` + `__q16` + `__q16_b` vs the inline
  H64 walk), `#include <arm_neon.h>`, the scan loop line, and the data constants `RX_MEMFN_FORMS` / `RX_SIMD_GUARDED_BYTES`
  (0x...a5 vs 0x...4d5). It moves several axes at once by design (the claim is the form as a whole); a LOSS cannot be attributed
  between block algorithm and call structure from this pair alone, which is what V-body is for.
- V-N vs V-body (`--memfn=no-span-vector-q16`): 27 changed lines, exactly the q16 level (block + selector's call); one axis. Good.
- V-body vs H64 (checked A/A): differs by the wrapper + `__body` only (call structure); one axis; the design's claim holds.
- H64.b vs H64: same text, own salted pool; one axis (layout draw).
- V-off vs V-body and H64-off vs H64 (identity checks): the files differ ONLY in `RX_TARGETS` ("none:generic" vs
  "arm64:armv8-a"), the `#error` family guard and `RX_SIMD_GUARDED_BYTES` (0 vs 0xa5): the code is byte-identical, the headers
  are not, so "time the same two texts" is true of the code and false of the file bytes (harmless to timing; the card's text hash
  of the .c differs).
- clang arms: compiler axis only (and the intrinsics' lowering), reported not gated.

kit-grid.tsv C6-N row: 13 tab-separated fields like all 10+ other rows (awk NF check, 1 row of 13); ver 9 follows ver 8; append-only
(the diff adds the comment block and one row, no committed row touched); columns vs x86 C6: dims, unit, lengths `-`, launches 5,
rounds 1, aa_rule `aa-cell`, gate_e6 `-`, env `-` identical; deps `kit:form.span-vector-q16` vs formhash.c's entry (id
"span-vector-q16", class "-", MF_FH_WINDOW, "span-vector@q16", set 0123456789abcdef, target "armv8-a", k 31): equal. Built
arm_fixtures.c against SUBJECT and BASE libpcrec.a and ran `--hash`: SUBJECT prints FORM span-vector-q16 0 ed99e6d2384c445a
(+ its edit/foldedit rows, edit hash differs from rename hash: the dep is text-sensitive); `FORM span-vector 0 e62da1e2d786d8c5`
is equal in BASE and SUBJECT, so x86 C6's key did not move (this is a 2-compile check, not a suite).

cards.py changes (diff read in full, 81 lines): `v_level()` (lazy, lru_cached; compiles tests/memfn/simd_levels.c once against
BUILD's libpcrec.a), `v_block_b`, `v_lvl_re` replace the `w32` literal in `check_c6_texts`, `cmd_dry`'s message and
`cmd_c6selftest` plants; a new `m.group(1) != m.group(3)` (loop step equals block width) strengthens the loop check. None of it is
on a timing, launch, pool, or rule-hash path (`rule_sha`, `C6_RULE_SHA`, `c6_header`, `c6_form_hash`, the arm/launch code are
untouched); the only new side effect is one gcc compile in `dry`/`c6selftest`, with `sys.exit` on a build failure (a hard exit
inside a selftest; acceptable, these are hand-run). At x86-64-v3 the dumper's widest level is w32, so `__w32` and the loop
`i + 16 < 31; i += 16` (emitted text read here at x86-64-v3 and armv8-a for `[0-9a-f]{32}`) still satisfy the new check
(B 16 at k 31, step 16). Not run (dry/selftest are not allowed here): that claim is by reading and by the two emitted texts.

cf212cb8f: rows_check.py check F now reads SIMD_LEVEL_CLASSES; a level absent from it FAILs (a declared, never assumed class);
w16/w32 keep {zen1, zen4} so x86 rows behave as before; q16 needs exactly m1max-p and rejects zen lines; simd_accept.tsv's one new
line has 18 fields like its neighbours; integration.md's table line states "Mac P-core (m1max-p; E-core runs refused)" and
cites D147 add. 8.1, matching the ruling (verdict-grade for NEON V's own cells, E-core refused). Held except MEASURE-7.

Parallelism, what held: (1) g2_vspan.py's whole() pcrec calls (3 per pattern x width, ~504) are serial but cost ~8 ms each
(measured), about 4 s total; its gcc pool is 6 wide over ~336 artifacts at ~0.25 s each (about 14 s), saving at most ~5 s at 10 jobs:
not a finding. Its unit() and the driver runs are single processes. (2) Output identity: all three Python pools consume futures in
submission order and merge commutative counters, so parallel output equals serial output by construction; the only shared
mutable thing is `target_text.COMPARE['calls'] += 1` (a one-off, PCREC_DIFF_BRANCH=compare mode, a racy counter, not a gate).
(3) Worker death: a Python worker exception propagates out of `f.result()` / `ex.map` (traceback, nonzero exit, no hang;
`with ThreadPoolExecutor` still runs the queued tail before the exception surfaces: slower failure, not a hang); a killed gcc is
`returncode != 0` and names the cell/artifact in simd_floor_check (`C9 <cc> <march>: does not compile`), g2_vspan (`artifact
%s does not compile`), and a DiffError names the pattern; the exception is MEASURE-4 (pcrec compiles).
(4) span_vector_identity per-unit Python cost: `masked()` 0.39 ms per 21 KB text (measured by importing the module, 100 reps) vs a
~6 ms compile subprocess: the GIL-held share is ~20 percent, so threads scale well to ~5; no ProcessPool needed.
Compile budget used: 8 pcrec emits + 2 fixture builds + 4 gcc timings = about 14 of 30.
Pool witness sizes: not applicable to this lens (no generated-witness pool); smallest unit timed 1 pattern, largest 1.

CRITIC COMPLETE
