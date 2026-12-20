# Lane flagtri2 — [FLAG-DEMOTE] cloud reds on flagtri's tip, triaged and re-dispatched

Lane flagtri2 (opus), branch `lane/flagtri2` from lane/flagtri's tip
aceffdee4, 2026-12-16. Brief: triage the cloud suite's reds at aceffdee4
(refs `cloud/main/*/flagtri*`), fix each at its class, re-dispatch.
Scratch: `$PCREC_TMPDIR/scratch/flagtri2/` (`$S` below).
Rulings file: R-1 and R-2 arrived mid-lane; both are applied (below).

## Summary

The 9 red jobs come from 5 defect classes. Every one is a test-side instrument
or a public-header comment that the demotion's batches C4 and C5 changed and
that no local gate ran before the cloud. None is an answer change. No `src/`
file changed, and no default artifact byte moved.

The 5 classes:

- **A. A struct grew a field.** C5 added `xdeny` to `PcrecLookRow`. Two
  test-local positional rows did not get the cell, and `unit_build` compiles
  with `-Wextra -Werror`.
  - Red jobs: test shards 4/18 (test-core), 11/18 (test-resource), 17/18
    (test-alloc), and ubsan 4/4.
- **B. A lever passed outside the lever rule.** A `--harness=` key reached a
  binary that refuses it.
  - Red jobs: shard 8/18 (test-endmark gates), 5/18 (test-codegen
    `[facts-look]`), and 9/18 (test-anchored-match §6).
  - This is flagtri's class 5, which reached further than flagtri's census of
    reference builds.
- **C. A test-only lever named on the public surface.** C5's spelling rewrite
  put two `--harness=no-…` mentions into `lib/pcrec.h` comments.
  - Red job: shard 3/18 (test-compound, the G7 fence (c)).
- **D. An instrument read source text by the old row form.** C4 wrote three
  `cand_rows[]` rows as designated `.c = { .name = "…"`, and the row reader's
  positional regex missed them.
  - Red job: shard 12/18 (`[cand-oracle-coverage]`).
- **E. A check chose its population by option spelling.** The D195 deny keys
  are spelled like a routing lever. A deny witness therefore entered the "a
  harness-only row is never shipped" population, although lever-free
  witnesses reach that row too.
  - Red job: shard 12/18 (`[cand-oracle-shipped]`).
  - R-2 asked whether this means harness-only behaviour is leaking into
    shipped artifacts. It does not. Proof: 66 shipped compiles of the
    cand-oracle population are byte-identical at the pre-demotion base
    39349f6ef and at the tip, with identical `CANDROW` sets. On `\s+$`, the
    base default build already reaches `verify-at`.

**Why the local checks missed them.** flagtri's local gates were `make strict`,
`run_fallback_table.sh`, `run_rev_end.sh`, `axes_registry_check.sh` and the
sabotage-row checks (flagtri_report.md, "Cloud runs"). None of them builds or
runs these:
- `product_check.c`: test-core, via `tests/core/run_core_tests.sh`'s
  `unit_build`;
- `alloc_check.c`: test-alloc, and test-resource's F6(b);
- run_b3_checks.sh: test-endmark;
- run_facts_checks.sh: test-codegen;
- run_anchored_match.sh: test-anchored-match;
- the lever fence: test-compound;
- run_cand_oracle.sh: test-cand-oracle.

`make strict` compiles only `src/`, `cli/`, `analyze/` and kit sources, never
`tests/*.c`. flagbuild2 wrote C3–C6 inside the 20:00–01:00 hold with no
`make test` (flagbuild2_report.md), so this cloud run was the first full suite
over C4 and C5.

Commits on lane/flagtri2:
- 5d477c3a2: A, the `xdeny` cell;
- bd2ead982: B, b3 gates;
- 7eb85b74f: C, lib/pcrec.h;
- 7c8771046: D and E, run_cand_oracle.sh;
- 3c7c4e5af: B, facts rget and the anchored K53 builds;
- ff6fc5aee: B, R-1's one routing helper for the Python callers;
- then this report.

## Red table

All rows are from the cloud runs at aceffdee4: test 49717305916 and ubsan
49717470068. In the class column, A to E are the classes in the Summary. The
fix commits are listed in the Summary.

| run / shard | check | class: cause | fix | proof |
|---|---|---|---|---|
| test 4/18 | test-core: `FAILED TO BUILD product_check.c` | A: `product_check.c:585` `chk_row` has no `xdeny` cell; `-Werror=missing-field-initializers` | `0, NULL` | `make test-core` RC=0; product_check 896/0, collide 872/0 |
| test 11/18 | test-resource: `[F6(b)] FAILED TO BUILD alloc_check.c` | A: `alloc_check.c:1285` `w8_chk_row`, same defect | `0, NULL` | `make test-resource` 48/0, RC=0, F6(b) PASS |
| test 17/18 | test-alloc: `alloc: FAILED TO BUILD alloc_check.c` | A, the same file | the same fix | the census below compiles it clean. test-alloc was not run locally (its build is test-resource's F6(b), green) |
| ubsan 4/4 | `core: FAILED TO BUILD product_check.c` | A, the same site | the same fix | as for test 4/18 |
| test 8/18 | test-endmark: `[gates]` 266 `does not compile`, populations 0 | B: the gates' embedded Python ran `[pcrec, …, '--harness=no-rev-end-onewalk']` (C4 rewrote `-fno-rev-end-onewalk`) on the shipped binary | every gates compile execs through `tests/lib/pcrec_lever` | `make test-endmark` 46/0; gates g1=41 g2=24 g3=42 g4=223 exempt=2 |
| test 5/18 | test-codegen: `[facts-look]` `restore=--harness=no-ctx-node … [REFUSED]` | B: `rget` in run_facts_checks.sh execs `"$1"`, and C5 rewrote one `p` cell's flag to `--harness=no-ctx-node` | `rget` execs through `tests/lib/pcrec_lever` | `run_facts_checks.sh` 18/0; `[facts-look]` 121 cells PASS |
| test 9/18 | test-anchored-match §6a–6c: `unknown option '--harness=no-start-width'` | B: §6's K53 reference compilers (`pcrec_k53hi`/`lo`, cap `-D` builds) lack `-DPCREC_HARNESS`; C4 put `K53_DENY`'s keys on them | `-DPCREC_HARNESS` in `k53_build_ref`, with the rule in a comment | `run_anchored_match.sh` 24/0 (§6a–6d PASS) |
| test 3/18 | test-compound: `G7 lever fence (c)` | C: `lib/pcrec.h` lines 424 and 848 named `--harness=no-cls-fold` and `--harness=no-ctx-node` (C5's spelling rewrite of `-fno-…` in prose) | the prose says what the lever does, not its spelling. Comment-only; the line count is kept | `make test-compound` PASS; G7 (3 checks, 7 controls) |
| test 12/18 | test-cand-oracle: `[cand-oracle-coverage] witnesses naming no row: end-minus-width landing pinned` | D: the row-identity reader's regex `\.c = \{ "…"` missed C4's designated rows | the regex also accepts `\.c = \{ \.name = "…"`. The header comment names both forms | 56 row identities (was 53); every witness names a row; 164/0 |
| test 12/18 | test-cand-oracle: `[cand-oracle-shipped] the SHIPPED compiler reaches harness-only row 'verify-at' on \s+$` | E: the population was "a witness whose flags carry `--harness=`". C4 turned the public `verify-at -fno-rev-end-onewalk \s+$` into `--harness=…`, but `verify-at` has lever-free witnesses (`- (?:\s+\|x\s*?)$`, `--memfn=no-window-search a`), so it is a shipped row | the population is now the harness-only ROWS (a row whose every witness carries `--harness=`), never the spelling | tip: `UNREACHED` (no harness-only row exists, as the check's own D172 S3 note says). Planted control (verify-at's lever-free witnesses deleted): FAIL `reaches harness-only row 'verify-at' on \s+$`. R-2's proof: see "Class and siblings" E |

Unread at dispatch, superseded by the re-dispatch at the new tip (see Cloud
runs):
- axes 49717386787: 20 shards in progress, none failed;
- asan 49717545866 and mech 49717622933: queued;
- recidentity 49717703231: in progress;
- mechrows flagtri-rows1/2 (49717781726, 49717871211): partly run, none
  failed.

A dynamic cross-check over all 30 completed job logs: the shipped refusal
`unknown option '--harness=` appears only in shards 5/18 and 9/18, and both
are fixed above.

## Class and siblings

**A. A positional initializer outside `src/` of a struct the demotion grew.**
- House rule: `tests/lib/unit_cc.sh`'s warning policy is `-Werror`
  unconditionally. `internal.h`'s comment "Last, so positional rows keep their
  cells" holds for the default build only.
- Sibling census by grep: there are 9 grown structs (`PcrecLookRow`,
  `PcrecHarnessOptions`, `PcrecEmitIn`, `PcrecAxisCand`, `PcrecCandListRow`,
  `PfWhy`, `Ctx`, `PcrecDenies`, `PcrecDenyWrite`). Their initializers under
  tests/, examples/, analyze/, tools/, memfn/ and cli/ number 9: the 2
  positional ones fixed here, and 7 designated, which cannot trip.
- Differential census: all 236 tracked C files under tests/, examples/,
  analyze/, tools/, memfn/, cli/ and shared/ were compiled with `unit_build`'s
  flags (`-O1 -std=gnu11 -Wall -Wextra -Werror -fsyntax-only`), at the base
  39349f6ef and at the tip.
  - aceffdee4: 2 regressions (these two files).
  - After the fix: 0 regressions.
  - Files that fail at both revisions for include reasons (generated
    headers) are masked, but none of them initializes a grown struct.
  - Script: `$S/census.sh`.
- Recommendation for main (not done here: it is a `src/` comment and owes an
  emit_sweep): reword `internal.h`'s "Last, so positional rows keep their
  cells" to name the positional rows outside `src/` that must carry the cell.

**B. A lever handed to a binary that is not the lever rule's.** House rule:
D195 and `tests/lib/lever_bin.sh`. R-1's census, by the lever's USE:
- There are 150 tracked non-.md files under tests/, scripts/, memfn/,
  examples/, tools/, analyze/ and the Makefile that contain `--harness=`.
  - 44 contain it in comments only.
  - 28 route through the rule (`pcrec_run`, `pcrec_lever`, `lever_bin`,
    `gen_run`).
  - 44 run the harness binary by name (`pcrec-harness`, `$HBIN`, `$HARNESS`,
    `PCREC_HARNESS`).
  - 19 do both.
  - 15 have neither. Each was read: they are docstrings, `SAB_DESC` text,
    cloud plan tables, or data read by a routed reader
    (`cand_oracle_witnesses.tsv` → `$HBIN`, `memfn/rows.tsv` → rows_check.py,
    `measured_axes.tsv` → run_axes.sh). span_pins.py runs its own harness
    binary.
- Inside the routed files, every direct exec of a compiler variable with
  variable arguments was listed and read (8 sites). Only `rget` received a
  lever, and it is fixed.
- Reference compilers built from `cli/main.c`: 22 build sites in 18 files. A
  lever reaches four of them:
  - fallback table `trplain`/`trlowboth` and `run_rev_end.sh`'s REF (flagtri,
    already `-DPCREC_HARNESS`);
  - `run_anchored_match.sh`'s K53 pair (fixed here).
  - The rest receive no `--harness=`, or are already harness builds:
    run_wordctx_identity, run_resource_tests, run_simd_floor.
- **R-1, "one routing helper".** Every exec site that can carry a lever now
  goes through the ONE rule, `tests/lib/lever_bin.sh`:
  - shell, by `pcrec_run` or `pcrec_lever_bin`;
  - shell under a watchdog, and every Python caller, by its exec form
    `tests/lib/pcrec_lever`.
  - The two hand copies of the rule in Python are gone: runcmp_check.py,
    whose copy also ignored `$PCREC_HARNESS` and the basename test, and
    window_twin.py.
  - Proof: runcmp_check.py 105/0, run_window_twin.sh 0 failures, b3 46/0.
- **The residual is reference builds.** A binary not named `pcrec` has no
  sibling to reroute to, so its build must define `PCREC_HARNESS`. That is 4
  sites today, each with a comment naming the rule.
  - The fully general form would be one `tests/lib` reference-build helper
    that always defines it (22 sites).
  - I did not build it in a triage lane. It is a refactor of passing scripts,
    and `pcrec-simplification-is-a-benefit` makes it a fair candidate.
  - Question for main: add a plan row for it?

**C. A test-only lever on the public surface.** House rule: the G7 fence,
`tests/compound/run_lever_fence.sh` (c).
- The fence's own scan is the complete census: docs/guide, README*,
  examples, lib, and docs/spec unmarked. Before the fix it found 2 mentions,
  after it 0.
- `build/pcrec --help` names no `--harness=` (checked). cli/ is outside the
  fence by design.

**D. An instrument reading a C table's source text.**
- C4 and C5 wrote 4 rows designated: the 3 `cand_rows[]` rows and the DFA
  form row `premultiplied`.
- Readers of the `.c = {` text: 1, run_cand_oracle.sh (fixed).
- The 9 sabotage rows that quote `.c = { "…"` lines (S473, S594, S598, S600,
  S738, S741, S770, S771) name rows that were not rewritten. Their anchors are
  `m6read_check_sab_anchors.py`'s job, and flagtri ran it green.

**E. A check whose population is an option's spelling.**
- Sites that classify by `--harness=`, from a grep: 9. Eight of them choose
  the BINARY, which is correct under D195:
  - lever_bin.sh;
  - run_cand_oracle's witness loop;
  - rows_check.py;
  - site_census.py ("harness" vs "shipped" arm: the binary);
  - span_pins.py (strips harness flags for its own lever arm);
  - emit_sweep.py;
  - b3;
  - window_twin.
- One chose a CLAIM: `[cand-oracle-shipped]`. It is fixed to read the rows'
  witnesses.
- R-2's leak hypothesis is refuted by a direct comparison (`$S/r2cmp.py`).
  - Method: for each of the 93 witness lines, the pre-demotion line and the
    tip line are paired. Every `--harness=` option, and its base `-fno-<key>`
    spelling, is stripped, which leaves the SHIPPED compile.
  - Result: 66 distinct compiles, base shipped vs tip shipped, `-o -`. 66
    artifacts are byte-identical, with 66 identical `CANDROW` sets (base
    trace build vs tip trace build).
  - `\s+$` reaches `nomatch, prio-const, report, verify-at, rev-end,
    presence-none, reverse-pass` at both revisions.
  - The full-corpus default identity is the owed `150-main-flagtri-sweeps` job
    (flagtri's report).

No allowlist row was added. No `src/` file changed. `lib/pcrec.h` changed
comment text only, with the same line count; the tip build used in the
comparison above includes it.

## Cloud runs

Before dispatch, every failed job of every run at aceffdee4 is in the Red
table. The unread and still-running runs are listed under it.

Dispatched as this lane's last act, at the report tip:
`scripts/cloudrun --suite --owner main --name flagtri2 --ref <tip>`
(dry run first). No mechrows run: no sabotage row was added or re-aimed.
flagtri's `flagtri-rows1`/`rows2` mechrows at aceffdee4 are still queued and
cover the same rows. The `git ls-remote` proof is in the handback message,
because the ref includes this report.

Local gates run at the code tip ff6fc5aee:
- make test-core, test-resource, test-endmark, test-compound: each RC=0;
- run_facts_checks.sh 18/0;
- run_anchored_match.sh 24/0;
- run_cand_oracle.sh 164/0, plus the planted control;
- run_lever_fence.sh: (c) ok;
- runcmp_check.py 105/0;
- run_window_twin.sh 0 failures;
- the C census: 0 regressions.
- `make strict` runs in the pre-push hook at dispatch.

## STATE AT HANDOFF

STATE: delivered. All 9 red jobs are triaged into 5 classes, fixed at their
class, and proved locally. The last ruling applied is **R-2** (R-1 also
applied):
- R-1: the census by use, and one routing helper for exec sites.
- R-2: shipped identity on the cand-oracle population, which refutes the
  leak.

No ANSWER change. No default artifact byte moved: the R-2 comparison above is
the proof on that population, and the full-corpus default identity is owed by
`150-main-flagtri-sweeps`.

OWED: none by this lane. The manager reads:
- the flagtri2 suite's cloud verdicts:
  `gh run list --branch cloud/main/<kind>/flagtri2`;
- the aceffdee4 runs still pending (axes, asan, mech, recidentity, and the
  flagtri-rows1/2 mechrows);
- `150-main-flagtri-sweeps`.

Question for main: should a plan row be added for one `tests/lib`
reference-compiler build helper that always defines `PCREC_HARNESS` (22 build
sites)? Reply either way.
