# slowlistfix: review r334's small findings on the K223 fix

## Summary

SL-1 to SL-4 are done on lane/slowlist (269f663b4), then main was merged (9c26f13cc). The emit sweep against b0bda5029 reads 0 movers.

- SL-1: K223 has the `--list-callouts` row for one file with n code blocks again, marked OPEN with its cause (K248). The heading names the two open items: the kit's site (R-61) and K248.
- SL-2: the template witness in tests/resource Section 1f asks for each of n numbered groups 8 times. Floor 4 steps per record and 1,500 records at n = 500; ceiling 8; x2.5 a doubling. Measured 7,446 and 15,630 steps over 1,500 and 3,000 records.
- SL-3: the `vmpool` record is now `vmcls`, `vmtabrd` and `vmwcls`, each with its own case. `vm_wcls` has a witness (n distinct two-member wide classes, utf8), so K223 no longer lists it as uncounted.
- SL-4: the `LcChains` typedef is above the comment, which heads `lc_chain` again.

## Decisions

1. Adding one `${i+1}` per n to the template would not have caught the critic's plant: a keymap counts its looks on insertion too, so a number that appears once costs the same with a linear search in front of it. Hence the 8 asks per number.
2. R-1: the measurement set in tests/resource named `x86-64` as its isa, which `test-memfn-arch` counts as an architecture noun. The fixture's isa and class are now `fx` and `fx/x`; the reader loads it and `tests/memfn/run_arch_blind.sh` is 32 passed, 0 failed.
3. No new sabotage row. The sabotage texts S5298 to S5303 do not name the changed cases, so none was edited.

## Checks run

Plants, each in a scratch copy of the tree, run through the Section 1f cases taken from the script (9 cases, all pass unplanted):

| plant | result |
|---|---|
| linear search in `st_ref`'s number arm, keymap still filled | template case red: 2,721 and 5,452 steps |
| `vm_cls` linear | `vmcls` red: 0 steps |
| `vm_wcls` linear | `vmwcls` red: 0 steps |
| `vm_cls_note_read` linear | `vmtabrd` red: 0 steps |

- `make strict` green on 269f663b4.
- On the merged tree: test-doc-lint, test-spec-history, test-claudemd-size, test-plan-lint, sabotage anchors and `tests/ci/cloud_population.sh` green. The mech shard table conflicted and was regenerated (`make cloud-reweight KIND=mech`).
- `summary_lint.py --drift`: docs/summary/search_kit.md drifted by memfn/docs/requests.md, which this lane did not touch.

Owed: test-resource, test-core, test-registry and test-rxtsource were not run here (another lane held the box lock until the timing hold); the cloud test run covers them.

`scripts/emit_sweep.py --ref b0bda5029` (the build of 269f663b4, over the merged tree's corpus) ran after all: every stream `movers=0 asymmetric=0`. It ends rc 1 on four TAG FLOOR lines, `refused-default` and `refused-vm` 577 < 670, the same on both sides, so not a difference between the two builds. Why the tally is under its pin was not looked into.

## State at handoff

Branch lane/slowlist, main merged. Rulings file: R-1 applied (last entry). Cloud test, asan, ubsan and mechrows (S5298, S5299, S5300, S5301, S5302, S5303, S5114, S5121, S1763) are dispatched at the final sha with owner main. They are at 7027458fb; this report's last edit comes after it. Owed to main: those verdicts, and a look at the TAG FLOOR lines (log `$PCREC_TMPDIR/scratch/slowlistfix/sweep.log`).
