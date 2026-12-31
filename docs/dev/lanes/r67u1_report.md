# r67u1 — R-67 unit U1 built (the window search's loop as one loop under gcc, by `#if` in the text)

Lane r67u1 (opus), 2026-12-30, branch lane/memfn-r67, worktree worktrees/r67design, off main a8c7020f0 (the design tip
47fad13cc, rev 2; rev 2.1 here). Mac (gcc-16 16.2 arm64, Apple clang 21). Rulings read: r67design_rulings.md R-1 to R-11,
R-D252, R-D252b, re-read before each commit and long run.

## Summary

U1 is built as `docs/design/memfn/walk_loop.md` rev 2 specifies, with the re-check's rulings (R-9, R-10, R-11) folded in.
At a window search that walks with 1 to 4 compares, the kit writes a test macro `<UP>_MF<h>_WT`, a five-line block
(`#if defined(__GNUC__) && !defined(__clang__)`, the gcc one-loop `WL`, `#else`, today's loop as `WL`, `#endif`) and the
use `WL(S, N, C, F) ` in place of the loop. The `#if` lives only in WL's macro text; the loop slot's row decides from the
site's facts alone (D252, R-D252b). The deny `--memfn=no-walk-loop` is caller-facing with no flag bit; denied, the text
is today's byte for byte. Table walks and five-compare walks keep today's text.

- Clang is unmoved: tokens and machine code are equal at all 365 covered rows, at -O2 and -O3, on arm64 and x86. gcc-16
  moves all 365. The 241 nulls are byte-identical.
- Answers are equal in five arms at six guard-page modes.
- The D252 check lands with its four controls red and S5999.
- The night job's 2-row smoke prints `VERDICT c=FAILS`. That is one judged row, timed in ns on a busy Mac: it proves the
  job runs end to end, not the outcome.
- The (B) pins are self-pinned with no abi step.
- S5990-S5999 are written, each REACHED on both binaries, each plant warning-clean under both compilers, and each shown
  red by hand once.

## What was built

- **The kit** (memfn/src):
  - `window_ren.c`: the loop slot `ren_loop[]` (table `wfl`), with its one row `walk-loop`. Its predicate
    `loop_walk_holds` holds when all of these do: the function slot's walk-fn; B-walk; 1 to 4 compares; the plain
    resume; a core offset >= 0; the stop at d >= 0. It is walked by `kit_walk` after the function slot.
  - `window_find.c`: the WT/WL writers (`wf_loop_call`, `wf_loop_define`), the one `#if` (in `wf_loop_define` only),
    and the bit-test spelling `wl_bits`/`wl_stop`.
  - `window.h`, `window_text.c`, `window_efind.c`: the slot and its names.
  - `options.def`: the `walk-loop` deny row (caller line compiler-free). The walk-vector caller line now says "the build
    before the walk macro (the loop macro goes with it)".
  - d252-desc: `targets.def`'s three doc strings and `runcmp.c`'s two row texts name no compiler.
- **R-9 (RECHECK-1) candidacy, built as ruled.** A bit-test candidate has `kit_set_cmps >= 3` AND its members, or else
  its non-members, span <= 63. The compared-constants test is gone, from the writer and from the shape check alike.
  - Population unchanged: the old and new binaries emit identical text at 606 of 606 census rows, and emit_sweep finds
    0 movers over the corpus (c-default, c-vm).
  - The 91 candidates are unchanged.
  - Design §2.5 is corrected as rev 2.1, with the 7 negated sites (RECHECK-3).
- **The three mixed sets** (`[\xbe\xc3\xc8-\xff]`, `[\x00-(<F]`, `(?i)[\x00-(<f]`; each a walk-loop site written as a
  compare chain):
  - Pinned answers in `tests/memfn/walkloop_mixed.rxt`: 26 cases, python re verified (verify_rxt.py 100 %); the harness
    passes them under gcc-16 and clang.
  - The census's guard-page answer leg over them: PASS, 3 of 3. The poison 0 and poison 255 modes plant matches at
    bytes 0 and 255.
  - `[\xbe\xc3\xc8-\xff]` joins the shape check's walk-loop witnesses, which are S5994's and S5998's net.
- **Checks:**
  - `tests/memfn/wrap_shape_check.py` gains the form walk-loop. It checks: undo-to-deny; the gcc arm's literal, rebuilt
    from the WV body (MASK/LO/SPAN recomputed from its compares); the band clause; the bit-test clause. It has five
    witnesses and two NULL witnesses (`[jkxzq][a-z]` five compares, `[A-Za-z0-9]` a table walk: no WL, text equal to
    the deny's, at every target).
  - `tests/memfn/run_simd_floor.sh` runs the new form.
  - `tests/memfn/simd_floor_check.py`'s `callers_of` reads calls by macro expansion (see Checks run).
  - `tests/codegen/run_facts_checks.sh`'s exemption is one general pattern `_MF<h>_W[VLT](` (RECHECK-2), its control
    extended; S5899 re-anchored.
  - The D252 check (below).
- **Spec (D80):**
  - `tuning.md`: new §2.66 with its contents line; §2.43¶3c's scalar-row text.
  - `registry.md` §6: the `walk-loop` row (caller-facing); the layer list; the memfn section floor 22 -> 23.
  - `cli.md`: §2.16¶1 (target doc lines name no compiler); §2.4¶1 (kit row descriptions name none).
  - `memfn/docs/trace_format.md`: table `wfl`.
- **Other readers:**
  - tests/axes/memfn_arm.py MEMFN_CLASS `walk-loop` DIFFER.
  - scripts/emit_sweep.py DIFFER_PINS, ASSERT_ZERO (c-vm) and IDENT_MEMFN.
  - decider census: `ren_loop` and `loop_walk_holds` as members, HITS 85, MEMBER_COUNT 89.
  - u2p_census.py: NEW uses `--memfn=no-walk-loop`.
  - populations.tsv: `kit_include_h`.
  - Shard tables regenerated with their tools: axes via `make cloud-reweight KIND=axes`; mech via
    `cloud_units_plan.py mech --setup 70 --shards 120 --write`.
  - CLAUDE.md lines.

## Census and identity

`tests/memfn/timing/r67_census.py` over the FULL population (u2time_pop.tsv, 606 rows, `--floor 365 --plants`), anchored
at today's tree. BASE is a pcrec built at a8c7020f0. Its last line: `R67CENSUS PASS rows=606 compared=365 nulls=241
stops=0 findings=0 floor=365` (evidence `r67u1_evidence/census.log`, `census_movers.tsv`).

- **Population:** anchor OLD == BASE 606 of 606. 241 nulls (NEW == OLD, no loop macro): 207 table walks, 33 five-compare
  walks and n0528. The design's "240 not covered" plus n0528 is these 241.
- **Clang unmoved:**

  | check | result |
  |---|---|
  | clang tokens, arm64 | eq 365 |
  | clang tokens, x86 (`-target`) | eq 365 |
  | clang machine code, arm64 -O2 / -O3 | eq 365 / eq 365 |
  | clang machine code, x86 -O2 / -O3 | eq 365 / eq 365 |

- **gcc-16's movers:** tokens differ at 365, and machine code moved at 365 at -O2 and at -O3. All are listed in
  `census_movers.tsv`.
- **gcc-16 fold scan:** ok at 365 (-O2, -O3).
- **Class and band:**
  - class: chain 274, bit 91;
  - band: 1: 30, 2: 186, 3: 78, 4: 71;
  - d: 0: 356, 1: 7, 2: 2.
- **Bytes added:** median 655, least 614, worst 724.
- **gcc warnings:** none, NEW or OLD.
- **The census at the final binary.** The census ran on the build before R-9's edit and the writer's refactor. The final
  binary's text is identical at all 606 rows (`r9diff`), and emit_sweep (pre-R-9 binary against the final one, c-default
  and c-vm) finds 0 movers in 8955 compiles each (`emit_sweep_r9_identity.log`). So the census reading is the final
  text's.
- **emit_sweep default identity on clang** (D252: the output does not depend on the compiler that built pcrec): pcrec
  built by gcc-16 against pcrec built by clang. 0 movers in every stream: c-default 8952, c-vm 8952, emit-ir-vm 8976,
  composition 40 artifacts. Self-check passed and the DELIVER witness is ok (`emit_sweep_gcc_vs_clang_build.log`).
- **The deny arm is byte-identical to today's text:** the census anchor (OLD = tip `--memfn=no-walk-loop` equals BASE at
  606 of 606), plus the shape check's undo-to-deny clause at every mover.
- **Shape check, whole corpus, --every 1:**
  - walk-loop: byte 214 / utf8 104 movers, every one in the declared shape. The floors were unpinned at that run, so its
    log shows the two "no floor pinned" lines. Now pinned AT the measure: 214 / 104.
  - walk-vector (on `--memfn=no-walk-loop`): 416 / 127 against floors 411 / 122, 18 passed, 0 failed.

## Answers

The census's answer leg runs find-all on the two-sided guard-page driver (`tests/memfn/timing/r67_gdriver.c`) in five
arms: gccD (deny), gccN, clangN, clangF (`#if 1`), gccF (`#if 0`). It runs at six modes: end, start, poison 0, poison
65, poison 97, poison 255.

| reading | result |
|---|---|
| five arms equal at six modes, with the floor | 365 of 365 rows; matches a row least 4, median 8895 |
| forced arms took the other loop | 365 of 365 (the `#if` line edit moves exactly one line a row) |
| the three mixed sets | 3 of 3, least 98 matches |

Planted nets (`--plants`):

| plant | rows | caught | modes |
|---|---|---|---|
| p92: the limit one past N | 365 | 365 | by `end` at all 365 |
| p93: the stop read at P[0] | the 9 d != 0 rows | 9 | every mode |
| p94: one mask bit cleared | the 91 bit rows, the negated included | 91 | every mode |

Under gcc-16 and clang the harness passes `tests/memfn/walkloop_mixed.rxt` 26 of 26.

## D252 check

`tests/memfn/compiler_agnostic_check.py`, run by `tests/memfn/run_class_population.sh` (`make test-memfn-rows`; the mech
suite mfclass). It has four clauses:

- **(a) tables:** every `memfn/src/*.def` row and every brace-initialized `static const` array in `memfn/src/*.c`,
  comments cut, names no compiler. "Table" is defined by source text in its header, never by a hand list (RECHECK-4).
  - Its first run on today's tree flagged five rows: `targets.def` 89, 93 and 95, and `runcmp.c`'s two (shown against
    a8c7020f0's files).
  - All five are re-worded. The printed ones carry their spec sentences.
- **(b) reads:** compiler macros outside string literals, getenv arguments, and option spellings, in src/ cli/ lib/
  (.c .h .inc .def), memfn/src and memfn/include. The allowlist is EMPTY (RECHECK-5).
- **(c) sites:** emitted compiler conditions appear only in listed form writers, exactly
  `{targets.c MF_NEEDS, window_find.c wf_loop_define}`.
- **(d) sizes:** the reported figure (`--warn-emit-bytes`, the one the caps read) grows from the deny by at least both
  of WL's arms, at three witnesses.
- **Walk:** by `tests/lib/list_files.py` with EXACT pins: srccli_all 159, kit_src_chdef 50, kit_include_h 1 (new row).
- **Controls**, each red in-script:
  - (a) a table row with a gcc field;
  - (b) `getenv("CC")`;
  - (c) a second `__clang__` literal in an unlisted writer;
  - (d) the figure with the gcc arm cut.
- **Result:** checks passed 8, failed 0.
- **Compliance:** the loop slot's predicate reads facts only, and the `#if` stands only in WL's define. The rule itself
  is the owner's (D252).
- **Finding for main, not changed:** pcrec's OWN `--list-axes` rows `part-layout:*`/`part-residual` ("gcc deciding") and
  `wrapper W1` ("gcc's tail jump") name a compiler in descriptions. They are outside R-D252b's kit-table scope and are no
  option or read. The cli.md sentence is scoped to kit rows for that reason.

## The night job and its smoke

`tests/memfn/timing/r67time_job.sh`, key `300-kit-r67time`, in u2time_job.sh's header form. Its inputs are fixed:

- **The rule:** `r67time_rule.md` at c36d60faf (sha256 f6b062c1..., checked).
- **The list:** fresh3.tsv (sha256 55bfaab9..., checked).
- **The reader:** verdict3.py, with texts3.py/texts3.sha256, all by git show at c36d60faf.
- **The tools:** checked by blob.
- **Placements and rounds:** 4 and 16, fixed in code (r67time_ptime.py, provenance loopwhy's ptime.py blob 265a55fce).
- **The commits:** N_SHA = fefe435e8 (the last commit moving a timed byte); O_SHA = a8c7020f0.
- **Its own worktrees:** detached, at the pinned SHAs.

R-8 as built:

- (1) A manifest step records N/O and the sha256 of every generated text timed, then prints the `R67TIME TIMES ...
  manifest-sha256=` line into the log and verdict.txt.
- (3) The dry run prints `boxqueue: not-before <next 01:00>`.
- The rule's equal-matches check is inside the run: verdict3.py reports `VERDICT FAILS both` on different matches.

Dry run (`r67u1_evidence/job_dryrun.log`; its `boxqueue:` lines are the job's header):

    boxqueue: not-before 2026-12-31T01:00
    boxqueue: cap 3600
    boxqueue: patience none
    boxqueue: est 1200
    boxqueue: idle-ok
    boxqueue: expect verdict=1 lines=^VERDICT

**The 2-row end-to-end smoke.** On the Mac with R67T_* env (rows g0031 c2 and g0121 table, gcc-16,
`R67T_CYCLES_FROM_NS=1`), it ran every step: inputs, worktrees, 4 builds, bundle, manifest, placements, census (0
findings), ptime (96 programs, 0 bad), verdict (selftest 9 of 9). Its log is `smoke_2row.log` and its verdict
`smoke_verdict.txt`. It printed:

    R67TIME TIMES N=fefe435e8b416adf573503558f105afb09cf0449 O=a8c7020f0297febfa14ddb05998ed4dd76b8b560 texts=6 manifest-sha256=22d4f50e0b95f03ac7d2ea33a3cf345736e4269340219b9f7d9040e2ff73dac3
    VERDICT c=FAILS

That is one judged pattern in ns on a loaded Mac: natural N/O 0.715, dense 1.094. The rule's marks need the stratum's
count, so FAILS on one row is the expected reading of a cut list. The table null reads 0.999. This is not a timing
reading.

**The expect line** above is taken from that real output (`lines=^VERDICT`).

## Sabotage rows

S5990-S5999 are in `tests/mech/sabotages/`. Each was REACHED on the clean tree: `REACH_ONLY=1 run_sabotage_matrix.sh`
reached 10 of 10, and every probe gives the same expected lines run against the gcc-built and the clang-built pcrec.

Each plant applies once, and is warning-clean: under gcc-16 and clang (`-Wall -Wextra -Wshadow`), no warning the clean
file lacks (clang's 4 missing-field warnings on window_ren.c's ren_search rows are the base's).

Each was shown red by hand once, in a plant copy of the tree with its own build:

| id | plant | detector, suite | red by hand |
|---|---|---|---|
| S5990 | `#if defined(__GNUC__)` alone | shape, simdfloor | `uses ['RX_MF1_WL'] vs definitions []` |
| S5991 | the gcc arm drops `__builtin_expect` | shape | `the gcc arm is not the design's literal` at all witnesses |
| S5992 | the limit `+ 1` | shape (plus the census p92 off-mech) | literal, all witnesses |
| S5993 | the stop at `P[0]` | shape | `[a-z]{2}[A-Z]` at 4 targets |
| S5994 | the mask's top member cleared | shape | `(?:[.!?])` literal |
| S5995 | WF_WALK_LOOP_CMPS = 5 | shape | the band clause, and the null `[jkxzq][a-z]` at 4 targets |
| S5996 | the deny unread | shape (a) | `moves=False calls=1` |
| S5997 | the block through the use sink | harness on tests/ucp, plus shape | the harness reports `gcc-16 failed to compile generated code` |
| S5998 | the candidate as the chain | shape | `(?:[.!?])` literal |
| S5999 | `__GNUC__ >= 4 ?` in `loop_walk_holds` (R-10: a compiler test in a kit DECISION predicate) | D252 (b), suite mfclass | `(b) memfn/src/window_ren.c:516: the compiler macro __GNUC__ read` |

No mech batch was run locally (the brief): the manager sends the cloud mechrows. Other checks:

- `python3 scripts/check_sab_reach_arms.py --selftest`: green.
- `python3 scripts/m6read_check_sab_anchors.py`: all runner plants apply.
- `make test-cloud-population`: all kinds hold.
- The sabotage compile pass inside test-codegen: 2646 rows, the same 2 red rows as at the base (S-U11, S3602); the 10
  new rows compile.

## Pins

- **abi:** none (D207; the text is program text, and WL/WT are no stamps).
- **The (B) and (A) bases:** `tests/codegen/run_recursion_identity.sh`'s FILEPIN and ABASEPIN are SELF-PINNED to
  fefe435e8, the lane's last src/memfn commit, at abi 121.
  - The gate was NOT run by this lane: it is the cloud kind `recidentity`. The manager runs it and re-pins to the
    landing merge.
- **The floors:**

  | where | pin |
  |---|---|
  | wrap_shape_check walk-loop | 214 / 104 |
  | MEMFN_CLASS walk-loop | byte 214 / utf8 104 c-default, 0 c-vm, both layers |
  | emit_sweep DIFFER_PINS | the same; c-vm in ASSERT_ZERO |

  The MEMFN_CLASS and emit_sweep figures come from the shape check's measure, the same one-binary default-vs-deny count
  that gave walk-vector's equal figures in all three tools. They are NOT yet a `--measure` run of memfn_arm.py or an
  emit_sweep arm run. The cloud axes run is their first reading; a difference there is a re-pin with its reason.
- **The registry section floor:** 23.
- **decider census:** HITS 85, MEMBER_COUNT 89.
- **populations.tsv:** `kit_include_h` 1.

## Checks run

Every check was run on the Mac at the tip build (gcc-16) unless the row says otherwise.

| check | result | notes |
|---|---|---|
| `make CC=gcc-16` | built | |
| `make strict CC=gcc-16` | clean | |
| `make test-codegen CC=gcc-16`, tip and base a8c7020f0 | both red | see below |
| test-codegen's two new reds, rerun alone after their fixes | run_facts_checks.sh 0 failed; run_codegen_tests.sh 373 passed, 1 failed | the 1 is SABCOMPILE, the base's own 2 rows |
| `make test-encoding-checks` | red | identical red at the base: DD12a(i), 3 start-gate pairs `a{,3}` and the like, libpcre2's "cannot match empty" |
| `make test-partlayout` | 9 red | IDENTICAL red set at the base: the part-layout stamp expectations `prefilter=inline/none` against `inline/held` |
| `make test-memfn-simdfloor` | green: c18 0 failed, wrap 0 failed, wrapl 0 failed | walk-loop byte 217 / utf8 106 movers against floors 214 / 104 (the 3 + 2 above the pin are walkloop_mixed.rxt's) |
| `make test-memfn-rows` | green | rows, decider census, class population with the D252 check |
| `make test-registry` | green | |
| `bash tests/memfn/run_rows.sh` | 281 passed, 0 failed | |
| decider_census.py | 124 passed, 0 failed | |
| run_class_population.sh, with the D252 check | 9 passed, 0 failed | |
| `tests/registry/axes_registry_check.sh` | 329 passed, 0 failed | |
| `make -s test-plan-lint` | 2 / 0 | |
| `make -s test-spec-history` | 11 / 0 | |
| `make test-cloud-population` | PASS | |
| the harness on walkloop_mixed.rxt, gcc-16 and clang | 26 / 0 | |

- **test-codegen, tip and base:** the base red set is K100 (run_size_term), case_spelling_identity's empty .text cells,
  residual_twins' plant and population, and SABCOMPILE's 2 rows. The tip has exactly two reds more:
  - `[K37]` on two lines of r67time_job.sh (`$PCREC_TMPDIR` read as the binary): fixed by bracing;
  - `[facts-decisions] walk` (WT/WL lines read as stamps): fixed by the general `_W[VLT](` exemption.
- **simdfloor's first run at the tip was RED (80 cells), with the base GREEN.** The cells were C9's -O0 rule at
  armv8-a: `rx__valid_upto, which calls rx_mf1_vs0, holds no tbl`.
  - The cause was a READER. `callers_of` gave each line to the nearest column-0 definition above it, so the WT/WL
    `#define` lines, which stand at file scope after `rx__valid_upto` and name the span helper, were read as that
    function's calls.
  - The fix, in `tests/memfn/simd_floor_check.py`: a preprocessor line belongs to no function, and a call in a
    function-like macro's body counts for every function naming that macro, transitively (WL names WT). That is
    where the expansion puts it.
  - The rerun is green, and no sabotage anchor moved.
  - The general defect class is "a reader that attributes text by position, not by expansion". No other artifact
    reader in the sections run here went red.
- **Also run alone, green:** test-memfn-arch, -arms, -deleg, -forms, -guarded, -link, -manifest, -rank, -reach and
  -targets.
- **test-memfn-stamps:** 41 red, an IDENTICAL red set at the base (`LIBC ... but the compile calls ...,memset`, gcc-16
  on the Mac).
- **Not run here:** test-memfn-g2 (1146 s on CI), -d27region, -finder, test-corpus and test-startset. They are left
  to the manager's cloud test.
- **NOT run (the brief):** the whole `make test` (the manager sends the cloud test) and the long mech batch.

## OWED

none

## STATE AT HANDOFF

OWED: none

- **Branch and pins:** lane/memfn-r67, pushed; its tip is in the reply. The code tip is fefe435e8, which the night job's
  N_SHA names; after it, no timed byte moves.
- **Lock:** the lane held `/Users/claude/pcrec/worktrees/.mac-suite.lock` from 12:36 for the census, shape and section
  runs, and removed it at the end.
- **Scratch worktrees:** the night job's smoke made detached worktrees under `/var/tmp/pcrec-claude/scratch/r67u1/`, and
  each is registered in the main repo's worktree list. The sonnet sub-lane made `job/wt/r67time-{O,N}`, at a8c7020f0
  and 47fad13cc; this lane made `job2/wt/r67time-{O,N}`. `scripts/wtprune` does not reach paths outside `worktrees/`
  (dry run: not listed), so they are left for the manager to prune. The lane ran no raw `git worktree remove`.
- **The cut list:**
  - The sub-lane (sonnet, a6c5e3fd96e992e0b) wrote the job's three files. This lane reviewed them, added R-8's manifest
    and not-before, and ran the smoke.
  - `scripts/borrowtree` refuses on the Mac (`/var/tmp` is a link). BASE was built from the sub-lane's base worktree
    instead, `pcrec.base`, at a8c7020f0.

## Charter vs committed

| charter item | committed |
|---|---|
| WT and WL writers, `#if` only in WL's macro | window_find.c `wf_loop_define` (the one `#if`); D252 (c) pins the site list |
| bit-test spelling at the candidates (R-9 candidacy) | `wl_bits`/`wl_stop`; 91 candidates; walk_loop.md rev 2.1 §2.5 |
| table and five-compare walks keep today's text | the census's 241 nulls byte-identical; shape NULL witnesses |
| caller-facing deny row, no bit | options.def `walk-loop`; registry.md §6 row; tuning.md §2.66 |
| targets.def re-wording plus spec | targets.def, runcmp.c; cli.md §2.16¶1, §2.4¶1 |
| D252 check, control, S5999 | compiler_agnostic_check.py (4 controls); S5999 (R-10 shape) |
| S5990-S5998: BEFORE/AFTER, warning-clean plants, REACH on both binaries, red by hand | tests/mech/sabotages/S599[0-8]_*.sh; the table above |
| shard tables regenerated with their tools | cloud_axes_shards.tsv, cloud_mech_shards.tsv |
| pins: (B) re-pin, no abi step | run_recursion_identity.sh FILEPIN/ABASEPIN self-pinned; abi 121 |
| spec hunks and CLAUDE.md lines | tuning, registry, cli, trace_format; tests/memfn and timing CLAUDE.md |
| clang census, full population | census.log: PASS, 365 compared, tokens and code equal |
| gcc-16's movers listed | census_movers.tsv |
| answer arms on the guard-page driver | 365 of 365, six modes; plants p92-p94 caught |
| deny arm byte-identical | anchor 606 of 606; the shape undo |
| emit_sweep default identity on clang | 0 movers, 4 streams |
| make, strict, test-codegen with gcc-16; sections alone, reds compared at base | Checks run above |
| plan-lint, spec-history, cloud-population | green |
| night job: rule and list sha256, 4 placements x 16 rounds, own worktree, est/cap/idle-ok, expect from real output, dry-run, 2-row smoke with VERDICT | r67time_job.sh; job_dryrun.log; smoke_2row.log (`VERDICT c=FAILS`) |
| R-8 (1) manifest, (3) not-before and in-run matches check | manifest step; `boxqueue: not-before`; verdict3 |
| R-11 pinned mixed-set tests | tests/memfn/walkloop_mixed.rxt |
| report, history index | this file; docs/dev/history/claude_md/docs__dev__lanes.md |

## THE TIMING VERDICT (kit manager, 2026-12-31, as relayed by main)
`kit-r67time` ran on the Linux dev box on 2026-12-31 at 00:18. The owner freed the box early, and the box was quiet. Run dir /var/tmp/pcrec-pcrec/scratch/r67time/run-40810e1a3; 332 s, rc 0.
- **Last line:** `VERDICT c=FAILS`. Census findings 0; null 1.8 %; 1,071 cells; 0 bad programs.
- **Marks:** yes / yes / NO.
  - Natural 0.875 and none 0.859, with no text above 1.00.
  - Cells over 1.10: natural 7.9 % (limit 2 %) and made 3.4 % (limit 5 %).
- **By the frozen rule:** no row, today's loop stays, no re-run, and no exception picked from the run.
- **Main's observations (not ruled):**
  - c3 (30 patterns): natural 0.957, with 20 % of its natural cells over 1.10. In 5 of its losers on `none`, today's loop runs 9-10 instructions a byte at 1.51 cycles (2.01 at one placement); the walk loop runs 12 instructions at 2.0-2.1 cycles at every placement.
  - c4: 0.895, with one loser, g0109 (6.45 instructions today, 12 for the walk loop).
  - c1 0.878 and c2 0.781, but 3.3 % and 7.5 % of their cells over 1.10.
  - g0034, g0038 and g0059 are equal on `none` (7 instructions, 1.01 cycles) and lose only on texts with near misses; the cause is not found.
- **Disposition:** this branch is KEPT, unmerged: the owner wants the form saved. No new loop work. A narrower row would need its own rule and fresh patterns, after the DFA work.
