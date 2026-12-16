# Lane flagbuild — [FLAG-DEMOTE] build, report

Lane: flagbuild (opus), branch `lane/flagbuild`, 2026-12-15. Brief: build
[FLAG-DEMOTE] per `docs/design/flag_demote_map.md` rev 2 (now rev 2.1).
Rulings file: `docs/dev/lanes/flagbuild_rulings.md` (R-1 only).

## Summary

PARTIAL DELIVERY at a clean point: **C0 and C1 are landed on the branch;
C2-C6 remain** (the brief's partial-delivery clause). C1 is the PROVING PAIR:
the whole internal-key mechanism (type, table, lever, listing, ladder/dial
writers, compound carrier, checks, identity-gate arms, sabotage rows) plus the
first two demotions, `premul-table` (bit 15 -> x0) and `alt-island` (bit 23 ->
x1). C2-C6 are now row-by-row repeats of C1's shape for 18 more keys plus the
alias drop (recipe under "Commits").

- Default artifacts: byte-identical to the parent (stop rule held).
- No abi bump. No D/K numbers taken. Sabotage ids used: S4566-S4576.
- The old public spelling `build/pcrec -fno-X` and the new lever
  `build/pcrec-harness --harness=no-X` produce byte-identical artifacts over
  the corpus (0 movers, both pair members).
- Local gates before 20:00 only; the full suite is the cloud dispatch below.

## Premise test

The map's premise: a demoted denial is reachable as a test-only lever that
produces the same artifact as the freed public flag, while default artifacts,
`rx_info.flags` and the abi stay put. Measured at C1 (parent = merge
`e331f54b0`, built in scratch):

- default artifacts byte-identical to the parent: 5 witness patterns x
  default / `--tune=-2` / `--tune=-1` / `--tune=2` (an earlier "diff" was the
  `-o` basename trap: the emitted `#include "<base>.h"`; re-run with the same
  basename in separate dirs, all identical);
- two-binary comparison (emit_sweep `--axis-arm`, new, below): parent
  `pcrec -fno-premul-table` vs tree `pcrec-harness --harness=no-premul-table`,
  and the alt-island pair; streams c-default, c-vm, emit-ir; every 3rd corpus
  pattern (8088 population); **movers=0, asymmetric=0, self-check passed**,
  both pairs. Neither lever is a no-op (each moves artifacts vs default);
- shipped `build/pcrec` refuses `-fno-premul-table`, `-fno-alt-island`,
  `--harness=no-premul-table`, `--harness=no-alt-island` (axes_registry_check
  asserts all four);
- `--list-axes` differs from the parent in exactly the 2 demoted rows
  (`PCREC_XKEY(PREMUL_TABLE) x0 --harness=no-premul-table`,
  `PCREC_XKEY(ALT_ISLAND) x1 --harness=no-alt-island`); harness listing ==
  shipped listing;
- `--tune=-2` still selects DFA_TABLE "indexed" (the dial's internal deny).

The premise holds. C1 needed none of the four declared differences (those are
possessify / length-prune / atomic-discharge / poss-ctx-follow, C2/C3).

## Map text fixes (G1-G11)

Commit C0 `351b81a65`: map rev 2.1, a "Rev 2.1: r243 text fixes" section
(G1-G11) plus the inline edits (rule 4 -> rule 3, facts.def assert form,
rule 3 reach note, 6.1 table split error-by-default vs strict-only), the arm
manifest `tests/axes/xaxis_manifest.tsv` (20 keys, n and batch per key), and
architecture register rows 3 and 15.

Deviations from the map's wording found while building (for the next map
revision, separate change per D80/design CLAUDE.md):

1. **G1, FitSets**: kept positional `flags_or` and added a TRAILING member
   `PcrecXSet xdeny_or` rather than rewriting the rows. A trailing cell shifts
   nothing, so about 16 sabotage anchors on positional `.sets` rows keep
   their text. TUNE_TABLE rows WERE rewritten fully designated
   (`.deny = PcrecDenyWrite{...}`).
2. **PcrecDenies sequencing**: C1 routes it only through DFA_SELECT (the only
   column holding a key at C1). cand_select / clskit / memfn / fact-gate
   conversions are deferred to the batch that first puts a key in their
   column (C4/C5), on G7's own logic.
3. **Set member named `xbits`**, not `bits`: flag_access_check rule 2 then
   keys on a name no other struct uses (`.bits` had many unrelated owners).
4. **Extra `PCREC_XAXIS` includers**: every axes.def includer (8, incl. three
   in axes_dump.c, cli_axis_apply, emit_dfa axis_bits, compile.c's static
   asserts) defines PCREC_XAXIS; axes.def `#error`s if one does not (S4576)
   and `#undef`s it at its tail (G4).
5. **`PcrecEmitIn.xdeny`** is the compound carrier (`part_compile` gains a
   `PcrecXSet` parameter; the walk passes `w->cx->xdeny`).

## Commits (C0..C6) with their gates

| commit | content | gates (local unless named) |
|---|---|---|
| C0 `351b81a65` | map rev 2.1, arm manifest, register rows | text only; pre-commit spec checks |
| C1 `0da9a2c3b` | mechanism + premul-table (x0) + alt-island (x1) | see below |
| C2 | revdet, counter, length-prune, view-edge (x2-x5) | NOT STARTED |
| C3 | possessify, atomic-discharge, poss-ctx-follow, poss-bref-first (x6-x9) | NOT STARTED |
| C4 | anchored-dfa, start-pinned, start-width, start-landing, rev-end-onewalk, vm-anchor-bound, end-window (x10-x16) | NOT STARTED |
| C5 | cls-fold, ctx-node, run-overlap (x17-x19); R-1 clears it | NOT STARTED |
| C6 | drop the bit-45 alias `-fno-req-set-lead`; IDENT_ARMS_PIN 50 -> 49 | NOT STARTED |

C1 gates (all green): `make -j2`, `make strict`; default artifacts identical
(above); two-binary comparison 0 movers (above);
`tests/registry/axes_registry_check.sh` 257/0;
`tests/codegen/run_prechecks.sh` 407/0 ([6b] 51 spellings = 49 `-f` + 2
levers); `tests/codegen/run_facts_checks.sh` 0 failed (facts-why 45 incl. the
2 levers); `run_tune_dial.sh`, `run_island_tests.sh`, `run_premul_table.sh`,
`run_rev_end.sh`, `run_core_tests.sh` all 0 failed; `flag_access_check` PASS 58 keys (56 public + 2 internal);
`harness_levers_check` PASS 10 rows, 8 plants; sabotage anchor check,
`cloud_population.sh`, `check_sab_reach_arms.py --selftest` green. The
mech rows and the full suite are the cloud runs below.

Recipe for C2-C6 (each batch, same as C1):
1. axes.def: the axis's `PCREC_AXIS` row -> `PCREC_XAXIS(n, NAME,
   "--harness=no-<axis>", PCREC_AXIS_DEFAULT_ON)`; lib/pcrec.h entry -> "Bit N
   is FREE" comment; `PCREC_FLAGS_KNOWN` regenerates by the check.
2. every reader `pcrec_opt_has/cx->opt...` of the bit -> `pcrec_cx_xhas(cx,
   PCREC_XKEY(NAME))`; a candidate column -> its PcrecDenies conversion
   (deviation 2); the build refuses a missed site (S4574/S4575 shape).
3. tuning.md §2.N heading `(internal key x<n>)`, §2.N¶1, §4 row removal,
   §5.4 first cell; limits/registry/cli.md mentions; `xaxis_manifest.tsv`
   landed=yes (run_axes.sh FATALs on a mismatch).
4. tests and mech rows spelling `-fno-<axis>` -> pcrec-harness + lever
   (`git grep -e '-fno-<axis>'` lists them); anchors re-aimed
   (`scripts/m6read_check_sab_anchors.py`).
5. two-binary comparison `emit_sweep.py --axis-arm <axis>`; C2/C3 carry the
   four declared differences of G6 (possessify emit-ir line, length-prune
   emit-ir line, atomic-discharge and poss-ctx-follow `.flags` lines).
6. C6: remove the `-fno-req-set-lead` arm in cli_axis_apply and the bit-45
   alias; `IDENT_ARMS_PIN = 49` in `scripts/emit_sweep.py`.

## Identity and arm manifest

- `tests/axes/xaxis_manifest.tsv`: x0, x1 landed=yes; x2-x19 landed=no.
- `tests/axes/run_axes.sh` derives the lever arms from axes.def's
  `PCREC_XAXIS` rows (`$CC -E -P`) and FATALs unless rows == manifest
  landed=yes == tuning.md "(internal key x<n>)" headings; the PC-4 oracle
  wrapper runs pcrec-harness `--harness=no-premul-table`.
- `scripts/emit_sweep.py`: new `--axis-arm AXIS` (each SIDE resolves its own
  spelling from its own `--list-axes`: `--harness=no-AXIS` on its
  pcrec-harness, or `-fno-AXIS` on its pcrec for a ref older than the
  demotion; neither is a hard error); `ident_arms` adds one
  `axis--harness=no-<axis>` arm per demoted axis; **`IDENT_ARMS_PIN = 50`**
  (public + lever arms; 48 + 2 at C1; exits on any other count).

## Bench inbox item draft

Verbatim from map §4.2 (main files it; one-file `[inbox]` commit). Note for
main: send it at the commit that completes C5 (or C6), not at C1, since the
list names all 20; or trim the list to the landed batches.

> I-nn (pcrec to bench): [FLAG-DEMOTE] (D195, owner 2026-11-12). From pin P (the
> first main commit after the demotion lands; we will tell you the sha), 20
> deny flags stop being public options and become test-only levers of the
> second binary `build/pcrec-harness` (built by `make`, same libpcrec, same
> generated code). `-fno-X` -> `--harness=no-X` for X in possessify, revdet,
> counter, length-prune, atomic-discharge, premul-table, anchored-dfa,
> start-pinned, alt-island, cls-fold, vm-anchor-bound, end-window, ctx-node,
> view-edge, run-overlap, poss-ctx-follow, poss-bref-first, start-width,
> start-landing, rev-end-onewalk. `-fno-req-set-lead` is removed (use
> `--memfn=no-pres-set-lead`, byte-identical today). Default artifacts are
> byte-identical across P and the abi number does NOT move, so no abi threshold
> can find P. We suggest an OPEN-ENDED rule instead of extending
> `HARNESS_LEVER_PINS` by hand: at each pin, read that pin's own `--list-axes`
> `cli_flag` cell for the axis (it names `-fno-X` before P and
> `--harness=no-X` from P) and pick the binary by the cell's family. The LOCAL
> tier (`compiler = pcrec`, `$PCREC_LOCAL_FLAGS`) cannot express a demoted deny
> from P; it needs a local `pcrec-harness` path. Two-deny testees: none today
> (0 of 64 configs; 3 deny one), so the one-`--harness=`-per-testee rule binds
> nothing yet. What moves on your side: `DENY_FLAGS` (12 entries) and their
> testee_id words (both the deny word and the harness token feed the id: keep
> the WORDS stable), `configs.toml` `:661,:726,:732`, about 81 selfcheck.py
> lines, the `HARNESS_LEVER_PINS` refusal text ("retired" is wrong for these),
> and 26 rows of the `list_axes.tsv` archive at the first new pin (`deny_bit`
> reads `x<n>` for the 20). Please reply either way: when you can take the
> adapter change, and whether you want the harness binary path exposed by
> pin.sh.

For main to commit (not committed by the lane):

- **D195 addendum line**: "D195 addendum (2026-12-15, [FLAG-DEMOTE] C1,
  lane flagbuild): a demoted denial is an INTERNAL KEY (`PcrecXKey`, the
  address of an axes.def `PCREC_XAXIS` row; `PcrecXSet` sets), reachable only
  as a pcrec-harness lever `--harness=no-<axis>`; its old bit is FREE and
  ignored at intake (tuning.md §4¶1b). Not an abi event and not a stamp event:
  default artifacts and `rx_info.flags` do not move (retracts the
  Consequences' 'abi event where the kept-flag set changes', r241 F15)."
- **plan row [FLAG-DEMOTE] text**: "STATE:started; C0+C1 landed on
  lane/flagbuild 0da9a2c3b (mechanism + premul-table x0 + alt-island x1; 0 default
  bytes moved; two-binary 0 movers); C2-C6 remain (18 keys + alias drop,
  recipe in docs/dev/lanes/flagbuild_report.md); free-bit count after C1: 6
  (bits 15, 23 freed)."

## Spec and registry hunks

In C1 (D80, same commit as the contract change; spec prose spelling-free, the
lever fence `run_lever_fence.sh` finds no `--harness=` in docs/spec):

- `docs/spec/tuning.md`: TOC; §1¶9; §2¶4 table rows 2.13/2.20; headings
  `### 2.13 premul-table (internal key x0)`, `### 2.20 alt-island (internal
  key x1)`; §2.13¶1, §2.20¶1 (internal key, test-only lever of
  pcrec-harness, never in `rx_info.flags`); §4 rows for bits 15/23 removed;
  new `[4¶1b]` (an internal key has no flags bit; a bit position with no
  header key is FREE and ignored at intake); §5.4 first cells.
- `docs/spec/limits.md`: the drop-islands rung's cell and §8.5¶1b name the
  alt-island test-only lever (§2.20), not `-fno-alt-island`.
- `docs/spec/match_api.md` §6¶16: F18 sentence (an undefined bit is ignored
  at intake and never appears in `flags`).
- `docs/spec/registry.md` §6: the `cli_flag` row's "a test-only lever is never
  listed" sentence REPLACED per F14 (A): a row whose denial is an internal key
  lists that key's pcrec-harness lever (a spelling build/pcrec refuses, its
  own prefix marking it test-only); the `|` convention gains the internal
  unit (`PCREC_XKEY(NAME)` / `x<n>` / lever, public bits first).
- `docs/spec/CLAUDE.md`: §5.4 first-cell key renamed.
- `lib/pcrec.h`: bits 15 and 23 FREE comments; `PCREC_BIT` uses 60.
- cli.md: no hunk needed at C1 (it lists no per-axis spelling).

## Cloud runs

Dispatched as the lane's last acts on the branch tip (the commit carrying
this report; its code tree is C1 `0da9a2c3b`'s, the report commit adds only
this file and its history index line). Verdicts reach main (CLOUD-DONE per
kind); the lane does not wait.

- Full suite: `scripts/cloudrun --suite --owner main --name flagbuild --ref
  <tip>`: branches `cloud/main/{test,axes,ubsan,asan,mech,recidentity}/flagbuild`.
- Named rows: `scripts/cloudrun --owner main --kind mechrows --name
  flagbuild-rows --ref <tip> --rows` the 11 new rows S4566-S4576 and the 15
  re-aimed rows (S249 S250 S251 S252 S634 S1116 S1880 S1881 S1894 S3654
  S3820 S4172 S4231 S4251 S4230): the fast per-row figure, including the
  three rows declared with an empty expectation.
- Proof of push: `git ls-remote origin 'refs/heads/cloud/main/*/flagbuild*'`
  run after dispatch, 7 refs at `c4db620646566fd56f08cac589066986c2140038`:
  `cloud/main/{asan,axes,mech,recidentity,test,ubsan}/flagbuild` and
  `cloud/main/mechrows/flagbuild-rows.rows.S4566_..._S4230`. (This line's
  commit is report-only; the runs' commit `c4db62064` has the same code.)
- Helper (sonnet) local results, relayed by main: run_tune_dial 113/0,
  run_premul_table 16/0, run_rev_end 35/0, run_island_tests 45/0,
  run_fallback_table 185/0, run_form_census 1/0, uprops Lu utf8 53/0,
  cloud_axes_check 20 shards/129 jobs. NOT run locally:
  run_recursion_identity (hit its 300 s limit, no failure seen),
  run_product_emit, run_registry_tests, run_codegen_tests: the cloud
  `test`/`axes` kinds cover them. Mech trees need build/pcrec-harness beside
  build/pcrec (`make` builds both).

## STATE AT HANDOFF

- Branch `lane/flagbuild` tip = the report commit (code = C1); C0 `351b81a65`, C1 `0da9a2c3b`.
  C2-C6 NOT STARTED (partial delivery at a clean, green point).
- Last ruling applied: **R-1** (C5 clear to land; not yet reached).
OWED: none (the lane waits on nothing). Cloud verdicts go to main: the full suite on `c4db62064` incl.
  mech over the new rows S4566-S4576 (S4569/S4570/S4571 declared with an
  EMPTY expectation: their figure comes from that run; S4574-S4576
  BUILD-REFUSED, each verified refused by `gcc -fsyntax-only`, the
  S4576 control file compiling clean) and the 15 re-aimed rows (S249-S252,
  S634, S1116, S1880, S1881, S1894, S3654, S3820, S4172, S4231, S4251).
- Not committed by the lane: D195 addendum, plan row text (above).
