# r64u3fix — review r424's fixes to R-64 unit U3, and the timing job made runnable

Lane r64u3fix (opus), 2026-12-30, branch `lane/memfn-r64u3` (from 405223737). The brief: apply review r424's FIX-NOW and DOC dispositions as the kit manager ruled them (the review's RULINGS section; the lane rulings R-1..R-8), make the timing job `300-kit-u3time` runnable end to end, and prove it with a 2-row smoke.

## Summary

- **Every r424 FIX-NOW and DOC item is applied.** The table under "Dispositions applied" lists them with the commit that carries each. The PLAN items (C18-4, EMIT-3, EMIT-5) and the NOTED item (CHECKS-4) are recorded for the manager, and none of them is built.
  - CHECKS-4's wording was corrected under R-8: walk_vector.md's S5660 row is now PLAN, a later small kit unit.
- **The timing job runs end to end.**
  - `u3time_job.sh --smoke`, wrapped by `tests/memfn/timing/run_u3time_smoke.sh`, is the job's standing selftest: bundle -> census -> run -> ana on 2 rows of the checkout.
  - On this Mac it ran at armv8-a under gcc-16 and clang, and also built the x86 bundle and census under `clang -target x86_64-apple-macos`. It PASSes and prints its VERDICT line.
  - The 2-row figures mean nothing as timing: 5 rounds of 1 sample.
- **The judged yardstick is main's (R-8):** `-fmemfn-simd=T --memfn=no-walk-vector`, which is T without the rows.
  - Main's condition (a): OFF is timed and the gain is stated against it.
  - Main's condition (b): every pattern slower at T than with SIMD off is listed by name in `slower_than_off.tsv`. That list judges the option and never changes a row's verdict.
  - The rule stays **STATUS: DRAFT**. R-6's settled choices are written in as settled, with no "*Recommend*". Choice 4 stays OPEN with both readings, as the `U3T_Q16=judge|report` switch.
- **Twelve new sabotage rows, S5975-S5986 (R-8's ids).** Nine are DETECTED on the Mac; S5984-S5986's mech run is OWED, because the Mac batch was killed twice from outside the lane. The rows:
  - one per CHECKS-2 arm a-i;
  - j split into S5984 and S5985;
  - the C18-3 order clause, S5986.
  - They add one mech arm (`memfnrows`) and one in-script control in `simd_floor_check.py` ("the pair deleted"). An in-script control was also added in `rows_check.py` (the GRANT_OPEN hold's).
- **No default byte moved and no answer differs:**
  - ON identity: 0 movers in 16 cells against the U3 tip;
  - the deny arms: byte-identical to refabi;
  - emit_sweep against refabi: 0 movers;
  - G2-WV: 0 mismatches, with the rendered-writer floors at all three targets (Rosetta for x86).

## Dispositions applied

Every r424 id is listed, with its ruled disposition and the artifact or commit that carries it. The commits are on `lane/memfn-r64u3`:
- be1695ccb: EMIT, C18, ANSWERS, CHECKS-1/-3 and docs;
- 0479b535e: the timing tools and rule;
- 5f08244c5: R-8;
- f3584b24e: the CHECKS-2 rows.

| id | disposition | what was done | artifact / commit |
|---|---|---|---|
| MEASURE-1 | FIX-NOW | The bundle copies `o/<id>.h` beside FUNC's `f/<id>.c`, so the FUNC arm builds. Per-text counts are printed. | `u3time_bundle.py`; 0479b535e |
| MEASURE-2 | FIX-NOW (R-7; main's words in R-8) | The yardstick Y is `-fmemfn-simd=T --memfn=no-walk-vector`, written to `y-<T>/` and JUDGED. OFF and FUNC are reported. Y2 is the null. The census adds `y_moved` (OFF vs Y, the pragma's own move) and `vec_y`. R-8 (a) adds a "gain vs OFF (stated, never judged)" line. R-8 (b) adds `slower_than_off.tsv`. | bundle, census, run (5 arms), ana, rule "Programs"; 0479b535e, 5f08244c5 |
| MEASURE-3 | FIX-NOW | VOID's scope (per cell, ratio texts) and precedence (a fail in a cell whose null holds is DELETE, over VOID) are written in the rule as the code does them. Short texts never void. | rule "One figure and the null"; ana `judge` |
| MEASURE-4 | FIX-NOW (R-7) | The `+w16` short calls are a REPORTED group beside w16. The windows' conjunction table is in the rule, and the tool is `u3time_ana.py --conjoin`. | rule "Verdict"; ana; selftest |
| MEASURE-5 | FIX-NOW | Completeness is read from the census movers × `texts.tsv` × the 5 arms × ROUNDS. NONE is the verdict for a verdict box with no judged mover, and the expect line admits no NONE. A BAD program no longer ends the job: ana runs and reads VOID. | ana, job, run.sh; selftest cases missing-text, missing-mover, empty |
| MEASURE-6 | FIX-NOW (R-7) | pcrec-bench rows are a REPORTED group and are never judged. EST 25200 / CAP 36000 come from the 5-arm arithmetic and are marked as re-derived on the Linux box at the first run. | job header, rule; ana selftest `bench` |
| MEASURE-7 | DOC | Classes corrected to the generator (eq3/eq4/eq6; no 1-2 member class; band 1 empty). G2a: "the freeze does not tighten it". The settled choices are written without "*Recommend*". The w16 window is judged at x86-64 (158 rows); at v3, `w32+w16` 158, `w32` 45, none 1. | rule "Population", "The choices"; 0479b535e |
| MEASURE-8 | FIX-NOW (R-7) | `U3T_Q16=judge|report` (default report), printed on verdict.txt's first line. Both arms are in the selftest. | ana, job |
| EMIT-1 | FIX-NOW | Each shared writer publishes its op list (`kit_eqor_ops`, `vs_nib_ops`, `vs_tbl_ops`). The walk fetches the shared list, then its own reductions (`kit_level_ops`), with no copies. | memfn/src/{kit.h,levels.c,vany.c,window_vform.c,window_find.c,window.h}; be1695ccb |
| EMIT-2 | FIX-NOW (ruled with EMIT-1) | One kit head writer, `kit_fn_head`, shared by vany_head, kit_kern_text and wf_fn_head. Two named siblings are left alone and recorded: ofsskip's `fn_head` (FUNC's, table parameters) and window_vform's `vs_head` (an `int` return). | be1695ccb |
| EMIT-3 | PLAN | Not built. Trigger: an eighth composed text, or a text over 256 bytes. | for the manager |
| EMIT-4 | FIX-NOW in the rule | Size column: the median of ON-Y bytes and its ratio on every group line, from the census's `size_off/size_y/size_on`. | rule, census, ana |
| EMIT-5 | PLAN | Not built. Trigger: a w32 verdict that loses where w16 ranges win on the same class. | for the manager |
| ANSWERS-1 | FIX-NOW | G2-WV classifies the RENDERED ON body by its signature op (SIG_OPS) and requires it to equal the prediction. The floors count the rendered writers. | memfn/tests/run_g2_wv.py; be1695ccb; evidence g2wv_rosetta.log |
| ANSWERS-2 | DOC | An erratum in walk_vector.md: no reachable d<0 site. The trigger (a lookbehind-led window plan, `off[stop_ix] < 0`) adds G2-WV's d<0 family. | walk_vector.md; be1695ccb |
| C18-1 | FIX-NOW | match_api.md §6¶17 now reads "It is `122`". | be1695ccb |
| C18-2 | FIX-NOW | The simd_floor_check docstring's EXCLUSIVITY, (b) and (c) sentences are amended for walk sites. | be1695ccb |
| C18-3 | FIX-NOW | `walk_pairs` is positional: the pair stands after the end of its selector's match. Control "the pair ahead of bracket A". Row S5986. | simd_floor_check.py; be1695ccb, f3584b24e |
| C18-4 | PLAN | Not built (brace-depth bodies). Trigger: the next change to `routing_shape.bodies()` or a kit writer that emits a nested block. | for the manager |
| C18-5 | FIX-NOW | Adjacency is tested on the diff's records (two consecutive `+` records), not artifact-wide. | be1695ccb |
| C18-6 | FIX-NOW | Leg (b) pairs each deletion with its own inserted record, one to one (`insleft`). S5897 is re-aimed. | be1695ccb |
| C18-7 | DOC | The ¶8 -> ¶9 notes are in abi_changelog.md and walk_vector.md. | be1695ccb |
| C18-8 | DOC | (a) ¶15's parenthetical now says the pair is the kit's text. (b) The three registry rows state Inert / "`walk-vector` still denies every level" / Answer-identical. | match_api.md, registry.md; be1695ccb |
| CHECKS-1 | FIX-NOW | S3004's comment is corrected (`kit_kern_level` has one caller, vany_level). The walk's own include report is S5975. | be1695ccb, f3584b24e |
| CHECKS-2 | FIX-NOW (R-7, ids R-8) | S5975-S5986, one row per arm a-i, j split, plus C18-3. See "New sabotage rows". | f3584b24e |
| CHECKS-3 | FIX-NOW | S5892's REACH discriminates: EXTRA-PAIR / ONE-PAIR / NO-PAIR. The clean tree prints ONE-PAIR and the old plant binary EXTRA-PAIR. | be1695ccb |
| CHECKS-4 | NOTED (R-8: correct it now) | walk_vector.md's S5660 row says PLAN, a later small kit unit. It no longer says that a fixture or runner exists. | 5f08244c5 |

## The timing job smoke

- **Command:** `U3T_OUT=/var/tmp/pcrec-claude/scratch/r64u3fix/smoke bash tests/memfn/timing/run_u3time_smoke.sh`, bounded by `$TIMEOUT_BIN` 2400 s (K37). TT-9: `tests/lib/san_excluded.txt` NOT-A-SUITE.
- **What it runs, on this checkout:**
  - the build and the trace build;
  - the two rows u0001 (eq3, one) and u0391 (named);
  - the bundle at armv8-a: 2 rows, texted 2, yardstick_bad 0;
  - the census under gcc-16.2.0 and clang-21 at -O2: 2 movers per cell, y_moved 0;
  - the run: 100 programs, 0 bad;
  - ana with U3T_Q16=judge.
  - On the Mac it also builds the x86 bundle (x86-64: `walk-vector@w16` ×2; x86-64-v3: `walk-vector@w32+w16` ×2) and the census under `clang -target x86_64-apple-macos`: 2 movers per cell. At v3, y_moved 2, which is the pragma's own move that MEASURE-2 names.
- **Its VERDICT line:**

      u3time smoke: PASS bundle -> census -> run -> ana + x86 bundle and census (clang -target x86_64-apple-macos) (figures mean nothing: 5 rounds, 1 sample)
      VERDICT w32=- w16=- q16=DELETE | slower cells 13: .../slower.tsv | slower than OFF 13: .../slower_than_off.tsv

  q16 reads DELETE on figures that mean nothing (two rows, one sample). The smoke judges that the path reaches a verdict, not the verdict itself.
- **Evidence:** `r64u3fix_evidence/smoke/`, holding the log, verdict.txt, both census TSVs, slower_than_off.tsv and the ana selftest (27 of 27).
- **Dry run:** `--dry-run --draft-ok` prints 204 rows and 142,800 programs (~428 min at 0.18 s) for one target. Plain `--dry-run` refuses the DRAFT rule, as designed.

## New sabotage rows

All twelve are committed with R-8's ids. Each row's REACH prints its expect on the clean build, checked by hand on that build. The kit rows' REACH names the emitted text that the plant removes or reverses. The check-script rows (S5983-S5986, like S5896) name the site that their control plants.
- **Builds:** every C plant builds warning-clean under `gcc-16 -Wall -Wextra -Werror -Wshadow`. The x86-only plants (S5976-S5978) also build under `clang -target x86_64-apple-darwin -Werror`. The python plants compile.
- **The mech batch:** S5975-S5986 plus the re-aimed S5669, S5892 and S5897, run under the Mac file lock with `G2WV_ROSETTA=1`, so that the x86 rows are judged by hand here too. Batch 1 (`mech/mech_batch1.log`, 09:15) died during S5982, between 11:45 and 12:07, with no COMPLETE line. Batch 2 (`mech/mech_batch2.log`, 12:19, rows S5982-S5986) died during S5984, between 12:24 and 12:33. Both times the lane's lock file was overwritten or deleted, and r67u1 took the lock at 12:07 and 12:36. The manager was told each time (slug mac-lock-overwritten). The REACH was also checked on each kit row's PLANT binary (`mech/reach_plant*.log`).

| id | arm | plant | net | batch result |
|---|---|---|---|---|
| S5975 | (a) | the walk's `kit_level_block` reports into a local, not `art->includes` | g2wv (ON compile) | **DETECTED** (g2wv 983 fail; plant REACH NO-WALK-INCLUDE) |
| S5976 | (b) | the EQ-OR membership has k-1 members | g2wv x86 (Rosetta; witness judged by cloud mechrows) | **DETECTED** (g2wv 2 fail, the Rosetta x86 legs; plant REACH NO-EQOR-THIRD) |
| S5977 | (c) | the w16 range lane test `MINU(t,q)==q` | g2wv x86-64 (same) | **DETECTED** (g2wv 2 fail, Rosetta x86-64; plant REACH NO-RANGE-LANE) |
| S5978 | (d) | truffle's `~` dropped | g2wv x86-64-v3 (same) | **DETECTED** (g2wv 1 fail, Rosetta x86-64-v3; plant REACH NO-TRUFFLE-NOT) |
| S5979 | (e) | q16 SHRN by 8 | g2wv armv8-a | **DETECTED** (g2wv 1 fail; plant REACH NO-SHRN-4) |
| S5980 | (f) | final-block hit and miss without `- d` | g2wv d>0 | **DETECTED** (g2wv 3 fail; plant REACH NO-MISS-MINUS-D) |
| S5981 | (g) | bracket A outside any bracket | simdfloor | **DETECTED** (simdfloor 2289 fail; the brackets write no text of their own, so REACH reads the same on both binaries and the net reads the count) |
| S5982 | (h) | the OVER test inverted | g2wv floors | **DETECTED** in batch 2 (g2wv 1927 fail; plant REACH NO-WALK-ROW) |
| S5983 | (i) | the GRANT_OPEN hold blind | memfnrows (new arm) | **DETECTED** in batch 2 (memfnrows 1 fail: the hold's control) |
| S5984 | (j) | (c) without "wholly inserted" | simdfloor control "a walk selector present at OFF" | **OWED**: the Mac batch was killed twice by another lane while it held the lock (see OWED) |
| S5985 | (j) | (c) without "named by an admitted pair" | simdfloor control "the pair deleted" (new) | **OWED**: the Mac batch was killed twice by another lane while it held the lock (see OWED) |
| S5986 | C18-3 | the order clause dropped | simdfloor control "the pair ahead of bracket A" | **OWED**: the Mac batch was killed twice by another lane while it held the lock (see OWED) |
| S5669, S5892, S5897 | re-aimed | (unchanged plants, new anchors or REACH) | simdfloor | **DETECTED**: S5669 (simdfloor 6595), S5892 (simdfloor 2289; plant REACH EXTRA-PAIR vs clean ONE-PAIR, CHECKS-3), S5897 (simdfloor 1) |

- **(h), the fit test:** S5982 holds the table predicate's wiring. The fit test's ADMIT direction has no reachable red today: simd_bounds.tsv records G2-WV's worst rendering at 3,149/2,387/2,136 against the bounds 3,800/2,800/2,600. Its decline direction is witnessed by the same floors as S5982. The row and §6 say so.
- **The new mech arm `memfnrows`:** it runs `tests/memfn/run_rows.sh`, has a vocabulary entry, and its only row is S5983.
- **Housekeeping:**
  - walk_vector.md §6 holds the twelve rows.
  - The cloud mech shard table was regenerated: `cloud_units_plan.py mech --measured tests/ci/measured_mech.tsv --shards 120 --write`, giving 195 unmeasured rows (183 + 12).
  - `make test-cloud-population` is green (2659 ids).
  - The `m6read_check_sab_anchors.py`, `check_sab_after_idents.py` and `check_sab_reach_arms.py` (with `--selftest`) lints are all green.

## Pins and identity

- **abi:** 122 (U3's step). This lane adds no scaffolding byte at the default. The C18-1 sentence is the spec's reading of the number.
- **ON identity** (`r64u3fix_evidence/on_identity.py`, `on_identity.log`):
  - REF is the U3 tip's clean export (`scratch/r64u3/ros/S5653-clean/build/pcrec`; all 243 src/memfn/cli/lib/include/shared/Makefile files are byte-equal to 405223737).
  - TIP is this lane's build.
  - The sweep covers 7378 distinct corpus patterns × default, x86-64, x86-64-v3 and armv8-a × byte/utf8 × c-default/c-vm.
  - **0 movers in all 16 cells**, so EMIT-1/-2 moved no byte at any target.
- **Deny arms** (`r64u3_evidence/deny_identity.py` against refabi): **PASS, 0 movers in 12 cells** (x86-64, x86-64-v3, armv8-a × byte/utf8 × c-default/c-vm). The live control (no deny) differs in 308/127 cells' patterns, so a deny that is never read would show here (`r64u3fix_evidence/deny_identity.log`).
- **emit_sweep, default identity against refabi** (c18bf8e29 with abi 122; PCREC_BOXLOCK=0, --jobs 2): **0 movers and 0 asymmetric on every stream**: c-default and c-vm 8944, emit-ir-vm 8968, facts 8962, emit-ir-auto ×4 and stderr 9625, composition 40 producing of 533, and dumps 7, with the three new `--list-axes` rows declared new. `emit_sweep: DONE rc=0`; log `r64u3fix_evidence/emit_sweep.log`.
- **G2-WV** (`G2WV_ROSETTA=1`, `r64u3fix_evidence/g2wv_rosetta.log`): **4131 passed, 0 failed, 0 mismatches.**
  - 363 cases per target, 112 at d>0.
  - Writers rendered: armv8-a bitmap 363; x86-64 eqor 44 and ranges 191; x86-64-v3 eqor 44 and truffle 319.
- **borrowtree on this Mac:** it refuses its root (`/var` is a link to `/private/var`, and saferemove opens with O_NOFOLLOW). The U3-tip reference is therefore the earlier lane's clean export, verified file by file as above. This is a finding for the scripts' owner.

## Checks run

- `make CC=gcc-16`: clean. `make strict CC=gcc-16`: "whole tree compiles clean with -Werror -Wshadow; the kit's target table check passes".
- `make test-memfn-simdfloor CC=gcc-16`, ALONE: **44,589 passed, 0 failed**, with 0 `*** [test-` lines. It includes every walk control at x86-64, x86-64-v3 and armv8-a; the new "the pair deleted" and "the pair ahead of bracket A" controls are rejected by their own lines. Log: `r64u3fix_evidence/simdfloor_alone.log`.
- G2-WV alone: see above.
- `tests/memfn/run_rows.sh CC=gcc-16`: **286 passed, 0 failed**, the hold's control included.
- `make test-codegen CC=gcc-16`: red, as at base. Its 37 FAIL lines (numbers masked) are IDENTICAL to the U3 tip's set (`r64u3_evidence/codegen/test_codegen_final.log`), which r64u3 showed equal to base c18bf8e29 (`fails_not_in_base.txt` is empty). They are SABCOMPILE on base rows S-U11 and S3602, K100, and the Mac's empty `.text` on Mach-O. SABCOMPILE compiled all twelve new plants (2626 compile, 2 red, both base). [K37] and [TT-9] PASS, with run_u3time_smoke.sh included. Log: `r64u3fix_evidence/codegen/`.
- `make test-memfn-g2 CC=gcc-16`: red, as at base. Its 5 reds are exactly r424's base set on this Mac: the window `floor default/head 64 loops report: 5 < 7` (x2, traced too), `population kernels 40 < floor 96`, `population sites 160 < floor 384`, and rows `(b) rows never chosen: fn/mfind-w16 fn/mfind-w32`. Log: `r64u3fix_evidence/test_memfn_g2.log`.
- `make -s test-plan-lint`: 2/0. `make -s test-spec-history`: 11/0. `make test-cloud-population`: all kinds hold.
- `u3time_ana.py --selftest`: 27 of 27. `scripts/summary_lint.py --drift`: rc 0. It notes docs/summary/testing.md as drifted, because `run_sabotage_matrix.sh` gained the `memfnrows` arm; that summary is main's to refresh.
- **Not run (as the brief directs):** the whole `make test`; the manager sends the cloud test.

## OWED

- **S5984, S5985 and S5986: their mech batch.** All three are simdfloor rows, about 35 min each, on the Mac under the lock: `CC=gcc-16 bash tests/mech/run_sabotage_matrix.sh S5984 S5985 S5986`, or the cloud's mechrows.
  - The batch was killed twice while this lane held the lock; it was not refused by its rows.
  - The rows' controls ("a walk selector present at OFF", "the pair deleted", "the pair ahead of bracket A") are rejected by their own lines on the clean tree (`simdfloor_alone.log`).
  - Each plant applies and compiles: m6read anchors and SABCOMPILE.
  - What is not yet shown is each plant turning its control red.

## STATE AT HANDOFF

- Branch `lane/memfn-r64u3` at the tip named in the handback, pushed. The worktree is clean.
- The rule is `docs/dev/lanes/u3time_rule.md`, STATUS DRAFT. The freeze re-pins `SHA=` in `u3time_job.sh` to the freeze commit.
- **Open for the manager or owner:**
  - choice 4 (q16's official class: `U3T_Q16`);
  - EST/CAP re-derived at the first Linux run;
  - the PLAN items C18-4, EMIT-3 and EMIT-5;
  - S5660 as a later kit unit;
  - borrowtree's `/var` link on the Mac.
- Rulings applied through R-8 (the last entry in r64u3_rulings.md).
- OWED: S5984, S5985, S5986's mech witness (above). The lane holds no Mac lock: r67u1 holds it.

## Charter vs committed

- [x] MEASURE-1..8 in the tools and the rule; the rule stays DRAFT; R-6's choices settled; choice 4 OPEN with both readings.
- [x] The smoke: 2 rows end to end at armv8-a on the Mac, plus the x86 bundle and census under `clang -target`. It is a standing selftest (`--smoke`, `run_u3time_smoke.sh`, K37 bound, TT-9 entry, CLAUDE.md line). Its VERDICT line prints.
- [x] C18-1, -2, -3 (with an in-script control), -5, -6; abi 122 in §6¶17.
- [x] C18-7, C18-8, ANSWERS-2, MEASURE-7 (DOC).
- [x] CHECKS-1, CHECKS-3.
- [ ] CHECKS-2: one row per arm a-j (S5896 split for j) plus C18-3, R-8's ids, x86-only rows marked and red under Rosetta, shard tables regenerated. 12 of 15 batch rows are DETECTED; S5984-S5986's batch is OWED (see OWED).
- [x] EMIT-1 + EMIT-2.
- [x] ANSWERS-1.
- [x] The proofs: ON identity, deny arms, emit_sweep, G2-WV, the builds, the sections alone, the lints.
- [x] R-8: main's yardstick and conditions (a) and (b); CHECKS-4 corrected.
