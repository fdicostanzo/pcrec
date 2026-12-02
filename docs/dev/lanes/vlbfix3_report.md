# Lane vlbfix3 report (2026-12-02)

Branch `lane/vlbfix3`, cut from lane/vlbfix2 8e25b56a5. Code sha for every gate and cloud run: 6e570d50e.

## STATE AT HANDOFF

- OWED: none (the deliver file declares none). Queued, not waited on: the box batch `b202612021433191633263` (build, strict, test, mech) and the two cloud runs below.
  Nothing was waited on.
- Rulings file `vlbfix3_rulings.md`: empty at every checkpoint; no ruling applied.
- Commits: baeb0e493 (G7 fence), 6e570d50e (re-pins), then this report.
- Not done, by brief: the `no-callout 44 < 45` tag floor (pre-existing on main f979cbfbd). The DD-13 ceiling
  re-pin (vlbfix2's open item) still rides the queued `make test`; it is the manager's.
- No allowlist or exception row was added (the G7 fix is a rewording; the allowlist is untouched).

## REDS

All four box reds and the cloud reds come from three causes. None is a real regression.

1. Box `test-reject` (`COVERAGE CHANGED ... 155 gated, expected 156`): STALE PIN. vlbfix2 removed three
   zero-count gated rows and added two (the `(a(?1))(?<=\1)x` @7 row and the dupname witness @19): net -1.
   Reproduced locally; passes after the pin move.
2. Box `test-corpus` (`inlookaround_self.rxt:50: expected pattern to fail to compile (perr) but pcrec
   succeeded: '((?<=(?1){0})x)'`, 1 case of 117925) and box `test-startset`
   (`[vm-movers] MOVER-NOT-IN-MANIFEST inlookaround_self.rxt:50`, both manifests): STALE EXPECTATION moved by
   the owner ruling zero-count-accept: width. The `(?1){0}` call never runs, so no cycle exists and the
   lookbehind has width 0. Same cause for both; the second is the consequence of the first (the block now
   compiles, so it is a VM-hat mover).
3. Box `test-compound` (G7 lever fence (c)) and cloud test shard 3/18 (same line): FENCE WORDING. Not an
   allowlist gap: `tests/axes/giveup1_key_check.sh` mentioned the lever twice (a comment, line 14, and the
   `JFLAG=` assignment, line 67). The fence names `run_axes.sh` as the allowed spelling site.
4. Cloud test shard 2/18 `test-corpus Error 1`: same file as (2) by cause; the cloud run logs were not
   retrievable (run 46935446225 still reads `queued` through `gh`), so this one is INFERRED, not read.
5. Cloud axes shards 5,6,7,11,13,14,15,18,20 `the BASELINE run itself failed (rc=1)`: `run_axes.sh`'s baseline
   is `tests/harness/run.sh` over the whole corpus, and every shard computes its own baseline, so a single
   failing corpus case (red 2) fails every shard's baseline. Run 46935491463 logs were also unavailable
   (still in progress/queued); the cause is by reading run_axes.sh (line 1410-1420) plus the local corpus
   reproduction, not by reading a shard log. The 8 listed shards are the ones that had finished.
6. Box floors `no-callout 44 < 45`: pre-existing on main, not touched.

## FIXES

- baeb0e493: `tests/axes/giveup1_key_check.sh`: the comment at line 14 says "the one internal-arm
  harness-lever row"; `JFLAG` is read from the GIVEUP1_ALLOWANCE key in run_axes.sh instead of spelled.
  Checked: giveup1_key_check 6/6 (the positive and the three negative lever cases still discriminate, so the
  extraction is not empty) and `tests/compound/run_lever_fence.sh` (c) ok.
- 6e570d50e:
  - `tests/reject/run_reject_tests.sh`: gated pin 156 -> 155, with the cause in the guard's message.
    `run_reject_tests.sh` passes (720 checks).
  - `tests/recursion/inlookaround_self.rxt:50`: `perr` becomes `# pcre2-only` + `m "x" 0 1`. Oracle: libpcre2
    10.46 refuses it (err 125, lexical count); pcrec accepts more by the ruling; the answer is by hand on the
    reduction with the `{0}` section deleted, `((?<=)x)` (an empty lookbehind holds, python `re` on `(x)`
    gives span 1,2 for "ax", i.e. 0 1 on "x"). The block keeps its line number (header edits are
    line-neutral) so the file's other 8 manifest rows do not move. The harness passes 34/34 on the file.
  - `manifest_s2_vm_auto.tsv` and `manifest_s2_vm_forced.tsv`: one new row each,
    `inlookaround_self.rxt:50`. `run_vmhat_checks.sh`: 22/22, `movers == manifest` (882 / 5004 rows, 0
    off-diagonal).
- Sibling-site check: the other `{0}` rows in `inlookaround_self.rxt` were not perr (only line 50 named `{0}`).

## GATES

Queued as owner vlbfix3, batch `b202612021433191633263`, snapshot 6e570d50e, in order:

1. `301-...strict`: `make strict`
2. `302-...test`: `make test` through perfrun
3. `303-...mech`: `bash tests/mech/run_sabotage_matrix.sh S3776 S3777 S3778 S3779`

(`make -j16` is the first stage.) All OWED. Lane-run so far: the five checks named under FIXES, each green.
The tag floor `no-callout 44 < 45` will read red in `make test` and is expected (pre-existing).

## CLOUD RUNS

Dispatched with `scripts/cloudrun --owner main --name vlbfix3-6e570d5 --ref 6e570d50e5e9d1e0ee6a3f04c1bbc58dfc84ed2d`:

```
6e570d50e5e9d1e0ee6a3f04c1bbc58dfc84ed2d	refs/heads/cloud/main/axes/vlbfix3-6e570d5
6e570d50e5e9d1e0ee6a3f04c1bbc58dfc84ed2d	refs/heads/cloud/main/test/vlbfix3-6e570d5
```

The verdicts reach main as CLOUD-DONE. Nothing here waits for them.
