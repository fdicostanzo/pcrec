# tests/core — unit checks on an internal helper that belongs to no single feature

[REVW.U L5-R0.3] (`docs/dev/reviews/lens_reports/lens5_unit_seams.md` R0.3):
this directory is the home for a NEW check on a `src/core/`-style helper
whose subject spans more than one feature directory, or belongs to no
feature at all. It is NOT a generic `tests/unit/` — every existing
unit-shaped check in this tree stays co-located with the suite that owns
its subject (`tests/codegen/cpset_model_check.c`,
`tests/parse/branch_count_check.c`, `tests/mrl/cwmax_check.c`,
`tests/backrefs/fold_agreement*_check.c`, `tests/utf8/
startbnd_backend_check.c`, `tests/registry/*.c`) — moving them here would
be a second home for something that already has one, for zero gain.

## Files

- **sat_arith_check.c** / **run_core_tests.sh** — [REVW.U L5-R2]: THE SATURATING-ARITHMETIC AGREEMENT between ...
- **sb_fragf_check.c** — [REVW.2] wave 2 stage 3: `pcrec_sb_fragf`'s own property, below any emitted artifact.
- **message_fit_check.c** -- how `shared/message_fit.h` cuts a long message.
- **sb_stamp_check.c** — [REVW.2] wave 2, EP2 step 10 / lens 1 X8: `pcrec_sb_stampf`/`pcrec_sb_stampwf`/`pcrec_sb_stamp_str`, the artifact-stamp primitives, which emit ...
- **alloc_inject.h** / **alloc_check.c** / **run_alloc_tests.sh** — the allocation-failure injector: every allocation and file call of a set of witnesses failed in turn (W1 to W10, the file header describes each). `--decline` runs W8 (the decline window of an optional DFA build), `--w5-only` W5 and W10 (every listing and file-reading compile, every lib/pcrec.h function).
- **cli_alloc_shim.c** / **cli_alloc_check.py** / **run_cli_alloc.sh** -- [K99] the command line under the same injector; run by run_alloc_tests.sh and by tests/resource.
- **file_calls_check.py** -- K226, K239: every file call is asked through `pcrec_ks_there` or listed with its reason; every read asks `ferror`.
- **alloc_calls_check.py** -- K250: analyze/ and shared/ allocate only in `xmalloc` and its siblings.
- **file_call_fallbacks.tsv** -- the file calls whose failure has a right answer of its own; read by the three checks above.
- `run_asked_check.c` — [LOOK-LOCATE] RM: the necessary run refuses an ask made before its forward machine is built.
- `decline_refusal_check.c` — [CHECKERS] U7a: the whole refusal text of every row of dfa.c's `decline_kinds[]`, per route.
- `varexp_check.c` — [VAR] M1: the expansion grammar (`src/core/varexp.c`), checked below any artifact and below any match. 47 sub-checks: accept rows, refuse ...
- **partition_check.c** -- [DFA-MIN-FAST] B1: `src/ir/partition.c` against its contract (a)-(e) on literals and against a pair-table reference written from the definition of the coarsest stable partition (exhaustive n<=4, seeded random n<=64), a duplicate-input memory drill and a 20,000-state chain under 0.1 s CPU. Sabotage S3663, S3665.
- **product_sim.h** -- the plain simulators of a built `Dfa` (search, reverse, match-here, seeds), shared by product_check.c and `tests/bool_ops/span_check.c`.
- **product_check.c** -- [CHECKERS] U2b (lane gfu2b, 2026-12-03): the dark checker product (src/ir/dfa.c) reached through a compose hook and a test-local `LOOK_DFA_CHECKER` row; search (minimized and not), reverse, match-here, retry and marked machines vs libpcre2 (dlopen, exit 77 = SKIP) over generated subjects, plus the width walk vs ERASE; positives per line, exact PASS/NOTE pins, a K7 decline row in a forked child under its own allocation bound (tests/lib/heapcap.h, growth_driver's mechanism: RLIMIT_DATA, a live-heap budget under ASan, so it RUNS on every build; Mac untested, r155), the inconclusive count pinned (0), every position view read AND stepped from (EOL included, r154). Sabotage S3781-S3792 (S3792 is caught by the build-site entry check this check reaches, not by a product_check line), the r153 rows S3793-S3798 and the r154 rows S3799-S3801 (S3802 is caught by the charstep corpus, not here). U2c-3 (lane u2c3): reverse lines primed, search/match-here/retry from EVERY nonzero start through the start-index column (`@from`), a per-case `facts` line, and CK_COUNT rows (charge windows; refusals AT the priming row read from the build trace); sabotage S3839-S3844. r161 (lane u2c3fix): the scan-edge pass on the forward machines, the facts line BEHAVIOURAL on all four machines, `\G` hosts seeded from `s1g`, a FAIL past 64 lookarounds, the priming-decline row, the walk-work count row and a CPU RATIO row (least of 3 builds, K -> 2K); sabotage S3904-S3913. U2d (lane u2d): `reverse@from` (the RESOLVE twin below `search_from`) and `find-all` lines, the phase/twin facts, reverse COUNT rows (exact interned/RESOLVE/minimized, a refusal AT the reverse build), `product_check counts` runs the count rows alone; sabotage S3864-S3873. r162 (lane u2dfix): the phase-closure facts clause, the both-plants witness, the k-alternated refusal row (per-class stepping charged), r161's CPU row now a READ ratio row (`Ctx.chk_reads`, an operation count), and `product_check collide` (a second runner pass, every product state hashed to one slot via the test-only `Dfa.hash_collide`: intern's phase compare's net); sabotage S3934-S3936. U2e (lane u2e): `utf8-search@from` lines (`CK_UTF8`, libpcre2 UTF mode), the decline-row and ACCEPT-UNIFORM checks in the facts block; `run_core_tests.sh`'s lever-row section (the default since U3 step 4; the test-only `--harness=product` until 4c); sabotage S3884-S3898. r164 (lane u2efix): the never-match proof's line (vs libpcre2 positives; `z(?=ab)`, a primed reverse machine with row 0 dead), a nullable CK_UTF8 host (E1 sealed in the hook, the host's real gate), `utf8_done`, the accept-uniform NOTE; sabotage S3893 (re-aimed), S3949-S3950. K174 (lane u2e2b1): the sampling-bound rule for `primed`/`dist_accepts` (a fact with no evidence is a NOTE naming its shortest witness vs the pool's longest subject), one EXTRA subject per case (`extras[]`); sabotage S3990-S3991. U2e-2 R4 (u2e2b1): the REACH AGREEMENT line (every checker: bytes >= characters; `pcrec_nfa_side_reach` = the per-side fold), the CK_UTF8 case `(?<=é)c`; sabotage S3995-S3996. R8: the reverse simulator's SCAN-EDGE arm (the pass runs on `rd` as the driver runs it) and four chain-bearing / counted-lookbehind cases; sabotage S4003-S4004. r170 (u2e2b1fix): the agreement floor reads a run-level `utf8_any`; a named `extra subjects` line (S3991); the pool is `pool_open`/`next_subject`. K178 (k178fix): the never-match line's near-miss control `(?<=ab)(?<!a)c`; start_readers.tsv's `seed_cells_live` row.
- **start_readers_check.py** + **start_readers.tsv** -- [CHECKERS] r164 R-1/R-14 (lane u2efix): the start-state reader census BY ROLE as a check, run by run_core_tests.sh: every src/ function reading `s0`/`s1u`/`s1g`/`seedcol`/`nprime` directly is a table row (role, READS, disposition), stale rows fail, each row's READS (the exact members, macros attributed to their users, plus the accessor calls it rests on; r165 R-5) is compared, and each `PcrecDeclineSite` is asked by exactly one `pcrec_dfa_site_declines` call. Lists src/ from the filesystem, not git: it must run in a mech plant tree (a `git archive` extract, no .git). Sabotage S3951-S3952, S3967 (the r164 R-1 revert). Fact (3) (r165 R-7): the slot stamp `cqstamp` is read in `slot_live` alone, so the READ ratio row's counter sees every read (S3968). r170 (u2e2b1fix): rule (2b), each `.decline` column site's ROLE vs a hand table (S4020).
- **harness_levers_check.py** -- [CHECKERS] U2e-2 R3 (lane u2e2b1, 2026-12-04): THE LEVER TABLE (`src/core/harness_levers.def`) as a check, run by run_core_tests.sh: every `PcrecHarnessOptions` member is exactly one row of its kind, and every row has a reader under src/ (the dead-lever arm, r168b F2); five in-memory self-test plants, each red on its own clause (r170: VALUE reads through a harness pointer, spellings distinct). Sabotage S3992-S3994, S4021; S4022 (attempt-look). run_core_tests.sh's `attempt-look` section (R2): 11 shapes x 2 engines byte-identical between lever and lever + `-fno-long-lookaround-dfa` (U3 step 2; formerly with and without the lever); its decline-set section (R5): forms declined under both levers, read off RX_DFA_SCAN / `revend_dist` (sabotage S3997-S4000); its island-exclusion rows (R10, S4006); U3 step 2: two-arm rows read lever vs lever + `-fno-long-lookaround-dfa`, plus the deny row (S4423) and the `-fprefilter` yield row (S4424).
- **first_row_check.py** -- register row 19 (lane lookrm): every `PCREC_FIRST_ROW` table ends in an undeniable row whose test always holds. Sabotage S4800, S4801.
- **flag_access_check.py** -- [FLAG-ACCESS] (lane flagacc, 2026-10-10): THE OPTION WORD'S READER CENSUS AS A GATE, run as the last section of `run_core_tests.sh` (a source ...
- **scratch_builder_check.py** -- [K155] (lane k155fix, 2026-11-24): THE COMPILE PATH'S BUILDER CENSUS AS A GATE (a source scan in `run_core_tests.sh`): no heap StrBuf, private Arena or raw heap call under the compile-path layers outside its named allowlist (reasons inline), plus the scope rules (L2-static, L4, D-7, readers, `counted` (r110 B1/B3: the five counted entries and `walk_part`'s lend pair), `seam` (r110 C: seam types carry no outer channel; an ALLOW row there is U8's trigger)) and D-11 (the type-keyed `mf_arena` binder rule: only `pcrec_memfn_art` binds, and to `&cx->arena`; sabotage S3614), every Job StrBuf freed by job_cleanup; self-test fixtures, floors, stale rows FAIL. Its independent control is `alloc_check.c`'s stranded-heap property (W1-W6; sabotage S3570, S3571, S3580-S3584).
- **memgate/** -- [ARENA-SCOPES] T1: the per-compile memory and cost gate (`make memgate`, opt-in, never in `make test`): peak live heap, attempt-arena block high-water, growth-ladder refusals and instruction counts, two built sides compared compile by compile. Own CLAUDE.md.
- **ksrc_deps_check.sh** -- [KNOW-SRC] K0 (lane ksrc, 2026-10-16): the knowledge module's DEPENDENCY RULE (`docs/design/measure_sets.md` rev 3 §9.2, sabotage S989).
- **ucd_wall_check.sh** / **ucd_wall_check.py** -- [DATA-PLAN] A1 (lane dpcompact, 2026-11-24; hardened by dpfix after review r97): THE UCD WALL, one module (`src/parse/ucd_tables.c`) understands the Unicode tables' format. The .sh is a wrapper; the .py derives its needle from the module and its product, scans every non-prose file (docs/ code included), has a src/lib/cli population floor and a whole-pipeline planted control, and lists in its header what a text wall cannot see. Mech S3575-S3579, S3587-S3592.
- **kindrow_check.sh** -- [INLINE-C] stage 1a (lane ic1a, 2026-10-26): `src/core/kindrow.def` is COMPLETE — the AKind/row census as text, a control, and four plants (new kind, deleted/swapped/duplicated row) that must fail to compile. Five `-fsyntax-only` runs on one subject, ksrc_deps_check.sh's shape.

## What this directory is for

A helper qualifies for a check here when its SUBJECT does not belong to any
one existing test directory. The first instance
(`sat_arith_check.c`) checks a primitive whose two remaining independent
implementations live in two different directories (`src/opt/mrl.c` — the
shared caller since [PATFACTS] step 3.6 unified mrl.c's and callgraph.c's
own copies — and `src/gen/emit_vm.c`) — no single existing test directory
owns both. `sb.c`/`arena.c` (`src/core/`) and the growable-array/text-kit
primitives wave 1 builds (R3/R4 of the same lens 5 report) are the intended
future population.

## The build

Every check here builds through `tests/lib/unit_cc.sh`'s `unit_build`
function — the ONE way an internal-property check is compiled (`-Ilib
-Isrc`, `$SANFLAGS` threaded, `$LIBPCREC` linked, `-Werror` unconditionally).
Its header argues the policy.

## The cost budget (R0.4)

A shape, not a stopwatch: **one gcc invocation and one process spawn per
SUBJECT.** No check in this tier may invoke `pcrec` or `gcc` per case (that
is a differential driver and belongs in the suite that owns the feature,
under D45's gen-timeout budgets), and no check in this tier may read the
`.rxt` corpus. `sat_arith_check.c` is one binary of several sub-checks.

History (long narrative moved verbatim, not auto-injected): `docs/dev/history/claude_md/tests__core.md`.
