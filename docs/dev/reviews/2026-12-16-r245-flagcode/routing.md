# routing findings (round r245 flagcode)

## Findings

ROUTING-1 (CONFIRMED by static read; severity maintenance / sanitizer coverage; effort S; blast radius: `make asan|ubsan|san` verdict for one suite)
tests/core/run_core_tests.sh is in tests/lib/san_scripts.txt (line 100) but never reads `$PCREC` (0 non-comment hits). It spells
`HARN="${PCREC_HARNESS:-$ROOT_DIR/build/pcrec-harness}"` (line 464) and `PUB="$(dirname "$HARN")/pcrec"` (line 653), so every compile it makes,
including the K190 lever rows the subject adds (`--harness=no-ctx-node`, lines 802/819/822/826-827 via `pcrec_lever "$PUB"`), runs the
UNSANITIZED `build/` pair. The sanitizer targets set only `PCREC=$(CURDIR)/build-asan/pcrec` and `LIBPCREC` (Makefile ASAN_ENV/UBSAN_ENV/SAN_ENV),
never PCREC_HARNESS, so "both axes instrumented" is false for this suite, and a stale `build/` (older commit) is tested QUIETLY instead of the tree
under test. Pre-existing in BASE (same two lines), but the subject made it matter: it added lever calls there and a new routing rule whose
default is the right one (sibling of `$PCREC`, lever_bin.sh:16). The default is spelled two ways across the tree: 8 scripts default to
`$ROOT_DIR|$TREE/build/pcrec-harness` (run_simd_floor.sh:44, run_compound_unit.sh:66, run_shell_checks.sh:35, run_core_tests.sh:464, run_prechecks.sh:257,
card_decline_cost.sh:35, card_plt_self.sh:44, run_opt_werror.sh:35) and 5 to `$(dirname $PCREC)/pcrec-harness` (run_axes.sh:1911, lever_bin.sh,
d27_restart/run_lever.sh:28, run_cover.sh:34, run_product_emit.sh:95); run_prechecks.sh:257's own comment says "the built harness beside the compiler under
test", which is the sibling form it does not implement. Only run_core_tests.sh among the 8 is in the sanitizer list. Fix class: default
`HARN` to `$(dirname "$PCREC")/pcrec-harness` (grep count 8 sibling sites); confirm: `make asan` with build/ deleted should then still pass.

ROUTING-2 (CONFIRMED by running the rule; severity design / maintenance; effort S; blast radius: any caller with an ambient PCREC_HARNESS)
tests/lib/lever_bin.sh:16 lets `$PCREC_HARNESS` override the sibling rule unconditionally, even when `$BIN` names a DIFFERENT tree.
Proof (sourcing the rule): `pcrec_lever_bin /treeB/build/pcrec -p rx --harness=no-revdet` prints /treeB/build/pcrec-harness; with
`PCREC_HARNESS=/treeA/build/pcrec-harness` in the environment it prints /treeA/build/pcrec-harness. Consequence: a lever call on tree B's compiler
silently runs tree A's harness (a different commit, or a sabotage plant's unplanted twin). run_sabotage_matrix.sh sets both variables for the
lever-bearing arms I read (3259/3277/3307/3930); an arm that sets PCREC alone inherits whatever the operator exported. Failure mode is QUIET (the
lever works, on the wrong binary). Close it in the rule, one place: honour PCREC_HARNESS only when its dirname equals BIN's dirname, else ignore/warn.

ROUTING-3 (SUSPECTED, answers standing question "sibling of a family"; severity maintenance; effort M)
The lever-routing rule is closed by construction for exactly one idiom (shell `pcrec_run` / `pcrec_lever` / `pcrec_lever_bin`; harness/run.sh:1821,2085
and every `.rxt` corpus arm go through it). It is re-implemented, not shared, in 5 other places: emit_sweep.py lever_argv/lever_spelling (reads each
side's own --list-axes: correct and deliberate), tests/memfn/rows_check.py:344 (`plain = "build/pcrec-harness" if any(f.startswith("--harness=")...)`),
run_cand_oracle.sh:132-139 (`case " $flags " in *" --harness="*) wbin=$HBIN`), run_facts_checks.sh rget() (a `bin` column plus pcrec_lever), and
tests/memfn/site_census.py:334 `config_class` (classifies a row "harness" by the spelling of its flag). The last is the same conflation flagtri2
fixed in run_cand_oracle (a `--harness=no-<axis>` DENY is spelled like a routing lever): benign today because PASS_CONFIGS holds one row
(`kit-proof`), wrong the day a deny row is added (a deny reaching a default-reachable preview row would be scored as harness-only). Nothing
enforces "a `--harness=` word reaches only pcrec_run / pcrec_lever / an explicit harness path". I read the bare `"$PCREC"` command-word lines in the
20 lever-spelling .sh files (66 by grep; run_facts_checks.sh refuse() and column readers, run_wclass_census.sh `"$@"`, run_reject_tests.sh $encargs,
run_rev_end.sh 116/245, run_vm_tests.sh 557/566, ...): none carries a lever today, so the family is closed IN FACT, not by construction. A misroute onto
the shipped binary fails LOUDLY (`unknown option '--harness=...'`, rc 1, shown below), but 3 sites turn rc!=0 into `continue`/REFUSED-skip
(run_possessify_tests.sh:487/505, run_rev_end.sh:116-117), where it would shrink a population until a floor notices. What closes it: the codegen
K37 structural pass (run_codegen_tests.sh ~3500) already enumerates every bare `"$PCREC"` invocation with an allowlist and reasons; one more class there
(in a file whose text spells `--harness=`, a bare compile line with variable args must be allowlisted or use the rule) is the same shape, a
one-row addition. Also split the spelling (`--harness=no-` prefix = deny, any other `--harness=` = route) in one predicate so config_class-like readers
share it.

ROUTING-4 (CONFIRMED cross-repo coupling; severity maintenance / process; effort S on our side; blast radius: pcrec-bench at its next repin)
pcrec-bench spells 3 demoted-flag configs LIVE in testees/pcrec/configs.toml (661 `-fno-alt-island`, 726 and 732 `-fno-cls-fold`) and ~25 code sites in
tools/selfcheck.py (7049, 7232, 7239, 7352, 7872-7980, 11146-11147, 11828, 11847-11875, 12078, 12235-12276 ...) call the pinned pcrec with demoted
`-fno-*` flags. They run against pinned pre-demotion builds (testees/pcrec/pin.sh builds `make` -> build/pcrec), so nothing breaks today; at the first
repin to a commit with this subject they fail LOUDLY (unknown option; selfcheck scores a refusal `bad`, e.g. 7054-7058). The migration path exists
(adapter.py:4249 `compiler = "pcrec-harness"` plus one `--harness=WORD` per config) but is ONE lever per config, so a two-lever arm such as
`--harness=no-start-width --harness=no-start-landing` has no config spelling yet. pcrec's docs/dev/inbox_from_pcrec.md carries no FLAG-DEMOTE entry
(grep `FLAG-DEMOTE|demot` finds only unrelated lines). Action on our side: one `[inbox]` note naming the 20 + the dropped `-fno-req-set-lead`, the lever
spelling and the one-lever-per-config limit, before the pin moves.

ROUTING-5 (CONFIRMED; severity doc; effort XS)
Stale spellings of removed flags in live text: src/dump/axes_dump.c:1212 prints `# cli_flag: the -f/-fno-/--engine= spelling, empty for a candidate
reached only as a fallback` while 26 rows of the shipped `--list-axes` (column 11) now carry `--harness=no-<axis>` spellings the shipped binary refuses
(BASE listed 0; docs/spec/registry.md documents it, the binary's own header does not); tests/axes/run_axes.sh:94-157 (comment block still describing
`AXES="-fno-premul-table"` and its expected output); tests/memfn/run_presence.sh:9; and studies/u3_island_twin/gen_bases.py:59 + f1.py:7 (executable:
argv `-fno-premul-table -fno-anchored-dfa` to `pcrec`, a loud failure on this build; studies are never built by make, so a note in that CLAUDE.md that the
recipe needs the pre-demotion commit or pcrec-harness + levers is enough).

ROUTING-6 (SUSPECTED; severity design; effort XS)
scripts/emit_sweep.py `--extra '--harness=no-X'` (and `--extra-base`) is spliced by opt_argv into streams 1-4 on the plain `pcrec_bin` of both sides, never
through lever_argv (used only by the `--arms` table, line 2195; `--axis-arm` is the intended spelling). It fails LOUDLY per compile, but no early
`ap.error` names `--axis-arm`; with a floor-free `--limit` smoke run it would report 0 movers, which reads as "the axis moves nothing". Not run (compile
budget kept); the shipped binary's refusal was shown directly.

UNLOCKS (standing question "general form + unlocks, with triggers")
General form now in the tree: a deny that cannot be slower for a caller (the `flag follows caller effect` rule) is one `PCREC_XAXIS(n, NAME, "--harness=no-x",
default)` row in src/core/axes.def + one row in tests/axes/xaxis_manifest.tsv + a tuning.md heading; its denial is a key (address of the row), never a
bit, so the 64-bit word no longer bounds the axis count; the test routing, the registry listing, run_axes arms, cloud shards and the identity
instrument (emit_sweep --axis-arm) pick it up from the row.
 U1. The 3 medium DEMOTEs (flag_audit rows 9 `-fprefilter`, 16 `-fno-offset-skip`, 38 `-fno-cls-pack`): same one-row recipe. Trigger: free public bits
     <= 4 (the hard trigger recorded for [IFACE-PUSH]; the audit counts 26-30 free) or the [IFACE-PUSH] push itself. Row 16 is the audit's own least certain.
 U2. The 6 UNSURE rows (10, 21, 32, 36, 48, 52): each needs its named measurement first (altcls merge vs factor timed separately; scan edge on digit runs;
     run-pinned on dense subjects; kit vs bitmap on wide classes; 48 is a ruling: `-fmemfn-simd=none` may carry it; 52 Zen-1 O-96 cells). Trigger per
     row = its measurement landing. Rows 10 and 36 move the refusal set (GATE 2), which the lever form does not hide: run_axes' refusal accounting must
     declare them, so they are not a mechanical copy.
 U3. The kit's `--memfn=no-*` denies are a different key space (already non-public by prefix); the lever rule would route them only if spelled
     `--harness=`. Trigger: the kit files a request for a test-only deny with no public caller (memfn/docs/requests.md); not before (D77).
 U4. `no-compound` / `no-min-width` / `restore=*` already ride `--harness=`; the map (~line 811) names folding them into the XAXIS family when a lever
     needs the key carried through compile (size-cap ladder, tune dial) rather than read at one site.
 U5. Rule enforcement: ROUTING-3's K37 row plus ROUTING-2's dirname check make the lever rule mechanical; trigger = the next test that adds a lever outside
     pcrec_run, or the first quiet population shrink traced to a misroute.
 U6. Bench adoption: the listing's `--harness=` cells let a consumer derive arms as emit_sweep does (ident_axes + lever_spelling); trigger = the bench repin
     (ROUTING-4), which should lift the one-lever-per-config limit when it first needs a two-lever arm.

## PROBED-AND-HELD
- Census (grep over subj-src tests/scripts/Makefile/.github/memfn/examples/studies/tools/docs + read-only pcrec-bench): ~230 executable `--harness=no-<axis>` sites in
  ~75 files classified by how they pick a binary; 0 reach the shipped binary. Routes: pcrec_run (gen_timeout.sh:235), tests/lib/pcrec_lever (resource, ucp,
  core, facts, product_emit, window_twin, b3), harness/run.sh pcrec_lever_bin (1821, 2085; HARNESS_BATCH path included), run_axes.sh (RXTFLAGS through
  run.sh; own HARNESS_BIN wrapper for the PC-4 oracle line 2428), cloud shards (cloud_axes_shard.sh -> run_axes.sh; units match INTERNAL_ARMS),
  python callers with an explicit harness path (check_lever/check_split_diff/landing_census/reqcube/rows_check/emit_sweep), the sabotage matrix (make all
  builds the pair; PCREC+PCREC_HARNESS set per lever arm; SAB_REACH rows that spell a lever name `$TREE/build/pcrec-harness` or are lever-free).
- Executable spellings of the 20 old `-fno-<axis>` flags and `-fno-req-set-lead`: none in tests/scripts/Makefile/.github/memfn/examples/tools/lib/cli/README/
  docs/spec/docs/guide (comments excepted); only studies/u3_island_twin (ROUTING-5) and historic data tables. `PCREC_NO_<demoted>` macros: no code site left
  (tools/review/out is a stale census snapshot; tests/core/flag_access_check.py quotes them as text fixtures).
- Sanitizer trees: `make asan|ubsan|san` run `make BUILD_DIR=build-X CFLAGS=<san> all`, which builds pcrec-harness from the same ALLFLAGS and libpcrec.a:
  instrumented identically; every pcrec_run site finds it as the sibling of build-X/pcrec (only run_core_tests.sh escapes, ROUTING-1).
- Non-`pcrec` basenames: lever_bin.sh returns BIN as-is for `pcrec_x`/`pcrec-asan` (shown by running the rule); no script names a renamed shipped copy
  and passes it a lever (PCREC=...pcrec-harness in the matrix prodemit arm and run_product_emit.sh is the harness itself; pcrec_trace builds carry -DPCREC_HARNESS).
- Loudness: shipped `build/pcrec --harness=no-possessify` -> `unknown option` rc 1; `pcrec-harness --harness=no-posessify` (typo) -> unknown option rc 1;
  `pcrec-harness --harness=no-revdet --harness=no-counter` rc 0; `--harness=no-possessify` on `(x)(?:a|bc)+d` rc 0. 4 compiles, minimum witness 1 byte pattern class.
- run_cand_oracle.sh strips the lever on purpose for its shipped-decline pass (population chosen by rows' witnesses, flagtri2) and runs the lever pass on the
  trace-built harness beside BIN: held. emit_sweep.py lever_spelling resolves per side from that side's `--list-axes` (old ref -> -fno-X, new -> lever): held.
- Stale-binary pair: both binaries depend on FACTS_HDRS (which contains harness_levers.def) + axes.def + internal.h + libpcrec.a (Makefile 424-441), so an edit
  to the lever table rebuilds both; plant builds use `all`.
- Reject check (run_reject_tests.sh:1042) that spells a lever through pcrec_run asserts rc 1 + message, so a misroute onto the shipped binary reads `bad`, not green.

## End
CRITIC COMPLETE
