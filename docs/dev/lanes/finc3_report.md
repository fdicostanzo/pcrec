# finc3: main brought into the finisher table's branch

## Summary

Main at 09b1e2398 (fixed-place groups by default, with the temporary row `narrow-place`) is merged into lane/finc as 4efa0b0d0.
The conflicts were the three the brief named. Git hid no meeting that needed code: one comment named a deleted variable, as r442 F9 said.
The merged compiler and main's give the same text, messages, exit status and `--emit-facts` listing for every corpus pattern at every setting run: 0 movers.
All 23 sabotage rows are detected. The branch may land.

## Merge

- `docs/dev/history/claude_md/docs__dev__lanes.md`: the lines of both sides.
- `tests/ci/cloud_mech_shards.tsv`: planned again, 120 shards, slowest predicted 2,922 s; `cloud_population.sh` green (2,661 ids).
- `src/core/compile.c`: main's side plus `cx.finisher_struck = finisher_struck;`; the comment above `RowState` says `finisher_struck`.
- The changed lines under `src/`, `tests/` and `scripts/` (shard plans left out) from main to the merge are the branch's own, but for that
  comment's pair (the two diffs' changed lines compared).

Meetings looked for:

- Names r442 lists as gone (`split_open`, `split_denied`, `.engines`, `.dfa_but_captures`, `island_refuse`, `span_refuse`, the `pfc_*` locals,
  `others`): after the merge none is left in `src/`, `cli/`, `lib/`, `tests/` or `scripts/`. In live documents they stand only as history (state_code_arch.md's
  survey, architecture.md row 62, known_issues.md).
- `cc_narrow` and `pcrec_wide_groups` (src/gen/known.c), and through it `lc_narrow` (src/gen/lmwalk.c), ask `pcrec_fit_split`: VM for match-here, DFA for the search. That is
  still exactly the row `split`. The answer is now there from selection on, not from the driver's build block; both are asked once machines exist.
- `decline-split` and the size term strike the row in `Ctx.finisher_struck`, which stands outside `RowState` as `split_denied` did, so main's late
  ladder cannot bring a dropped split back.
- Main's refusal advice (`decline_arrival`, src/ir/dfa.c) reads `fit.chosen`; selection has written it before any machine is built.
- Main's finish listing and the branch's attach both build the finish; the listing gives its machine and its charge back (K283), and the attach
  asks the table. S5933 is detected.

Also changed: the status line of `docs/design/dfa_engine/finisher_design.md`; r442 committed as `finc3_brief.md`.

## Checked

Sweeps: `finc3_evidence/sweeps.sh`, main 09b1e2398 against 4efa0b0d0, 9,633 corpus patterns. Listings: `finc3_evidence/facts_sweep.py`, the 7,386
distinct ones, since the sweep's own facts stream does not take extra options.

| setting | text and messages, movers | `--emit-facts`, movers |
|---|---|---|
| default, every stream (`--engine=vm`, `--emit-ir`, compositions, `--list-*` among them) | 0 | 0 |
| `-fno-vm-free-search`; `--engine=dfa`; `--engine=vm`; `--no-captures`; `-e utf8 --ucp`; `-fprefilter-collapse` | 0 each | 0 each |
| lowered limits, four builds, each at default, `-fno-vm-free-search`, `--engine=dfa` | 0 each | 0 each, without `--engine=dfa` |
| the 359 `&` patterns: default, `--engine=dfa`, `--engine=vm`, `-e utf8 --ucp` | 0 each | not run |

The four builds: `lowboth` (code 30,000, total 60,000, size term 10,000, automatic DFA budget 3,000); code 24,000; total 32,000; automatic budget 60.
At code 24,000, 7,278 patterns compile by default and 7,273 with the split denied, so splits do meet the limit there.
These are not r443's 13 settings: that critic's wrapper lowers limits a build option cannot (DFA and NFA states).

| check | result |
|---|---|
| `make`, `make strict` | rc 0 |
| test-codegen | rc 0, 23 of 23 scripts |
| test-registry, test-gentimeout | rc 0 |
| test-rxtsource | 348 passed, 0 failed |
| run_split.sh; run_fallback_table.sh | 7 and 351 passed, 0 failed |
| test-core, test-reject, run_fixed_captures.sh, run_vm_identity.sh | rc 0; reject 727 passed; 0 failed in all |
| REACH_ONLY, every row | rc 0: 2,661 rows, 1,621 reached, 0 unreached, 15 declared unreached |
| 23 rows (S40, S3035, S5413, S5445, S5600 to S5602, S5604 to S5607, S5918, S5933, S5953, S5988, S6011 to S6013, S6020 to S6024) | 23 detected, 0 undetected, 0 unreached |
| sabotage anchors, plain and `--compile` | rc 0; 2,630 plants compile, 0 red |
| reach-shape and reach-arm lints, doc, plan and spec-history lints, summary drift | green; 0 drifted |

Slips: my first lowered limit (code 8,000) refused every pattern, so it showed nothing; I replaced it before the full run. A fifth build, with
the match-here machine limited to 4 states, did not compile (the window width must be below that limit); its corrected run was still waiting
for the box lock behind other lanes' jobs, so I withdrew it. It is not in the script, and that limit was NOT swept.

## For the landing

- The identity gate's pins go to the merge commit, as the brief leaves them. No abi, spec, flag or listing change.
- [STATE-CODE]'s `status` still says "nothing built, no go", and its `next` names unit R: main's to change.
- Main has moved past 09b1e2398 by documents only (journal, plan, summaries), when I last looked.

## STATE AT HANDOFF

- Last rulings applied: R-1 and R-x of `finc3_rulings.md` (box use).
- OWED: none on the box. Every local process of the lane has ended.
- `scratch/finc3` holds 7.5 GB of compiler copies made by the sweeps; nothing in it is needed. `scratchprune --lane` refuses a lane whose
  worktree has another name, so it waits for the ordinary `scratchprune`.
- Cloud, owner main, dispatched on 40a5a4cf2 and not waited for; only this section changed after it. From
  `git ls-remote origin 'refs/heads/cloud/*/*/finc3*'`:

      40a5a4cf2e0b891be3a65248fe4eb024a8465a55 refs/heads/cloud/main/mechrows/finc3-rows.rows.S40_S3035_S5413_S5445_S5600_S5601_S5602_S5604_S5605_S5606_S5607_S5918_S5933_S5953_S5988_S6011_S6012_S6013_S6020_S6021_S6022_S6023_S6024
      40a5a4cf2e0b891be3a65248fe4eb024a8465a55 refs/heads/cloud/main/recidentity/finc3
      40a5a4cf2e0b891be3a65248fe4eb024a8465a55 refs/heads/cloud/main/test/finc3
