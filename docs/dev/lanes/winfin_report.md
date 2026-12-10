# winfin report — verify, merge main, gate the window split build ([KIT-WINSPLIT], R-50)

Lane winfin (opus), 2026-12-10, on the Mac (aarch64, gcc-16 = Homebrew GCC 16.2.0), branch
lane/winfin. Design of record: docs/design/memfn/window_split.md rev 2.2 (§8.2 gates, §8.3 Mac
column, §8.4 base values). Scratch: `/var/tmp/pcrec-claude/scratch/winfin/` (`$S` below). All heavy stages ran
under `worktrees/.mac-suite.lock` (directory form, `owner winfin` line), released at the end.

## Summary

- The build as built (C0b, U1..U24, 25 commits, 5a43626fb..f08232f4d) is VERIFIED: **25 of 25 commits green on
  every Mac G1 arm (1, 2 with test-memfn-finder, 3, 4, 6, 7, 8) and on G2's default arm**. Every per-commit
  emit_sweep reads `emit_sweep: DONE rc=0` with `movers=0 asymmetric=0` on all 22 of its stream lines.
- **Byte identity: zero movers at every arm.** That covers the 25 per-commit default arms, the pre-merge tip vs
  base 8e1df8187 (all three arms, plus w32reach `byte 28, utf8 20`), and the merge vs origin/main (all three arms, plus w32reach `byte 28, utf8 20`).
- **No red needed a fix, so there are no fix commits.** Two arms read rc 1 at EVERY commit, the base included:
  [SABANCHOR] (arm 3) and `run_wreply.sh --plant-check` (arm 6). The cause is the instrument run in a
  `git archive` copy, which has no `.git`, not the code. Re-run in the same tree after a scratch-only
  `git init` snapshot, both are rc 0 at the base and at all 25 commits (Deviations, D1).
- Merged origin/main **edac5b629** (newer than the brief's a39b9fcff: main moved during the lane). Merge
  commit **107a478b0**. Two append-only conflicts were resolved by keeping both sides. Main changes no memfn/src file.
- Mac tip gates on the merge: G1 green; G2 all three arms rc 0 with zero movers, w32reach 28/20; G3 `run_g2_win.sh --plants` 39/39 RED (the 34 re-aimed among them), proof 0 and proof plants 6/6 RED; G4 +82/-3 by name (main moved
  no `pcrec_mf_` symbol); G6 no frame over 4 KB, none grew past 3 KB; G7 the three defines are unchanged
  (memfn.h byte-identical to the base).
- The Linux arms are OWED to main (listed below). Nothing was queued, because the Mac has no box queue.

## Premise

Checked before any run, in /Users/claude/pcrec/worktrees/winfin:

| check | expected | seen |
|---|---|---|
| `git rev-parse HEAD` | f08232f4d… | `f08232f4da738beb108c1bda248c8c1b92f98656` |
| `git rev-list --count 8e1df8187..HEAD` | 29 | `29` (C0a's 3 commits + its merge 4f6b4eb8f + C0b + U1..U24) |
| memfn/src/window.c | absent | absent (`No such file or directory`) |
| window_decide.c, window.h, kit_pos.c, kit_pick.c, kit_kb.c | present | all five present |
| `ls memfn/src/window_*.c \| wc -l` | 19 | **19** |

The premise holds. The rulings file docs/dev/lanes/winfin_rulings.md was EMPTY at launch and at every
checkpoint (before the merge commit, before each long run, before this report).

## Per-commit gates

**Method.** Each commit X was archived (`git archive X`) into its own scratch tree `$S/t/<sha>`, built with
`make CC=gcc-16 -j3`, and gated by `$S/gate_commit.sh`: every arm is its own command, and a red arm stops
no other. `$D` is the tree's own docs/design/memfn/window_split (unchanged over the range). The arms, as
§8.2 spells them:
1. `bash $D/syncheck.sh $C gcc-16` over a copy of memfn/;
2. `make CC=gcc-16 test-memfn-rows test-memfn-finder test-memfn-link`;
3. `python3 scripts/m6read_check_sab_anchors.py`;
4. `python3 tests/memfn/decider_census.py --root .`;
6. the four `--plant-check` runs;
7. `(cd memfn/src && python3 -I $D/unused.py . <files>)`. The files are every window*.c, kit_pos.c, kit_pick.c
   and kit_kb.c present, B's eight edited files, and every memfn/src .c the commit edits: 9 files at C0b,
   rising to 29 at U23/U24;
8. `CC=gcc-16 python3 -I $D/binders.py . . --compile`.

G2's default arm ran as `python3 scripts/emit_sweep.py --ref <parent> --tree-rev <commit>`, from the
worktree (pre-merge emit_sweep.py), with TMPDIR set per commit.

**Parallelism.** I ran one scratch tree per commit, up to 5 at a time (`xargs -P` plus a `mkdir` claim per
commit; 10 cores). **Serial control:** C0b also ran alone first (tag `c0b-serial`). Its verdict lines are
IDENTICAL to the pooled C0b run: `diff` is empty for both `verdicts.tsv` and the git-snapshot re-run.
Per-commit emit_sweep: 26 runs (25 plus the control), elapsed mean 1,453 s, min 977 s, max 1,876 s
(load averages of 60-90 during the pooled phase).

**Result: 25/25 commits green on every arm.** Every row below is rc 0.

Arm 3 and the four arm-6 runs are the git-snapshot re-runs (`$S/rerun36.sh`; D1). Their archive-copy runs,
in the same tree, read rc 1 at every commit AND at the base, for the instrument reason in D1. Only arm 3
and `run_wreply.sh` are affected; win, pres and proof read the same in both. Base 4f6b4eb8f (C0b's
parent) gives the same split: archive rc 1 / snapshot rc 0 for arm 3 and wreply.

syncheck's count grows by 2 per new file, from 42 at C0b to 82 at U22..U24. That is §11.2's 82/82 at the tip.

| commit | arm | rc | last line |
|---|---|---|---|
| 5a43626fb C0b | g1.1-syncheck | 0 | `syncheck: 42 PASS, 0 FAIL (gcc-16)` |
| 5a43626fb C0b | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 5a43626fb C0b | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 5a43626fb C0b | g1.4-census | 0 | `checks failed: 0` |
| 5a43626fb C0b | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 5a43626fb C0b | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 5a43626fb C0b | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 5a43626fb C0b | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 5a43626fb C0b | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 5a43626fb C0b | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 5a43626fb C0b | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 015b4f34f U1 | g1.1-syncheck | 0 | `syncheck: 42 PASS, 0 FAIL (gcc-16)` |
| 015b4f34f U1 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 015b4f34f U1 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 015b4f34f U1 | g1.4-census | 0 | `checks failed: 0` |
| 015b4f34f U1 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 015b4f34f U1 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 015b4f34f U1 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 015b4f34f U1 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 015b4f34f U1 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 015b4f34f U1 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 015b4f34f U1 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| afe4f78ec U2 | g1.1-syncheck | 0 | `syncheck: 44 PASS, 0 FAIL (gcc-16)` |
| afe4f78ec U2 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| afe4f78ec U2 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| afe4f78ec U2 | g1.4-census | 0 | `checks failed: 0` |
| afe4f78ec U2 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| afe4f78ec U2 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| afe4f78ec U2 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| afe4f78ec U2 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| afe4f78ec U2 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| afe4f78ec U2 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| afe4f78ec U2 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 944923208 U3 | g1.1-syncheck | 0 | `syncheck: 46 PASS, 0 FAIL (gcc-16)` |
| 944923208 U3 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 944923208 U3 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 944923208 U3 | g1.4-census | 0 | `checks failed: 0` |
| 944923208 U3 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 944923208 U3 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 944923208 U3 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 944923208 U3 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 944923208 U3 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 944923208 U3 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 944923208 U3 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 6d1662925 U4 | g1.1-syncheck | 0 | `syncheck: 46 PASS, 0 FAIL (gcc-16)` |
| 6d1662925 U4 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 6d1662925 U4 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 6d1662925 U4 | g1.4-census | 0 | `checks failed: 0` |
| 6d1662925 U4 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 6d1662925 U4 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 6d1662925 U4 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 6d1662925 U4 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 6d1662925 U4 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 6d1662925 U4 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 6d1662925 U4 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| d068955e9 U5 | g1.1-syncheck | 0 | `syncheck: 46 PASS, 0 FAIL (gcc-16)` |
| d068955e9 U5 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| d068955e9 U5 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| d068955e9 U5 | g1.4-census | 0 | `checks failed: 0` |
| d068955e9 U5 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| d068955e9 U5 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| d068955e9 U5 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| d068955e9 U5 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| d068955e9 U5 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| d068955e9 U5 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| d068955e9 U5 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 86629b487 U6 | g1.1-syncheck | 0 | `syncheck: 48 PASS, 0 FAIL (gcc-16)` |
| 86629b487 U6 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 86629b487 U6 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 86629b487 U6 | g1.4-census | 0 | `checks failed: 0` |
| 86629b487 U6 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 86629b487 U6 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 86629b487 U6 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 86629b487 U6 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 86629b487 U6 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 86629b487 U6 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 86629b487 U6 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 8256b35e6 U7 | g1.1-syncheck | 0 | `syncheck: 50 PASS, 0 FAIL (gcc-16)` |
| 8256b35e6 U7 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 8256b35e6 U7 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 8256b35e6 U7 | g1.4-census | 0 | `checks failed: 0` |
| 8256b35e6 U7 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 8256b35e6 U7 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 8256b35e6 U7 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 8256b35e6 U7 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 8256b35e6 U7 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 8256b35e6 U7 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 8256b35e6 U7 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| c628e197b U8 | g1.1-syncheck | 0 | `syncheck: 52 PASS, 0 FAIL (gcc-16)` |
| c628e197b U8 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| c628e197b U8 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| c628e197b U8 | g1.4-census | 0 | `checks failed: 0` |
| c628e197b U8 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| c628e197b U8 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| c628e197b U8 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| c628e197b U8 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| c628e197b U8 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| c628e197b U8 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| c628e197b U8 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 390081a37 U9 | g1.1-syncheck | 0 | `syncheck: 54 PASS, 0 FAIL (gcc-16)` |
| 390081a37 U9 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 390081a37 U9 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 390081a37 U9 | g1.4-census | 0 | `checks failed: 0` |
| 390081a37 U9 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 390081a37 U9 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 390081a37 U9 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 390081a37 U9 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 390081a37 U9 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 390081a37 U9 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 390081a37 U9 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 4cfbc718d U10 | g1.1-syncheck | 0 | `syncheck: 56 PASS, 0 FAIL (gcc-16)` |
| 4cfbc718d U10 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 4cfbc718d U10 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 4cfbc718d U10 | g1.4-census | 0 | `checks failed: 0` |
| 4cfbc718d U10 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 4cfbc718d U10 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 4cfbc718d U10 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 4cfbc718d U10 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 4cfbc718d U10 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 4cfbc718d U10 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 4cfbc718d U10 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 338034d1a U11 | g1.1-syncheck | 0 | `syncheck: 58 PASS, 0 FAIL (gcc-16)` |
| 338034d1a U11 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 338034d1a U11 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 338034d1a U11 | g1.4-census | 0 | `checks failed: 0` |
| 338034d1a U11 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 338034d1a U11 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 338034d1a U11 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 338034d1a U11 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 338034d1a U11 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 338034d1a U11 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 338034d1a U11 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 7f9caa186 U12 | g1.1-syncheck | 0 | `syncheck: 60 PASS, 0 FAIL (gcc-16)` |
| 7f9caa186 U12 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 7f9caa186 U12 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 7f9caa186 U12 | g1.4-census | 0 | `checks failed: 0` |
| 7f9caa186 U12 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 7f9caa186 U12 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 7f9caa186 U12 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 7f9caa186 U12 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 7f9caa186 U12 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 7f9caa186 U12 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 7f9caa186 U12 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 9b8a74495 U13 | g1.1-syncheck | 0 | `syncheck: 62 PASS, 0 FAIL (gcc-16)` |
| 9b8a74495 U13 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 9b8a74495 U13 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 9b8a74495 U13 | g1.4-census | 0 | `checks failed: 0` |
| 9b8a74495 U13 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 9b8a74495 U13 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 9b8a74495 U13 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 9b8a74495 U13 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 9b8a74495 U13 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 9b8a74495 U13 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 9b8a74495 U13 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 781dfae4c U14 | g1.1-syncheck | 0 | `syncheck: 64 PASS, 0 FAIL (gcc-16)` |
| 781dfae4c U14 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 781dfae4c U14 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 781dfae4c U14 | g1.4-census | 0 | `checks failed: 0` |
| 781dfae4c U14 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 781dfae4c U14 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 781dfae4c U14 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 781dfae4c U14 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 781dfae4c U14 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 781dfae4c U14 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 781dfae4c U14 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| cfa1822d6 U15 | g1.1-syncheck | 0 | `syncheck: 66 PASS, 0 FAIL (gcc-16)` |
| cfa1822d6 U15 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| cfa1822d6 U15 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| cfa1822d6 U15 | g1.4-census | 0 | `checks failed: 0` |
| cfa1822d6 U15 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| cfa1822d6 U15 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| cfa1822d6 U15 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| cfa1822d6 U15 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| cfa1822d6 U15 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| cfa1822d6 U15 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| cfa1822d6 U15 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| c4f4eb76f U16 | g1.1-syncheck | 0 | `syncheck: 68 PASS, 0 FAIL (gcc-16)` |
| c4f4eb76f U16 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| c4f4eb76f U16 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| c4f4eb76f U16 | g1.4-census | 0 | `checks failed: 0` |
| c4f4eb76f U16 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| c4f4eb76f U16 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| c4f4eb76f U16 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| c4f4eb76f U16 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| c4f4eb76f U16 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| c4f4eb76f U16 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| c4f4eb76f U16 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| e573d3f7c U17 | g1.1-syncheck | 0 | `syncheck: 70 PASS, 0 FAIL (gcc-16)` |
| e573d3f7c U17 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| e573d3f7c U17 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| e573d3f7c U17 | g1.4-census | 0 | `checks failed: 0` |
| e573d3f7c U17 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| e573d3f7c U17 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| e573d3f7c U17 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| e573d3f7c U17 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| e573d3f7c U17 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| e573d3f7c U17 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| e573d3f7c U17 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 829608dc7 U18 | g1.1-syncheck | 0 | `syncheck: 72 PASS, 0 FAIL (gcc-16)` |
| 829608dc7 U18 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 829608dc7 U18 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 829608dc7 U18 | g1.4-census | 0 | `checks failed: 0` |
| 829608dc7 U18 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 829608dc7 U18 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 829608dc7 U18 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 829608dc7 U18 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 829608dc7 U18 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 829608dc7 U18 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 829608dc7 U18 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 3e728cec2 U19 | g1.1-syncheck | 0 | `syncheck: 74 PASS, 0 FAIL (gcc-16)` |
| 3e728cec2 U19 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 3e728cec2 U19 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 3e728cec2 U19 | g1.4-census | 0 | `checks failed: 0` |
| 3e728cec2 U19 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 3e728cec2 U19 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 3e728cec2 U19 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 3e728cec2 U19 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 3e728cec2 U19 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 3e728cec2 U19 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 3e728cec2 U19 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 1fe0782ff U20 | g1.1-syncheck | 0 | `syncheck: 76 PASS, 0 FAIL (gcc-16)` |
| 1fe0782ff U20 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 1fe0782ff U20 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 1fe0782ff U20 | g1.4-census | 0 | `checks failed: 0` |
| 1fe0782ff U20 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 1fe0782ff U20 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 1fe0782ff U20 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 1fe0782ff U20 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 1fe0782ff U20 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 1fe0782ff U20 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 1fe0782ff U20 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 455e34bf2 U21 | g1.1-syncheck | 0 | `syncheck: 78 PASS, 0 FAIL (gcc-16)` |
| 455e34bf2 U21 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 455e34bf2 U21 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 455e34bf2 U21 | g1.4-census | 0 | `checks failed: 0` |
| 455e34bf2 U21 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 455e34bf2 U21 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 455e34bf2 U21 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 455e34bf2 U21 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 455e34bf2 U21 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 455e34bf2 U21 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 455e34bf2 U21 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| 8964c3e37 U22 | g1.1-syncheck | 0 | `syncheck: 80 PASS, 0 FAIL (gcc-16)` |
| 8964c3e37 U22 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| 8964c3e37 U22 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| 8964c3e37 U22 | g1.4-census | 0 | `checks failed: 0` |
| 8964c3e37 U22 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| 8964c3e37 U22 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| 8964c3e37 U22 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| 8964c3e37 U22 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| 8964c3e37 U22 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| 8964c3e37 U22 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| 8964c3e37 U22 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| dcbad445b U23 | g1.1-syncheck | 0 | `syncheck: 82 PASS, 0 FAIL (gcc-16)` |
| dcbad445b U23 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| dcbad445b U23 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| dcbad445b U23 | g1.4-census | 0 | `checks failed: 0` |
| dcbad445b U23 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| dcbad445b U23 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| dcbad445b U23 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| dcbad445b U23 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| dcbad445b U23 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| dcbad445b U23 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| dcbad445b U23 | g2-default | 0 | `emit_sweep: DONE rc=0` |
| f08232f4d U24 | g1.1-syncheck | 0 | `syncheck: 82 PASS, 0 FAIL (gcc-16)` |
| f08232f4d U24 | g1.2-rows-finder-link | 0 | `checks failed: 0` |
| f08232f4d U24 | g1.3-sabanchor | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` (git snapshot; archive run rc 1) |
| f08232f4d U24 | g1.4-census | 0 | `checks failed: 0` |
| f08232f4d U24 | g1.6-win | 0 | `plant-check: 39 plants, 39 edits, 0 bad` (git snapshot) |
| f08232f4d U24 | g1.6-pres | 0 | `plant-check: 34 plants, 40 edits, 0 bad` (git snapshot) |
| f08232f4d U24 | g1.6-proof | 0 | `plant-check: 6 plants, 6 edits, 0 bad` (git snapshot) |
| f08232f4d U24 | g1.6-wreply | 0 | `plant-check: 2 plants, 4 edits, 0 bad` (git snapshot; archive run rc 1) |
| f08232f4d U24 | g1.7-unused | 0 | `(no output: no UNUSED line)` |
| f08232f4d U24 | g1.8-binders | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| f08232f4d U24 | g2-default | 0 | `emit_sweep: DONE rc=0` |

**Pre-merge tip vs base 8e1df8187** (`$S/tip_pre.sh`). The arms use prebuilt bins (§8.4's spelling):
`python3 <tip>/scripts/emit_sweep.py --tree <tip> --ref-bin <base build/pcrec> --bin <tip build/pcrec>`.
Both sides were built `make CC=gcc-16` from `git archive`.

| arm | rc | last line | detail |
|---|---|---|---|
| G2 arm 1 (default) | 0 | `emit_sweep: DONE rc=0` | 22/22 stream lines `movers=0 asymmetric=0`; 1,809 s |
| G2 arm 2 `--extra=-fmemfn-simd=x86-64` | 0 | `emit_sweep: DONE rc=0` | 22/22 `movers=0 asymmetric=0`; `c-default differ=62/62 ... floor=22/0`, `c-vm differ=35/35 ... floor=19/0` (= §8.4) |
| G2 arm 3 `--extra=-fmemfn-simd=x86-64-v3 --no-differ-floor` | 0 | `emit_sweep: DONE rc=0` | 22/22 `movers=0 asymmetric=0`; `(--no-differ-floor: an unpinned arm was WAIVED, not checked)` |
| w32reach, tip bin | 0 | `w32reach: byte 28, utf8 20` | `--floor=byte=28,utf8=20` (§8.4's pins) |
| w32reach, base bin (control) | 0 | `w32reach: byte 28, utf8 20` | the same counts at the base |

## Merge of main

- `git fetch` showed that origin/main had moved past the brief's a39b9fcff to **edac5b629**. Its newer
  commits (u3bdplan/u3bdfix2 docs, mechrot's [SABAFTER]/[ARMBOUND], s3909tri re-aims, the R-51 response)
  change no memfn/src or src file. In the merge-base..edac5b629 range, memfn/src is untouched; the
  memfn/tests/tests/memfn edits are main's tmproot/TMPDIR lines, simd_floor_check.py, the census TSVs and
  two g2 drivers. I merged the current origin/main.
- `git merge --no-ff origin/main`, run alone: `Automatic merge failed` with two content conflicts, both
  in append-only logs.
  - docs/dev/history/claude_md/docs__dev__lanes.md: the branch's wsplitd3/wsplitd4/c0a index lines against
    main's tt6fix..u3bdfix2 lines;
  - memfn/docs/responses.md: the branch's R-50 ack against main's R-51 amendment-1 answer.
  - Both were resolved by keeping both sides, branch first (the earlier dates). No marker remains (0 by grep).
- `make CC=gcc-16 strict` on the merged worktree: rc 2, last line `make: *** [strict] Error 1`. The only
  red lines are check_targets.sh's three `targets-check: MISMATCH` aarch64 lines. That is §8.2 R1's known Mac
  red, present at the base and at every commit; there is no compile error. make strict is Linux's (owed below).
- Merge commit **107a478b0** (parents f08232f4d, edac5b629).

## Tip gates (Mac)

All on the merge 107a478b0, in its archive copy `$S/t/merge` (git-snapshot for arms 3/6 and G3), gcc-16.

| gate | command | rc | last line |
|---|---|---|---|
| G1.1 | `bash $D/syncheck.sh $C gcc-16` | 0 | `syncheck: 82 PASS, 0 FAIL (gcc-16)` |
| G1.2 | `make CC=gcc-16 test-memfn-rows test-memfn-finder test-memfn-link` | 0 | `checks failed: 0` |
| G1.3 | `python3 scripts/m6read_check_sab_anchors.py` | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` |
| G1.4 | `python3 tests/memfn/decider_census.py --root .` | 0 | `checks failed: 0` |
| G1.6 | `run_g2_win.sh --plant-check` | 0 | `plant-check: 39 plants, 39 edits, 0 bad` |
| G1.6 | `run_g2_pres.sh --plant-check` | 0 | `plant-check: 34 plants, 40 edits, 0 bad` |
| G1.6 | `run_proof.sh --plant-check` | 0 | `plant-check: 6 plants, 6 edits, 0 bad` |
| G1.6 | `run_wreply.sh --plant-check` | 0 | `plant-check: 2 plants, 4 edits, 0 bad` |
| G1.7 | `unused.py` over 29 files (the 19 family .c, kit_pos/pick/kb.c, the 7 other edited files) | 0 | (no output: no UNUSED line) |
| G1.8 | `CC=gcc-16 python3 -I $D/binders.py . . --compile` | 0 | `binders: rows 4 rows, 4 OK, 0 bad, floor 4` |
| G2 arm 1 | `emit_sweep.py --ref edac5b629 --tree-rev 107a478b0` (main's emit_sweep.py) | 0 | `emit_sweep: DONE rc=0` (22/22 stream lines `movers=0 asymmetric=0`; 1,186 s) |
| G2 arm 2 | same `--extra=-fmemfn-simd=x86-64` | 0 | `emit_sweep: DONE rc=0` (22/22 `movers=0 asymmetric=0`; `c-default differ=62/62 ... floor=22/0`, `c-vm differ=35/35 ... floor=19/0`; re-run, D5) |
| G2 arm 3 | same `--extra=-fmemfn-simd=x86-64-v3 --no-differ-floor` | 0 | `emit_sweep: DONE rc=0` (22/22 `movers=0 asymmetric=0`; `c-vm differ=35/35`; `(--no-differ-floor: an unpinned arm was WAIVED, not checked)`; re-run, D5) |
| w32reach | `python3 -I $D/w32reach.py <merge build/pcrec> . --floor=byte=28,utf8=20` | 0 | `w32reach: byte 28, utf8 20` |
| G3 win plants | `bash memfn/tests/run_g2_win.sh --plants` | 0 | `PLANT S3012 RED (driver passed failed: 6897 43): FAIL: site inrun#2602 DECIDE: stop 1@7, the reference 1@1`; 39 of 39 `RED`, no `GREEN`/`OWED`/`RED BUT NOT` line |
| G3 proof | `bash tests/memfn/run_proof.sh` | 0 | `checks failed: 0` |
| G3 proof plants | `bash tests/memfn/run_proof.sh --plants` | 0 | `PLANT S3242 RED (proof_check / proof_run passed failed: 19 308 / 100 1): FAIL: ...`; 6 of 6 `RED`: S1221, S1224, S1225, S1419 (re-keyed window_check.c), S1408, S3242 |
| G4 | `nm -g build/libpcrec.a`, defined `pcrec_mf_*` | 0 | 257 (main edac5b629: 178) — see Symbols |
| G6 | the R-28 recipe (`$S/frames.sh`) | 0 | 497 frames, largest `3488 pcrec_mf_wf_parts_prepare` — see Stack |
| G7 | `grep -E '^#define (MF_SITE_ABI\|MF_CLASS_V\|MF_VOCAB) ' memfn/include/memfn.h` | 0 | `MF_SITE_ABI 30`, `MF_VOCAB 4`, `MF_CLASS_V 11`: equal to the base; `git diff --stat 8e1df8187 107a478b0 -- memfn/include/memfn.h` is empty |
| extra: [SABAFTER] (new on main) | `python3 scripts/check_sab_after_idents.py` | 0 | `after-ident lint: 1700 rows read, 11564 tree identifiers` |

G3, read per plant: all 34 re-aimed plants named in §8.2 G3 print `PLANT <id> RED` (S1400, S1401, S1402,
S1403, S1404, S1405, S1406, S1407, S1409, S1410, S1422, S1423, S1425, S1426, S1427, S1428, S1543, S2986, S2987,
S2989, S2991, S3040, S3041, S3084, S3089, S3090, S3091, S3092, S3093, S3096, S3116, S3117, S3118, S3012; checked
id by id, 0 missing). The other 5 of the runner's 39 (S1429, S1541, S1542, S1544, S1549) also read RED.

## Linux arms owed

§8.3's Linux column, at the merge 107a478b0 (or its landing). Main runs them; this lane queued nothing.
Each is its own command, from the repo root, with `TMPDIR` set to the temp root. The pass lines are §8.1 Step 0's.

| # | arm | command | passes when |
|---|---|---|---|
| L1 | strict | `make strict` | rc 0, no `*** [` Error line |
| L2 | G1 arms 1-8 | `bash $D/syncheck.sh $C gcc` ($C = a copy of memfn/); `make test-memfn-rows test-memfn-finder test-memfn-link`; `python3 scripts/m6read_check_sab_anchors.py`; `python3 tests/memfn/decider_census.py --root .`; the four `--plant-check`; `unused.py`; `CC=gcc python3 -I $D/binders.py . . --compile` | the Mac lines above (`syncheck: 82 PASS, 0 FAIL (gcc)`, `checks failed: 0`, ..., `binders: rows 4 rows, 4 OK, 0 bad, floor 4`) |
| L3 | stamps (G7) | `make test-memfn-stamps` | rc 0, `checks failed: 0` |
| L4 | g2 (G3) | `make test-memfn-g2` | rc 0, `checks failed: 0` |
| L5 | win plain (G3) | `bash memfn/tests/run_g2_win.sh` | rc 0, `checks failed: 0` (v_section included) |
| L6 | pres (G3) | `bash memfn/tests/run_g2_pres.sh` | rc 0, `checks failed: 0` |
| L7 | pres plants (G3) | `bash memfn/tests/run_g2_pres.sh --plants` | rc 0, 34 `PLANT <id> RED ...` lines, no `GREEN`/`OWED` line (its 6 re-aimed: S3047, S3110, S3112, S3125, S3126, S3106) |
| L8 | run_g2.sh full (G3) | `bash memfn/tests/run_g2.sh` | rc 0, `checks failed: 0` |
| L9 | g2v + simdfloor mech rows (G3) | `bash tests/mech/run_sabotage_matrix.sh S3525 S3526 S3515 S3530 S3532 S3533 S3534 S3535 S3536` | rc 0, `== mech run COMPLETE: 9 rows (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0` |
| L10 | G5 mech half | `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh S1094 S1415 S1416 S1417 S1419 S2982 S2992 S2993 S3006 S3012 S3047 S3078 S3079 S3081 S3082 S3083 S3085 S3086 S3087 S3088 S3094 S3106 S3110 S3112 S3120 S3121 S3122 S3123 S3124 S3125 S3126 S3250 S3251 S3252 S3254 S3258 S3276 S3277 S3278 S3279 S3280 S3281 S3282 S3283 S3284 S3285 S3500 S3501 S3515 S3525 S3526 S3530 S3531 S3532 S3533 S3534 S3535 S3536` (repoint.py's 59 mech rows, 58 distinct ids; derived at the merge: `binders.py $S/t/base .` then `repoint.py` -> `repoint: 202 rows in 19 units`) | rc 0, `mech-reach-only: DONE rc=0` |
| L11 | G5 make test | `make test` (a boxqueue stage) | no `\*\*\* \[(Makefile:[0-9]+: )?test-` Error line |

Optional on Linux (§8.1): `bash memfn/tests/run_g2_win.sh --plants`, green by the same form as the Mac's (39 `RED`).

## Stack (G6)

The R-28 recipe is run_link_checks.sh's `frames_of`, copied verbatim into `$S/frames.sh` so the per-frame
lists survive: gcc-16 `-O2 -std=gnu11 -fstack-usage` per memfn/src/*.c, read as "bytes function".

- Base 8e1df8187: 465 frames; largest `3504 pcrec_mf_wf_parts_prepare` (= §8.4's R-28 line, reproduced by
  `make CC=gcc-16 test-memfn-link` at the base: `PASS: [R-28 population] 465 kit functions measured, floor
  100; largest frame: 3504 pcrec_mf_wf_parts_prepare`).
- Merge 107a478b0: 497 frames, 0 COMPILE-FAILED; **none over 4096 B**. The frames over 3 KB are
  `3488 pcrec_mf_wf_parts_prepare` (base 3504) and `3312 pcrec_mf_kit_class_same` (base 3312).
- **Frames that grew past 3 KB from their base value: NONE.** Under 3 KB, 25 functions with a base value grew;
  the largest new or renamed frame is `pcrec_mf_wf_stretches` at 400 B. The names "absent" at the base are
  statics that are now prefixed externals: `wf_stretches` became `pcrec_mf_wf_stretches`, and so on.
- Note on §8.4: its G6 row calls 3504 "the one base frame over 3 KB". The base has TWO frames over 3072 B:
  3504 `wf_parts_prepare` and 3312 `kit_class_same`. Both are unchanged in kind at the tip. The note's wording
  is a design-text slip, not a gate difference (Deviations, D4).

## Symbols (G4)

`nm -g build/libpcrec.a | awk '$2 ~ /^[TDRSB]$/ && $3 ~ /^_?pcrec_mf_/' | sort -u`:

| tree | count |
|---|---|
| base 8e1df8187 | 178 (= §8.4) |
| origin/main a39b9fcff and edac5b629 | 178, **identical by name to the base** |
| pre-merge tip f08232f4d | 257 |
| merge 107a478b0 | 257, identical by name to f08232f4d |

- **merge vs main edac5b629: +82 / -3, by name. This is not re-derived: main's merge moved no `pcrec_mf_`
  symbol** (main's set equals the base's). The reason is that main's U3 3d-C forwarders and private
  `<prefix>__<name>` bodies are pcrec src/gen symbols, not kit `pcrec_mf_` ones, and main changed no memfn/src file.
- **-3:** `pcrec_mf_kit_tie_member_key`, `pcrec_mf_kit_tie_takes`, `pcrec_mf_wf_part_site` (now static). These
  are §8.2 G4's three exactly.
- **+82**, attributed by header:
  - 74 are window.h's `#define N MF_NS(N)` names (window.h has 76; the other 2, `wf_find_arm` and
    `wf_floor_arm`, were already external and moved there from kit.h);
  - 8 are new kit.h names: `kit_pos_count`, `kit_pos_first`, `kit_pos_full`, `kit_pos_in`,
    `kit_pos_shape`, `kit_pos_two` (the 6 set family names), and `kit_tie_exchanges`, `kit_tie_reseeds`
    (the 2 TIE predicates).
  - 74 + 8 = 82. That is §8.2 G4's decomposition exactly; kit.h also lost `kit_tie_member_key`,
    `kit_tie_takes` and `wf_part_site`.
- C15/C16 (`make test-memfn-link`) are green in G1.2 at every commit and at the merge.

## Deviations

- **D1: arms 3 and 6 were re-run in a git snapshot.** The per-commit trees are `git archive` copies (§8.4's
  base was one too). In such a copy:
  - [SABANCHOR] prints `UNREADABLE RUNNERS: 1 ... git ls-files FAILED: the tree cannot be listed` and every
    runner pin `NOT READ` (rc 1).
  - `run_wreply.sh --plant-check` prints `fatal: not a git repository` and `MISSING FILE src/gen/emit_dfa.c`
    for S1413/S1414 (rc 1, `2 bad`).

  Both happen at the base 4f6b4eb8f too, so this is the instrument's tree requirement, not the code. Each
  commit's tree got a scratch-only `git init; git add -A; git commit` (under `$S`, never the repo), and
  arms 3 and 6 were re-run there (`$S/rerun36.sh`): rc 0 at the base, at 25/25 commits and at the merge.
  The archive-run verdicts are kept beside them (`$S/res/<sha>/verdicts.tsv`). §8.4 records G1.3 green on its base
  copy (`basec0`); I did not establish why that copy read green and the archive copies here do not (not
  needed: the snapshot run is the same tree's content with a `.git`).
- **D2: origin/main moved during the lane** (a39b9fcff to edac5b629). I merged edac5b629 and pinned every
  post-merge arm to it. The extra main commits touch no kit or src code (above). [SABAFTER], new on main, was
  run once at the merge, rc 0.
- **D3: the pre-merge tip arms used prebuilt bins** (`--ref-bin`/`--bin`, §8.4's spelling) rather than
  `--ref 8e1df8187 --tree-rev f08232f4d`. The comparison is the same: both sides were `make CC=gcc-16` from
  `git archive`, and the corpus came from the tip tree. This let them run before the merge changed the
  worktree's emit_sweep.py. The per-commit arms and the post-merge arms use the brief's
  `--ref/--tree-rev` form.
- **D4 (design text, not changed):** §8.4's G6 row says the base has one frame over 3 KB; it has two (above).
- **D5: post-merge G2 arms 2 and 3 were run twice.** The first run, from the worktree with no `build/`, read rc 1,
  last line `clang: error: no such file or directory: '/Users/claude/pcrec/worktrees/winfin/build/libpcrec.a'`,
  after `emit_sweep: DONE rc=1` / `the levels dumper did not build`. All 22 stream lines were already
  `movers=0 asymmetric=0`. Main's emit_sweep.py (`target_table`) links `tests/memfn/simd_levels.c` against
  `<--tree>/build/libpcrec.a` for an explicit-family arm, so `--tree-rev` alone does not free it from the live
  tree's build. A second attempt with `--tree <archive>` failed at `git archive` (`tarfile.ReadError: empty
  file`: `--tree` is also the archive repo). The arms then ran as the brief spells them, from the worktree,
  after `make CC=gcc-16 -j8` built the worktree's gitignored `build/` (content = the merge): rc 0 both.
  This is an instrument requirement, not a code red. A spelling note for main: run the explicit-family arms
  from a built tree.
- No fix commit, no emitted-byte move, no id taken, no abi number, no design edit.
- C0a's three commits and their merge (dabeb54e6..4f6b4eb8f) are outside the brief's per-commit range
  (C0b..U24). C0a's effect is covered: test-memfn-finder is green on the Mac at every commit from C0b on.
- Mac `worktrees/.mac-suite.lock` was taken at 12:09 (directory, `owner winfin`) and released after the
  last run.

## STATE AT HANDOFF

- STATE: delivered. Tip of lane/winfin = the report commit on top of the merge 107a478b0.
- Rulings: docs/dev/lanes/winfin_rulings.md was empty at every checkpoint; last entry applied: none (the file has no entries).
- OWED: none (deliver `owed:`). The Linux arms above are main's runs, by the brief; nothing was queued.
- Evidence (scratch, not committed): `$S/res/<sha>/{verdicts.tsv,verdicts36.tsv,*.log}` per commit, `$S/res/tip_pre/`,
  `$S/res/post/`, `$S/res/{nm_*,frames_*,repoint_bm}.txt`; scripts `$S/{gate_commit,rerun36,tip_pre,tip_post,frames}.sh`, `$S/summ.py`.
- Mac suite lock released.
