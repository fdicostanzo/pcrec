# Lane vlbfix2 report (2026-12-02)

Branch `lane/vlbfix2`, cut from 7c9fb38eb. Code sha for every gate and cloud run: 844fd3ae2.

## STATE AT HANDOFF

- OWED: none (the deliver file declares none). Everything the brief asked to run is queued or dispatched,
  and nothing was waited on. The job keys are below, under GATES and CLOUD RUNS.
- Last ruling applied: none. `vlbfix2_rulings.md` was empty at every checkpoint.
- STOP rule: not triggered.
  - No pattern that compiled at f979cbfbd moved its answer. There are 9 zero-count patterns in that set,
    and each gave an emit-main answer identical to main's.
  - No real cycle stopped refusing: `(a(?1))(?<=\1)x` still refuses @7, and `(a|\2)(b|\1)(?<=\1)x` still
    refuses.
  - No pre-existing pattern is newly refused. Over the corpus's 51 zero-count lookbehind patterns, the
    refusals went from 23 on 991640768 to 6 on this branch. The 6 are a subset of the 23.
- Commits:
  - ef797d927: code, corpus and tests.
  - 77751d2e4, d98508053, 873b4f2ec: plants.
  - 16019c761: spec, design and docs.
  - 4e2dd2a4a: the allowlist row.
  - 844fd3ae2: the re-pins.
  - Then this report.
- Two things are left for the manager:
  1. **The DD-13 ceiling re-pin is not done.** Its measurement is a corpus-wide sweep, so it rides the
     queued `make test` (see GATES).
  2. **The FLOORS re-pin is not done.** It needs the two queued measurements (see FLOORS).

## ZERO-COUNT WIDTH

The owner's ruling "zero-count-accept: width" is in force: inside a lookbehind, `{0}` is width 0, arithmetically.

Changes by site:

- `src/opt/mrl.c`
  - A count of 0 now adds 0 in every column, `hs` included.
  - WMode's `lexical` field is deleted.
- `src/opt/callgraph.c`
  - The followed column's edges skip a `rmax == 0` body. So a cycle that closes only under `{0}` is no
    longer a component.
  - D1 (column edges are a subset of the judging walk's edges) still holds, so the saturation stays exact.
- `src/parse/mod_lookaround.c`
  - `lj_walk` drops its `zero` flag. A `{0}` item now adds 0.
  - The body of a plain `{0}` is SEARCHED for lookbehinds, as a lookahead is. A DEFINE body is skipped.
  - `lj_dupname` skips `{0}`.

All seven brief cells now compile, each with the right LB:

- `(?<=(?:a{0})*b)x`
- `(?<=a(?:b*){0}c)x`
- `(?<=(?:a+){0}x)y`
- `(a(?1){0})(?<=\1)x` (group 1 has width 1)
- `(a(?1){0})(?<=(?1))x`
- `(?(DEFINE)(?<g>a(?&g){0}))(?<=(?&g))x`
- `(a+)(?<=\1{0}x)y`

**65535 ceiling.** pcrec never applies the ceiling to a `{0}` body, because that body contributes 0:

- `(?<=(?:a{30000}b{35536}){0}x)y` compiles. vlb_accept's `ceil0` is unchanged.
- Two patterns that were refused stay refused, but the reason moves from bound to ceiling:
  - `(?<=(?:a{40000}){2}(?:a+){0})y` and its mirror now report "this one has 80000". This agrees with
    libpcre2's error 187.
- The K142 reject row now carries the ceiling sentence.

Corpus changes:

- `vlb2_refuse.rxt` loses 12 perr blocks (107 → 95): R010, R021–R029, R038 and R053.
- `vlb2_match.rxt` gains 16 `P10-zero-count` blocks (164 → 180), 64 cases in all.
  - Each block is marked `# pcre2-only`, citing rxt_format.md §3¶3. libpcre2 10.46 refuses each one with
    error 125 (U28 count 244 → 248).
  - Each block names its oracle: python `re`, or HAND (python `re` on the reduction with `{0}` deleted).
  - All 16 were cross-checked against pcrec's emit-main.
- `vlb2_oracle.tsv` and `vlb2_gen.py` (its P10 section) are updated to match. The d27 README now has a
  P10 paragraph.
- vlb_accept gains a `zc` class (17 rows), and two of its rows move to `refuse:ceiling`.
  - **The pins in run_lookaround_diff.sh are PREDICTED.** The queued `make test` checks them.
- `run_reject_tests.sh`:
  - Three zero-count rows are removed.
  - Two rows are added: `(a(?1))(?<=\1)x` @7, and the dupname witness `(?J)…(?<=x(?:\k<n>){0}|c+)y` @19.

Docs:

- Spec §7.4¶5, ¶5a, ¶5c and §9¶2a: an accept-more sentence replaces the CONTRACT-3 refusal, and the
  identity-sentence exception is reverted.
- The design doc has a REVISION paragraph ("zero-count-accept: width — read first").
- K140 is marked WITHDRAWN.
- vlbfix's CHANGELOG "now refused" line is removed.

Plants:

- S3695 is retired along with its site (`hs` is now arithmetic).
- New plants, all of whose figures were measured by hand with `tools/review/plant.sh`:
  - S3776: `hs` lexical again.
  - S3777: the walk enters a DEFINE `{0}`.
  - S3778: the column follows `{0}`.
  - S3779: dupname under `{0}`.
- S3703 is re-aimed at `((?<=\2))(a(?(DEFINE)(?<=\1)))`.
- S1455, S3698, S3708, S3710 and S3712 are re-anchored.
- The cloud mech shard table is regenerated.
- No K or D numbers were assigned. There is no abi bump, and no emitted text moved on the 9 pre-existing
  patterns in the class that compiled before. The identity sweep (queued) confirms this corpus-wide.

## ALLOWLIST ROW

**History.** `git log --since=14.days -- tests/axes/run_axes.sh` shows three commits:

- 5735e0684 (vlbfix, 12-02): the Group I give-up allowances were re-keyed by case text. Six `-fno-req-byte`,
  `-fno-req-run` and `-fno-start-set` rows for `tests/recursion/inlookaround_self.rxt` moved from `:108`,
  `:117`, `:118`, `:124` and `:125` to text keys such as `@pattern ((?<=(?2))a)(b(?=(?1))) :: n "ba"`.
- d68a1294c and 7e28bfd3d (11-19, span_arms L1): run_axes now names the look arm. No allowance rows were added.

There was no `--harness=no-min-width` row before this one.

**The row.** GROUP J is in `tests/axes/run_axes.sh`, keyed by case text:
`--harness=no-min-width|tests/lookaround/d27/vlb2_match.rxt@pattern (a{65535})(?<=\1)x :: n "<65,534 a>x"`.

- The 65,535-character subject is built by construction (`printf`), not read from the file.
- The cell keeps its subject.

**The witness I measured.** I used tests/harness/run.sh with `PCREC=build/pcrec-harness` on both trees.
The lookbehind-free twin `(a{65535})x`, on the same no-match subject:

| Tree | Default | `--harness=no-min-width` |
|---|---|---|
| main f979cbfbd | nomatch | gives up (work, VM budget) |
| this branch | nomatch | gives up (work, VM budget) |

Why: the default answers through the minimum-width stop (tuning.md §2.55). The arm declines that stop, so
every start reads up to 65,535 characters before failing.

**The check.** `tests/axes/giveup1_key_check.sh` gains check 4, and the check passes 6/6. The row:

- names its case (`:527`);
- does not name the `m` case beside it;
- does not name the case for another flag;
- does not name the case once its subject is one character shorter.

## FLOORS

**These are not re-pinned yet.** The measurements are queued as box-queue jobs, batch
`b202612021302013099116`, in this order:

1. `vlbfix2-b202612021302013099116.floorsmain`: `emit_sweep.py --ref f979cbfbd --tree-rev f979cbfbd
   --variant all --no-self-check --emit-pins …/scratch/vlbfix2/floors_main/pins.py`. The floors are ON.
2. `vlbfix2-b202612021302013099116.floorsbase`: the same at 991640768, writing `…/floors_base/pins.py`.
3. `vlbfix2-b202612021302013099116.sweep2`: the identity sweep (under GATES).

Each floor job prints emit_sweep's rc, which is 1 on a floor red. The job itself is green when its pins
file was written, because the pins file is the measurement.

**What the re-pin needs once the jobs finish:**

1. Read each run's `TAG FLOOR` lines and `variant_tallies.tsv`.
2. If main also reads `no-callout 44 < 45` / `no-dfa-overflow 1 < 3`, the re-pin goes in its own commit,
   labelled as the pre-existing small fix.
3. If main is green, the cause is vlbbuild's (991640768), and the re-pin rides the landing with its cause.

**What I could not name.** I did not find the pattern(s) that crossed the caps, though I eliminated one
suspect by measurement:

- I built lowboth-variant compilers (the VARIANTS `-D` set) of the merge base 11153e36e and of 991640768.
- I compared their emit-ir-auto prefilter tags over all 126 corpus callout patterns. **0 moved.**
- 991640768 also removes no corpus pattern that 11153e36e has.

So the `no-callout` drop does not come from a callout pattern's own tag. I have not checked the
population route (list-source, dedup, per-row args). The two runs above answer the question.

## GATES

**Run in the lane:**

| Gate | Result |
|---|---|
| `make strict` | clean |
| `m6read_check_sab_anchors.py` | all anchors resolve (1463 rows, 1527 sites) |
| `tests/rxtsource/run_rxtsource_tests.sh` | 0 failed, after its re-pin |
| `tests/axes/giveup1_key_check.sh` | 6/6 |

The rxtsource re-pin was measured, and every move has the same cause: +16 P10 blocks, −12 perr blocks.

- CENSUS 7876/117890 → 7880/117942
- RUNSH 7871/117873 → 7875/117925
- C3_SKIP 78166 → 78218, and C3_SKIP_PCRE2ONLY 36973 → 37025 (the 52 lines are all pcre2-only)

The startset VM-hat manifests are re-pinned using census_s1.py's own `arm`/`vhat` functions on the 16 P10
blocks. No other row moves.

- `s2_vm_auto`: +11
- `s2_vm_forced`: +16

**Queued**, owner vlbfix2. Batch `b202612021302013097902` freezes snapshot 844fd3ae2 and chains its jobs
in this order:

1. `vlbfix2-b202612021302013097902.build`: `make -j16`.
2. `vlbfix2-b202612021302013097902.test`: `make test` through perfrun. This also measures:
   - the predicted vlb_accept pins;
   - the DD-13 refused count: read `artifacts : … N refused` and re-pin the ceiling in
     tests/codegen/run_dfa_stamps.sh to N + 24 (R-4). I left it at 655. The change only removes
     refusals, so 655 still bounds it from above, and the re-pin is the manager's.
3. `vlbfix2-b202612021302013097902.mech`: rows S3776, S3777, S3778, S3779, S3703, S1455, S3698, S3708,
   S3710 and S3712. The matrix exits nonzero on an undetected row.
4. `vlbfix2-b202612021302013097902.reachonly`: `REACH_ONLY=1` on S3776 to S3779 and S3703.

In the floors batch, `vlbfix2-b202612021302013099116.sweep2` is the identity sweep:
`--ref 7c9fb38eb --tree-rev 844fd3ae2 --variant all --movers-out …/scratch/vlbfix2/sweep2/movers.tsv`,
with the floors ON.

- It will read the same pre-existing TAG FLOOR reds as vlbfix's sweep2, until the FLOORS re-pin lands.
- **The movers file is the identity verdict.** The only expected movers are the zero-count class: the 16 P10
  patterns and the 12 withdrawn perr patterns, which were refused at 7c9fb38eb and now compile.

## CLOUD RUNS

Dispatched with `scripts/cloudrun --owner main --ref 844fd3ae2f9e9ff8a25e172b5939922e2b9c6418
--name vlbfix2-844fd3a`. Each push was confirmed, and `git ls-remote origin
'refs/heads/cloud/main/*/vlbfix2*'` lists all three at 844fd3ae2:

- `cloud/main/test/vlbfix2-844fd3a`
- `cloud/main/mech/vlbfix2-844fd3a`
- `cloud/main/axes/vlbfix2-844fd3a`

The verdicts reach main as CLOUD-DONE. Nothing here waits for them.
