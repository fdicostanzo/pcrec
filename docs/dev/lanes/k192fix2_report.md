# Lane k192fix2: corrections to the K192 fix (review r273)

Branch lane/k192fix2 = lane/k192fix f76ec83b9 with main e956a525e merged in. abi 117 unchanged.

## Summary

- Every FIX-NOW finding of r273 is done, and F10 and F13 with them (R-3). No finding turned out wrong.
- Default-flag C is byte-identical to f76ec83b9 over the corpus, byte and utf8. The one emitted change is a comment, visible only under `-fcomments`.
- The held-byte loop and its sabotage row S4769 are gone: the kit never hands back a byte the run holds. Two rows are new, S4770 and S4771.
- Every block of `gates.rxt` now goes red on the wrong-answer plant S4766 (it was 8 of 9).

## Findings by id

| id | done | checked by |
|---|---|---|
| F1 | block 2's rejected text is `tex ` in place of `te `, regenerated against libpcre2; the shape is also a `linear` cell | S4766's plant, block by block: 14, 12, 12, 20, 20, 12, 38, 55, 55 wrong cases in blocks 1 to 9; the clean build 0 in each |
| F2 | three cells under `--memfn=no-fd-pres-pick`: no run (`a.{0,3}q`), and three gates (`x.{0,3}ab.{0,3}q[0-9]*7`) as `linear` and as `stop`; rows S4770 (no-run arm removed) and S4771 (only the first gate asked again) | S4770: the no-run cell reads 4.2 / 16.8 / 67.2 M loads (clean 12,298 / 24,586 / 49,162). S4771: the three-gate `stop` cell reads 39,790 loads over 16,382 bytes (clean 16,414). Each reds that one cell |
| F3 | tuning.md 2.43 paragraph 3c names both sites and says when the deny moves nothing | the deny moves `(?<=ab)ab[a-z]*q` (r273's run) |
| F4 | text only (R-1): tuning.md 2.41 paragraph 7a says the other members are asked ahead of the landmark where the scan re-enters the handoff, after it elsewhere | read in the emitted C of three patterns under the deny |
| F5 | "one forward scan", in tuning.md 2.41 paragraph 8a, the emitted comment, the code comments and K192's entry; each names K195's repeat or the per-call memory | the corpus comparison below |
| F6, F12 | no held head found, so the loop is dropped (R-2); the comment says what the kit guarantees; S4769 deleted | 201 emits on an instrumented build, 21 of them refused for a flag I misspelt: 25 head and 10 rest questions, none held. Reading says why: a head beside a tested run must be strictly rarer than the run's rarest findable position (memfn/src/presence.c, P4), and a held byte is such a position |
| F7 | `--fuzz` allocates the exact size, builds driver and artifact with ASan and UBSan, drops the unused variable, counts refusals; the docstring says what is compared (match and whole span, not captures) | the same driver told the subject is one byte longer: 6 of 6 patterns fail, with a heap-buffer-overflow report. Real run, `--fuzz 1500 7`: 129 patterns with a kept gate, 0 failed, 639,365 matching cells |
| F8 | all rows reach by emit and grep; S4766 no longer declares `memfnreach` | each reach text printed by the unplanted compiler, with the check at 17 cells and not 13; no reach text names a count now |
| F9, F14, F15 | nothing (ruled NOTED) | |
| F10 | `x.{3}abcde` is back beside the re-aimed fixture, now as two rows (its gate, and its run at K 4 with a stated context); `.{2,4}abcde.{1,3}q` pins a gate behind the run (K 12). The check compares all of a pattern's sites in order | green; a new control drops one of the two rows and must see exactly one red |
| F11 | `lead_of` requires `memchr(` on the line | see the note below |
| F13 | architecture.md register row 21 widened: one kept-hit primitive, event the K195 fix, with the unlock | |

**F11 needed more than the one word.** With `memchr(` alone, a hybrid with a kept gate reads no lead even when it is correct, because its pre-scan function, which comes first in the file, holds an earlier run search. The reader now skips that function. A hybrid row, `(a|bc)[a-z]{8}.q`, exercises it: 113 on the artifact, nothing once the entry's search line is deleted (the old reader still said 113).

**F10's values.** `.{2,4}abcde.{1,3}q` was predicted from the pattern before the trace was read. For `x.{3}abcde` I read the trace first and then checked it: the run's one context position is what the old single row's total of 6 leaves after its five members, so it is not an independent prediction.

## Checks run

All on the dev box before 20:00 unless marked.

- **Corpus comparison against f76ec83b9** (`scripts/emit_sweep.py`, 8,138 pattern rows): default flags in byte mode, 0 movers over the 6,262 distinct patterns, default engine and `--engine=vm`; `-e utf8`, 0 movers in both; `--memfn=no-fd-pres-pick`, 0 movers in both; `-fcomments` with that deny, 77 movers, all of them comment text, since the same run without `-fcomments` has none. The listing dumps differ in one line, main's own limits text.
- **Plants on the growth check** (17 cells): S4765 10 red, S4767 4, S4768 14, S4770 1, S4771 1; S4766 0, as intended.
- **Pins** regenerated on the merged tree, not picked: `regen_pins.py` gained 2 files and lost nothing; the mech shard table by `cloud_reweight.sh mech` (1,821 rows). The four hand notes in `d3_floor.tsv` are main's and carry the tool's RE-READ mark: they describe older moves and still hold as history.
- `make strict` green, on the source as committed.
- `make -s test-codegen`, `test-prechecks` (400 checks), `test-memfn-reach` (21), `test-memfn-deleg`, `test-plan-lint`, `test-doc-lint`, `test-spec-history`, `test-claudemd-size`, `test-cloud-population`: green. After them only the opt-in `--fuzz` driver changed: it now frees the oracle's objects, because LeakSanitizer had failed every pattern of the first run.
- Not run here: `test-rxtsource`, `test-startset` and the rest of `make test` on the regenerated pins, the sabotage matrix itself, and the identity gate. The cloud runs cover them.
- Sabotage anchors (`m6read_check_sab_anchors.py`), the reach-arm lint and `cloud_population.sh`: green.

## Cloud runs

Dispatched on 401698a13, the last commit before this report; no verdict read. `test`, `recidentity`, and 15 sabotage rows (the six above, the four re-anchored or re-witnessed ones, and five neighbours):

```
$ git ls-remote origin 'refs/heads/cloud/main/*/k192fix2*'
401698a13724cda33bb4af0af8bfd2daeec99fe8	refs/heads/cloud/main/mechrows/k192fix2.rows.S4765_S4766_S4767_S4768_S4770_S4771_S3074_S457_S458_S459_S460_S1102_S1108_S4650_S4710
401698a13724cda33bb4af0af8bfd2daeec99fe8	refs/heads/cloud/main/recidentity/k192fix2
401698a13724cda33bb4af0af8bfd2daeec99fe8	refs/heads/cloud/main/test/k192fix2
```

## STATE AT HANDOFF

OWED: the cloud verdicts of the three runs above; no box-queue job.

`scripts/lanecheck` ends rc=1 on this report, and only the DELIVER file can change that: its line `owed: cloud verdicts` is read as two box-queue keys, `cloud` and `verdicts`, which do not exist (`owed: none` would pass with an `OWED: none` line here). I did not edit the manager's file. Those two are its only issues.

- Last ruling applied: R-4.
- For the landing: re-pin (A) and (B) in `tests/codegen/run_recursion_identity.sh` to the landing merge. They are self-pinned to 13a73e135, this lane's last source commit, so a green there says only that later commits moved nothing.
- For the landing: regenerate the five pin files again if unit 4 lands with other corpus changes. K192's entry still says "pending merge", and the ledger's unit 4 line still holds its `MERGE-SHA` placeholder.
- Sabotage ids S4772 to S4776 are unused. No job is left queued on the box.
