# Lane vlbfix4 report (2026-12-02)

Branch `lane/vlbfix4`, cut from lane/vlbfix3 8ad2aa502. The code sha for every gate and cloud run is 9f33188e0.
No file under `src/`, `cli/` or `lib/` changed, so no emitted byte moved and no emit identity sweep is owed.

## STATE AT HANDOFF

- OWED: none (the deliver file declares none). The box batch and the three cloud runs below are queued, not waited on.
- Rulings applied:
  - R-1 `file-free-key`.
  - R-2 D3 re-pin, granted, run only as a queue job.
  - R-3 do not flip S151/S152/S219; file the finding.
  - The last entry applied is R-3.
- Commits:
  - 72f5d8f21: the GROUP I keys become file-free.
  - 9f33188e0: the C3 re-pin.
  - Then this report.
  - The queued job `302-…d3repin` adds one more commit when it is green: the D3 census and floor files, named paths only.
- Not mine, by brief: the tag floor `no-callout 44 < 45` is pre-existing on main. It will read red in the queued `make test`.
- Allowlist rule: `git log --since=14.days -- tests/axes/run_axes.sh` shows 4e2dd2a4a (GROUP J) and 5735e0684 (the six GROUP I rows
  re-keyed). Those six are same-cause rows, so I stopped and reported. The manager ruled R-1, so no row was added.
- The worktree had no earlier queued jobs to cancel. vlbfix3's batch `b202612021433191633263` reads `cancelled_by_hand` in the queue.

## REDS

1. **Axes 46953469679 shard 2: `-fno-start-set`, `--engine=vm -fno-start-set` and the [START-SET] product arm, an UNALLOWED
   one-sided give-up at `vlb2_match.rxt:1344`.**
   - Cause class: a KNOWN give-up reached from a second file. It is not an answer fault.
   - The case is `((?<=(?2)))(a(?=(?1)))` with `n "a"`. The vlbd27 cells added it on 12-01 (640861c6e). It duplicates
     `tests/recursion/inlookaround_self.rxt:118`, which already had a GROUP I allowance whose cause is "the documented
     recursion-loop give-up (match_api.md §3.1)".
   - Why the matcher gives up at position 1: the lookbehind calls group 2, and group 2's lookahead calls group 1 again at the same
     position. The loop never consumes anything. The cell's own comment says libpcre2 hits its recursion-loop error on "aa".
   - The default answers nomatch only because the start set skips position 1, where there is no `a`.
   - Reproduced on this tree with `RXTFLAGS=-fno-start-set PCREC=build/pcrec-harness bash tests/harness/run.sh` over a scratch copy
     of the block: the default passes; the axis GAVE UP (frames) on "a" and on "ba".
   - The GROUP J cell at `:527` did not reproduce: shard 9 of the same run is green. Per R-1, no action.
2. **Axes 46953469679 shard 1 (exit 1, no text in the step log): the D3-FLOOR population gate, red in all four cells.**
   - Read from the shard's artifact `test.log`.
   - Cause class: STALE PIN. [VLOOKBEHIND] stage 2's corpus growth (vlb2_match/vlb2_refuse, the zero-count cells) was never
     re-pinned. The plants were skipped because the cells were red.
   - Before (the pin) and measured on 6e570d50e, in compiles, failed compiles and records:

     | cell | pinned compiles / failed / records | measured compiles / failed / records |
     |---|---|---|
     | byte/c-default | 5327 / 487 / 452 | 5498 / 579 / 509 |
     | byte/c-vm | 5328 / 486 / 1372 | 5499 / 578 / 1451 |
     | utf8/c-default | 5398 / 416 / 603 | 5569 / 508 / 661 |
     | utf8/c-vm | 5375 / 439 / 1495 | 5546 / 531 / 1574 |

   - The after values are what the queued re-pin writes. Its log prints a `D3-REPIN-ROW` line per cell and
     `d3repin: members lost=N gained=M`.
3. **Test 46953371694 shard 16: `test-rxtsource` C3 population pins MOVED.**
   - Cause class: STALE PIN.
   - vlbfix3 moved `inlookaround_self.rxt:50` (`((?<=(?1){0})x)`) from a perr line that python accepts to a `# pcre2-only` m line.
     That moved four pins: PASS -1, SKIP +1, pcre2-only +1, verifiable -1.
   - This was the only red shard of that run; the gather reports 17 shards at rc=0 and shard 16 at rc=2.
4. **Mech 46935469692 (vlbfix2-844fd3a), shards 2, 13 and 19: S219, S151 and S152 read "NOW DETECTED".**
   - Cause class: the base tree's own red was read as detection. It is not a population change.
   - Each row showed exactly one corpus failure:
     - S219: `corpus:1fail/117924pass`.
     - S151 and S152: `corpus:1fail/2128pass` over `tests/recursion`.
   - That failure is the base tree's red at 844fd3a: the stale perr at `inlookaround_self.rxt:50`, which every plant fails. vlbfix3
     reports the same red from the box `test-corpus`, one case of 117925.
   - On this tree I planted each row with `tools/review/plant.sh` and ran the harness:
     - S151 and S152: 0 failures over 2129 cases (`tests/recursion`).
     - S219: 0 failures over 20367 cases (`tests/lookaround` + `tests/recursion`).
   - So all three stay UNDETECTED. Per R-3, nothing is flipped.
   - At 29 of 90 shards done, that run had no other red shard.
5. **FINDING (R-3, for main to file as a K): the mech matrix's harness arm has no clean-tree baseline.**
   - It scores a row DETECTED on absolute corpus failures.
   - Only the `encoding` arm compares against the clean tree (chkgaps 2026-09-25, `ENCODING_BASELINE_FAIL` in
     `tests/mech/run_sabotage_matrix.sh`).
   - So a red base tree turns every harness-suite row that is expected UNDETECTED into NOW DETECTED, and it masks nothing that
     would tell them apart. Red 4 is exactly that case.
   - The fix shape would follow the mechanism the encoding arm already uses: subtract the clean tree's failing case keys.
   - I did not fix it; it is out of this lane's scope.
6. **Tag floor `no-callout 44 < 45`:** pre-existing on main and not touched. It is expected red in the queued `make test`.

## FIXES

- **72f5d8f21 (R-1, `file-free-key`): `tests/axes/run_axes.sh`.**
  - The six GROUP I keys drop their file part and are now written `-fno-…|@pattern … :: case`.
  - `giveup1_named` gains one lookup: the text identity with its file part removed (`@${tid#*@}`). This matches the case in any
    file and keeps the exact pattern line and case line.
  - The GROUP I comment says why: the same pattern, subject and arm are the same computation.
  - No seventh row.
- **`tests/axes/giveup1_key_check.sh` check 5:**
  - the table holds exactly 6 file-free keys;
  - one key names `n "a"` in both `inlookaround_self.rxt:118` and `vlb2_match.rxt:1344`, also under the product-arm flags
    `--engine=vm -fno-start-set` (proof b);
  - it does not name that case for `-fno-req-byte`;
  - it does not name the D27 case once the subject changes to `n "aa"` (proof a).
  - Result: `bash tests/axes/giveup1_key_check.sh` passes 10/10.
  - Control: a copy of run_axes.sh with the new lookup line deleted (`RUN_AXES=` hook) fails 1 of the 10 checks, the both-files
    check.
- **Coverage per key across the corpus.** I counted with a scratch awk over every `tests/**/*.rxt`: the file's last `pattern`
  line equals the key's pattern AND the case line equals the key's case. Command:
  `bash $PCREC_TMPDIR/scratch/vlbfix4/keycount.sh <tree>`.

  | flag | key | cases covered |
  |---|---|---|
  | `-fno-req-byte` | `((?<=(?2))a)(b(?=(?1)))` `n "ba"` | 1: inlookaround_self.rxt:109 |
  | `-fno-req-run` | `((?<=(?2))a)(b(?=(?1)))` `n "ba"` | 1: inlookaround_self.rxt:109 |
  | `-fno-start-set` | `((?<=(?2)))(a(?=(?1)))` `n "a"` | 2: inlookaround_self.rxt:118, d27/vlb2_match.rxt:1344 |
  | `-fno-start-set` | `((?<=(?2)))(a(?=(?1)))` `n "ba"` | 1: inlookaround_self.rxt:119 |
  | `-fno-start-set` | `((?<=(?2)))(a(?!(?1)))` `n "a"` | 1: inlookaround_self.rxt:125 |
  | `-fno-start-set` | `((?<=(?2)))(a(?!(?1)))` `n "ba"` | 1: inlookaround_self.rxt:126 |

- **`tests/axes/CLAUDE.md`:** the giveup1_key_check line names the file-free form.
- **9f33188e0: `tests/rxtsource/run_rxtsource_tests.sh`.** The C3 pins move: PASS 39631->39630, SKIP 78218->78219,
  SKIP_PCRE2ONLY 37025->37026, VERIFIABLE 42981->42980. Each carries its reason. `make test-rxtsource` is green
  ("INV-COMPAT holds over 347 files / 7880 blocks / 117942 expectation lines", EXIT 0). The first run, before the re-pin, read
  exactly the four moves the cloud reported.
- **D3 re-pin (R-2): QUEUED, not yet run**, as the job `302-vlbfix4-b202612021738152507740.d3repin`.
  - The job runs `build/vlbfix4/d3repin.sh`, which is gitignored. It runs `D3FLOOR_REPIN=1 bash tests/memfn/run_d3floor.sh`.
  - It counts the lost-member lines (`D3-REPIN <cell> - …`). Any lost member, or a refused re-pin, makes the job exit red and
    commits nothing.
  - When green, it commits `tests/memfn/d3_census.tsv` and `d3_floor.tsv` with lost=0 and the gained count in the message.

## GATES

Box batch `b202612021738152507740`, owner vlbfix4. It runs in the worktree (no snapshot, so the D3 job can commit). Each job waits
for the one before it to go green:

1. `300-…build`: `make -j16`
2. `301-…strict`: `make strict`
3. `302-…d3repin`: the D3 re-pin and the lost-member check (R-2), ahead of make test
4. `303-…giveup1`: `bash tests/axes/giveup1_key_check.sh`
5. `304-…test`: `make test` through perfrun. The tag floor `no-callout 44 < 45` is expected red there (pre-existing on main).
6. `305-…mech`: `run_sabotage_matrix.sh S151 S152 S219 S3776 S3777 S3778 S3779`. S151, S152 and S219 are expected UNDETECTED
   (the rows touched); S3776 through S3779 are the brief's rows.

No emit identity sweep: `src/` did not change. Lane-run so far, each green:
- giveup1_key_check 10/10, with the control at 9/10;
- `make test-rxtsource`;
- the three plant probes under REDS item 4.

## CLOUD RUNS

Dispatched with `scripts/cloudrun --owner main --kind {test,mech,axes} --name vlbfix4-9f33188 --ref 9f33188e03538968b26a17fce7bf46e6899548c4`:

```
9f33188e03538968b26a17fce7bf46e6899548c4	refs/heads/cloud/main/axes/vlbfix4-9f33188
9f33188e03538968b26a17fce7bf46e6899548c4	refs/heads/cloud/main/mech/vlbfix4-9f33188
9f33188e03538968b26a17fce7bf46e6899548c4	refs/heads/cloud/main/test/vlbfix4-9f33188
```

**Axes shard 1 will read red again at this ref.** The D3 re-pin is a queued box job, and its commit follows this sha. Re-check
that shard after the `302-…d3repin` commit lands. The other axes shards, shard 2's `vlb2_match.rxt:1344` included, should be green.
The verdicts reach main as CLOUD-DONE. Nothing here waits for them.
