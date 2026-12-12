# neonk5 report: the four K5 make-test reds on the NEON branch (lane/memfn-neonv @ dd36aec89)

## Summary

Lane neonk5 (opus), branch lane/neonk5 cut from dd36aec89, on the Mac (aarch64, gcc-16). All four reds triaged. Each has a
fix commit. No file under memfn/src, src/, cli/ or lib/ changed, so no emitted byte can move.

1. SABANCHOR: S3515 and S3534 re-anchored on vs_head's six-argument form (n2r224's SLOT-1 added the `more` argument).
   Both plants apply, keep their named defect, and are CAUGHT by simdfloor. `scripts/m6read_check_sab_anchors.py`: 1708
   rows, 0 stale.
2. spec-history: neonvd3_report.md no longer quotes the registry.md line cite. It names the section instead.
   `tests/spec_history/run_spec_history.sh`: checks failed 0.
3. claudemd-size: docs/design/memfn/CLAUDE.md is now in the D209 shape, down from 12,345 B to 3,829 B. Its old body was
   moved verbatim to that directory's NOTES.md.
4. d27frame floor `method E-find/D1w`: the drop comes from N2 (7d6c6240e), not from n2r224, and it is not Linux-only. It
   is not lost coverage. N2 adds the deny option `span-vector-q16`, and the driver picks its deny from the kit's live list,
   so the case mix moves. Proof: when the new option is left out of the pick, N2's kit gives every population exactly as
   a290cb1b5 does. Re-pinned 187 -> 158 with a reason block in floors.tsv.

## Triage by item

### (1) test-codegen SABANCHOR: S3515, S3534

- Defect class: a stale sabotage anchor. A refactor changed the spelling of a call that a row's SAB_BEFORE quotes
  verbatim. n2r224 SLOT-1 changed `vs_head(o, "always_inline", fn, rc->S, rc->C)` to `..., rc->C, NULL)` (diff
  61e7aeafa..dd36aec89 of memfn/src/window_vform.c), so the row's plant no longer applied and the row certified
  nothing.
- Rule broken: the BOILERPLATE delivery bar says "Any change under src/, cli/, lib/ or memfn/ runs
  `python3 scripts/m6read_check_sab_anchors.py` ... and re-anchors every stale row it names" ([SABANCHOR] is the
  test-codegen leg of the same check).
- Siblings: `grep -l vs_head tests/mech/sabotages/*.sh` finds 2 rows (exactly these two). Rows whose SAB_FILE is a file
  n2r224 changed: `grep -l "SAB_FILE='memfn/src/\(window_vform.c\|vrun.c\|fields.def\|options.def\)'"
  tests/mech/sabotages/*.sh` finds 30 rows (8 window_vform.c, 22 vrun.c). After the fix all of them resolve: the anchor
  check reads 1708 rows / 1787 anchor sites, 0 stale. At the base it read STALE ANCHORS: 2, exactly these two (the
  premise test).
- Fix: both SAB_BEFORE lines, plus the matching call inside SAB_AFTER, now read `vs_head(o, "always_inline", fn, rc->S,
  rc->C, NULL);`. That call site is unique in the file (window_vform.c, vs_span_fn). The `name`/`blk`/`body` calls differ.
  Each plant keeps its defect:
  - S3515 writes the level helper's head as `unused` instead of `always_inline`.
  - S3534 closes the SIMD bracket around the head line and reopens it after.
  N1/N2 made vs_span_fn serve every level, so each plant now also reaches the armv8-a `__q16` head as well as x86-64-v3's
  `__w32`. The named w32 defect is still planted. The q16 reach is extra, and it is caught too (see Gates).
- Why n2r224 did not catch it: its report's gate list (docs/dev/lanes/n2r224_report.md, "Gates") names make/strict,
  test-memfn-rows/targets/simdfloor/finder/registry, run_g2_pres.sh, run_arch_blind.sh and its own identity sweep. It
  does not name `m6read_check_sab_anchors.py` or test-codegen. The detector suite simdfloor stays green on a stale anchor,
  because the plant is applied only by the mech matrix and read only by SABANCHOR.
- Gap: the rule is prose only. Neither `scripts/hooks/pre-commit` nor `scripts/lanecheck` runs the anchor check
  (`grep -rln m6read_check_sab_anchors scripts/lanecheck scripts/hooks` returns nothing). Suggested mechanism, for the
  manager to rule: run the pure-grep check (seconds) from pre-commit when a staged path is under memfn/src, src/, cli/ or
  lib/, or from lanecheck.

### (2) test-spec-history: docs/dev/lanes/neonvd3_report.md:110

- Defect class: a spec line cite in a committed lane report. The report quoted the very cite it asked main to fix in the
  r212 review, and the quote is itself a line cite.
- Rule broken: BOILERPLATE "Design lanes": cite a docs/spec/ file by section, never by line. tests/spec_history/
  spec_cites.py scans the whole tree.
- Siblings: the full spec-history run lists exactly 1 line-cite FAIL (this one). A grep for `<name>.md:<digits>` over the
  branch's added or modified non-code files (a290cb1b5..HEAD, 68 files) finds 3 more. All 3 are in
  `docs/dev/reviews/2026-12-11-r224-memfn-neonn2/` critic texts. `tests/spec_history/cite_exclude.tsv` row 12 exempts that
  directory on purpose ("critic texts beside a review are verbatim evidence"), so they are not defects.
- Fix: the sentence now reads "rewrite that line cite of registry.md there as `registry.md §6¶8a`".

### (3) test-claudemd-size: docs/design/memfn/CLAUDE.md 12345 > 12288

- Defect class: a directory guide that accreted index prose (revision histories inside per-file lines) past its cap.
- Rule broken: root CLAUDE.md Conventions (CLAUDE.md is orientation, 12 KB), enforced by `scripts/check_claudemd_size.sh`.
  The D209 shape (owner ruling relayed in memfn/docs/journal.md, main 437fb2ec7) is the target.
- Siblings: `bash scripts/check_claudemd_size.sh --all` names no other file over its limit, and after the fix reports
  "494 CLAUDE.md file(s) within limits".
- Fix (D209 shape):
  - The guide now holds a two-line purpose, "Editing here: read NOTES.md first" (the dir-wide standing rules bind edits),
    and ONE LINE PER FILE for every file and subdirectory. Checked by a loop over `ls`: no entry is missing.
  - The old body (standing rules, the full index lines, pointers, the history pointer) moved verbatim to NOTES.md under a
    new section, "CLAUDE.md before the D209 reshape". The title line was dropped and its two `##` headings were demoted to
    `###` so they nest. No other byte changed.
  - docs/design/CLAUDE.md's `memfn/` line now points the revision history at `memfn/NOTES.md`.

### (4) test-memfn-d27frame: floor `method E-find/D1w` 176 < 187 (gcc traced seed 1)

- Measurement: the quick suite (`tests/memfn/d27_frame/run.sh`, D27_QUICK=1: gcc plain seeds 1-3 and traced seed 1,
  20,000 cases each) was run at three trees on the Mac. Each tree was a `git archive` copy built with
  `make CC=gcc-16 all build/libpcrec_mftrace.a`. Logs are in scratch/neonk5/d27_<sha>/.

  | run | a290cb1b5 (before N2) | 61e7aeafa (N2 + neonn2fix) | dd36aec89 (+ n2r224) |
  |---|---|---|---|
  | plain seed 1 | 205 | 176 | 176 |
  | plain seed 2 | 245 | 263 | 263 |
  | plain seed 3 | 203 | 198 | 198 |
  | traced seed 1 | 205 | 176 | 176 |

  - 61e7aeafa and dd36aec89 agree on every population in every run: n2r224 moved none, as it claimed.
  - a290cb1b5 differs from 61e7aeafa in about 40 of the 59 (traced: 61) populations, each by a few counts, in both
    directions.
  - The Mac's traced seed 1 reads 176, the same as Linux job 300, so this is not a Linux-only cause.
- Hypothesis and proof: the driver picks a deny option from the kit's live list (`g_deny_opt[rn(g_ndeny)]`, filled from
  `mf_options()` at startup). N2 adds `span-vector-q16`, so the run header reads `deny-options 14` before N2 and
  `deny-options 15` after. The case mix moves with it.
  - Experiment: a scratch copy of 61e7aeafa's d27_frame.c was changed to skip that one name in the fill loop, then linked
    against 61e7aeafa's own libraries.
  - Result: all 59 populations (traced: 61) equal a290cb1b5's exactly, in all four runs. D1w reads 205/245/203/205.
  - So the kit's behaviour on the base's case population is unchanged. The drop is a sampling shift, not a V site leaving
    D1w and not lost coverage. Seed 2 rises 245 -> 263.
- Defect class: a K35 floor sized close to one seed's draw on a population whose generator reads a live kit list. Any
  new deny option or target moves every population.
- Rule: tests/memfn/d27_frame/cases/floors.tsv's own pin rule: "the least count measured over seeds 1-3 x 20000 cases
  (traced: seed 1), less ~10%". The brief's case (a): the drop appears at N2 and is caused by N2's design (a new deny).
- Siblings: `grep -nE 'rn\(g_n(deny|tgt)\)' tests/memfn/d27_frame/d27_frame.c` finds 2 draws from live kit lists: targets
  (line 455) and deny options (line 463).
- Fix: `method E-find/D1w` 187 -> 158 (least 176, less ~10%). A reason block in floors.tsv names the cause, the
  experiment and the measured values. No other floor was touched.
- Rulings R-1 and R-2 (they arrived during the run) are answered here.
  - Seed 1's D1w before N2 (a290cb1b5) is 205 on the Mac, above 187. So N2 does move the count.
  - The cases did not "go" into another population. N2 changes WHICH cases are drawn, not where a given case lands. At
    seed 1, D1 gains 32 and WALK/NO loses 28, with a few counts of movement in about 40 populations, both up and down.
    With the new option withheld from the pick, the very same N2 kit puts every case back in the base's populations,
    exactly, all 59/61 of them.
  - R-2's caution (the Mac is ARM, so its counts can differ from Linux): the Mac's dd36aec89 counts equal Linux job 300's
    in all four arms (176/263/198/176, R-1's figures). D1w reads the same on both boxes for this tree.
  - Neither of R-2's stop conditions holds. The Mac shows a move at N2, and the pre-N2 tree is above its floor (205). So
    the re-pin stands.
  - Linux confirmation is the manager's to queue. In a `git archive` tree of each of a290cb1b5, 61e7aeafa and dd36aec89,
    after `make -j16 all build/libpcrec_mftrace.a`, run:
    `D27_QUICK=1 D27_OUT=$PCREC_TMPDIR/scratch/neonk5/d27_<sha> bash tests/memfn/d27_frame/run.sh`
    and read `grep 'pop method E-find/D1w' $PCREC_TMPDIR/scratch/neonk5/d27_<sha>/run_gcc.*.log`. The prediction: seed 1
    reads 205 at a290cb1b5 if Linux matches the Mac as it does at dd36aec89.
- Separately, the Mac quick suite is red at ALL THREE trees, the base included, on three other floors that are SIMD
  populations:

  | floor | value read | pin |
  |---|---|---|
  | `framed_simd_target` | about 9,400-9,700 | 11,756 |
  | `simd_bracketed_text` | 0 | 238 |
  | `layer_pairs` | about 10,000 | 11,934 |

  The cause is the Mac's target list (`targets generic armv8-a`, no x86 targets). These are pre-existing and Mac-only, and
  not touched.

## Fixes

- 1757666f4 mech: re-anchor S3515/S3534 on vs_head's n2r224 six-argument form (item 1).
- cd76f4123 lanes: neonvd3 report cites registry.md by section (item 2).
- 957ba36b1 docs/design/memfn: guide in the D209 shape; old body moved verbatim to NOTES.md (item 3).
- 25d04d6d6 d27frame: re-pin method E-find/D1w 187 -> 158 with its reason block (item 4).

## Gates

All runs were on the Mac with TMPDIR set to the lane scratch. Logs are under /var/tmp/pcrec-claude/scratch/neonk5/.

- `make CC=gcc-16`: rc 0. `make CC=gcc-16 strict`: rc 0 ("whole tree compiles clean with -Werror -Wshadow").
- `python3 -I scripts/m6read_check_sab_anchors.py`: 1708 rows / 1787 anchor sites, no STALE line. Runner plants: 89
  checked, all apply. At the base it read "STALE ANCHORS: 2" (S3515, S3534).
- Plants, run with `CC=gcc-16 bash tests/mech/run_sabotage_matrix.sh S3515 S3534` at 1757666f4 (plants.log):
  `== mech run COMPLETE: 2 rows (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0 ...)`.

  | row | reach | simdfloor | verdict |
  |---|---|---|---|
  | S3515 | ok(1/1) | 642 fail / 37449 pass | DETECTED |
  | S3534 | ok(1/1) | 66 fail / 37449 pass | DETECTED |

  S3515's FAIL lines include the named defect: "V head: rx_mf1_vs0__w32 is `unused int`, expected
  `__attribute__((always_inline)) int`" at x86-64-v3. The same failure appears at armv8-a's __q16, plus C9's -O0 legs.
- `make -k CC=gcc-16 test-codegen test-spec-history test-claudemd-size` (g_three.log): the one Error line is
  `make: *** [test-codegen] Error 1`. test-spec-history and test-claudemd-size print no Error line.
  - test-codegen is red at the base too, proved line by line. I ran `make -k CC=gcc-16 test-codegen` in a `git archive`
    tree of dd36aec89 (base_codegen.log): `make: *** [test-codegen] Error 1`, with 37 FAIL lines.
  - HEAD's 36 FAIL lines are a strict subset of the base's 37 (`diff` of the sorted FAIL lines). The one base-only line is
    [SABANCHOR]. At the base it listed "STALE ANCHORS: 2" naming S3515 and S3534, and its runner-plant half read 0 in the
    archive tree. At HEAD: "PASS: [SABANCHOR] ... all 1708 sabotage rows' anchors resolve and all 89 runner plants apply".
  - The 36 shared FAILs are Mac-side and pre-existing: [K100] "rescued artifact disagrees with python re on 14 of 14
    subjects", and the identity groups' "empty .text" cells.
- `make CC=gcc-16 test-memfn-d27frame` (g_d27frame.log): `make: *** [test-memfn-d27frame] Error 1`. The red is ONLY the
  three Mac-only floors (framed_simd_target, simd_bracketed_text, layer_pairs), in all 4 runs. All three trees read the
  same reds, a290cb1b5 included (item 4). `method E-find/D1w` no longer fails (176 >= 158). checks passed 8518274,
  failed 0. Control: PASS (red in all 4 runs). Empty: PASS (floors broken in all 4).
- `tests/spec_history/run_spec_history.sh`: checks failed 0 (both blocks). `bash scripts/check_claudemd_size.sh --all`:
  494 CLAUDE.md file(s) within limits.
- Emitted movers: 0 by construction. No file under memfn/src, src/, cli/ or lib/ changed (`git diff --stat dd36aec89 HEAD`
  touches tests/mech/sabotages, tests/memfn/d27_frame/cases, docs/ only).

## Deviations

- Anchor-check path: the brief names `tests/memfn/m6read_check_sab_anchors.py`, which does not exist. The check is
  `scripts/m6read_check_sab_anchors.py`, and that is the one I ran.
- Item 3's move into NOTES.md demoted two headings (`##` to `###`) and dropped the title line. The text is otherwise
  byte-for-byte.
- The d27frame driver in run.sh compiles with `gcc`, which on this Mac is /usr/bin/gcc (Apple clang). The libraries were
  built with gcc-16. This is the same at all three trees, so the relative comparison holds.

## STATE AT HANDOFF

STATE: done. Rulings file docs/dev/lanes/neonk5_rulings.md: R-1 and R-2 were read before the report commit and are answered in item 4 (last entry applied: R-2).
Committed on lane/neonk5, not pushed and not merged.
OWED: none queued by this lane. The Linux re-run (K4, K5) is the
manager's to request; on Linux, test-memfn-d27frame should now pass the D1w floor (176 >= 158).
